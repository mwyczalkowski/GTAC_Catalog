# Matthew Wyczalkowski
# m.wyczalkowski@wustl.edu
# Washington University School of Medicine

import argparse
import sys, os, math, re
import pandas as pd

pd.set_option("display.max_colwidth", 1000)

# https://stackoverflow.com/questions/5574702/how-do-i-print-to-stderr-in-python
# Usage: eprint("Test")
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

# Look for the files Checksums.txt and md5Checksums.txt in both the directory passed and its parent
# return path if it exists, None otherwise
def find_checksum(datadir):
    parentdir = os.path.dirname(datadir)
    for f in ["Checksums.txt", "md5Checksums.txt"]:
        if os.path.isfile(f"{datadir}/{f}"):
            return f"{datadir}/{f}"
        elif os.path.isfile(f"{parentdir}/{f}"):
            return f"{parentdir}/{f}"
    return None

# Return the md5 of a file named target_fn obtained from checksum_fn.
# returns None if no match
def read_checksum(checksum_fn, target_fn):
    with open(checksum_fn) as f:
        for line in f:
            (md5, fn) = line.split()
            if fn == target_fn:
                return md5
    eprint(f"WARNING: No match in find_checksum: looking for {target_fn} in {checksum_fn}")
    return None

def guess_inherited_md5(datapath):
    # guess 1: filename.md5 exists
    dpmd5 = f"{datapath}.md5"
    if os.path.isfile(dpmd5):
        with open(dpmd5) as f:
            md5_inherited = f.readline().split()[0]
        return md5_inherited
        # eprint(f"Found MD5 suffix {md5_inherited} for {dpmd5}")

# may want to use the files_of_interest column if available to find Checksums.txt and md5Checksums.txt files.  They may be in a root directory
    datadir = os.path.dirname(datapath)
    checksum_fn = find_checksum(datadir)
    if checksum_fn:
        filename = os.path.basename(datapath)
        md5_inherited = read_checksum(checksum_fn, filename)
        # eprint(f"Found CS {md5_inherited} from {checksum_fn}")
        return md5_inherited
    
    return None

    

def process_dataset(infn, calculated_md5):
    df = pd.read_csv(infn, sep="\t", dtype=str, keep_default_na=False)
    print_freq = 1000

    newdf = []  # list of series
    for ix, r in df.iterrows():
        datapath = r['path']

        if ix % print_freq == 0:
            eprint(f"Processed {ix} rows")

        inherited_md5 = guess_inherited_md5(datapath)
        if inherited_md5:
            r['inherited_md5'] = inherited_md5
        else:
            r['inherited_md5'] = ""

        r['calculated_md5'] = ""
        if calculated_md5 is not None:
            # see if there is a calculated md5 value for this filename
            if datapath in calculated_md5["path"].values:
                cmd5 = calculated_md5[calculated_md5['path'] == datapath]['md5'].iloc[0]
                r['calculated_md5'] = cmd5
        
        newdf.append(r)

    return pd.DataFrame(newdf)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect details about download projects")
    parser.add_argument("-d", "--debug", action="store_true", help="Print debugging information to stderr")
    parser.add_argument("-i", "--input", dest="infn", required=True, help="Input file name")
    parser.add_argument("-o", "--output", dest="outfn", required=True, help="Output file name")
    parser.add_argument("-c", "--calculated_md5", dest="calc_md5_fn", required=False, help="Filename with md5")
    parser.add_argument("-r", "--swap_rdcw", dest="swap_rdcw", action="store_true", help="Replace leading \'/rdcw\' with \'\storage1\'")

    args = parser.parse_args()

    if args.calc_md5_fn:
        calcmd5 = pd.read_csv(args.calc_md5_fn, sep="\t", usecols=["file_name", "md5"])
    # file_name file_size   owner_name  time_mod    md5
    # Read fn, retain just file_name and md5
        calcmd5 = calcmd5.rename(columns={"file_name" : "path"})
        if args.swap_rdcw:
            calcmd5['path'] = calcmd5['path'].str.replace("/rdcw/","/storage1/")
    else:
        calcmd5 = None

    df = process_dataset(args.infn, calcmd5)

    eprint(f"Writing to {args.outfn}")
    df.to_csv(args.outfn, sep="\t", index=False)


