# Matthew Wyczalkowski
# m.wyczalkowski@wustl.edu
# Washington University School of Medicine

# Read one or many Samplemap.csv files as provided by MGI / GTAC sequencing data downloads
# * generate a list of all files contained in the Samplemap
# * evaluate whether those files exist

# We write the following:
# * library_name (aka sample name)
# * filename    
# * path    
# * path_valid


# Samplemaps and their header types: https://docs.google.com/spreadsheets/d/15cr2yxhHBs85hbv3JuYP9b1rle0oonrO_X0oX7xB4xk/edit?gid=0#gid=0


import argparse
import sys, os
import pandas as pd
import numpy as np

# https://stackoverflow.com/questions/5574702/how-do-i-print-to-stderr-in-python
# Usage: eprint("Test")
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

def process_FN_samplemap(df, smpath):
    for r in df.to_dict('records'):
        full_path = smpath + '/' + r['File Name']
        try:
            sample_name = r['Sample Name']
        except KeyError:
            sample_name = r['Sample Full Name']
        if not os.path.isfile(full_path):
            eprint(f"DOES NOT EXIST: {full_path}")
            return
        filesize = os.path.getsize(full_path)

        eprint("sample_name: "+sample_name)

        print("\t".join([r['File Name'], full_path, sample_name, str(filesize)]))

# go through a list of paths and returns the ones which correspond to existing files
def get_valid_datafile_paths(test_files, debug=False):
    valid_files = []
    for f in test_files:
        if os.path.isfile(f):
            valid_files.append(f)
            if debug:
                eprint(f"Validates OK: {f}")

        elif debug:
            eprint(f"NOT Valid: {f}")

def is_valid_datafile_path(datadir, filename, debug=False):
    test_file = f"{datadir}/{filename}"

    exists = os.path.isfile(test_file)
    if debug:
        if exists:
            eprint(f"OK: {test_file}")
        else:
            eprint(f"Does NOT exist: {test_file}")

    return exists

def get_filename_samplename(df, filename_headers, samplename_header, debug=False):
    # melt the data frame, turning all columns with filename_headers into a "filename" column
    # Rename column samplename_header to "library_name"
    header = df.columns
    if not set(filename_headers).issubset(header):
        raise Exception(f"Unknown data column name {filename_headers}")
    if samplename_header not in header:
        raise Exception(f"Unknown sample column name {samplename_headers}")

    df = df.rename(columns={samplename_header:"library_name"})
    header = df.columns

    cols_to_keep = [col for col in header if col not in filename_headers]

    if debug:
        eprint(f"before melt: \n{df}")
    dfm = df.melt(id_vars=cols_to_keep, var_name="datafile_type", value_name="filename")
    if debug:
        eprint(f"after melt : \n{dfm}")

    # dropping rows with empty filenames
    dfm = dfm.loc[dfm['filename']!='',:]

    if debug:
        eprint(f"after melt and drop: \n{dfm}")

    # Now deal with situations where filename has a newline or space and lists more than one file
    # note that currently this will only work for two filenames per line.  May need to do this iteratively?
    if (dfm.apply(lambda r: any(c in r['filename'] for c in ['\n', ' ']), axis=1).any() ):
        #dfm[['filename', 'filename2']] = dfm['filename'].str.split('\n', expand=True)
        #splitsy = dfm['filename'].str.split()
        dfm[['filename', 'filename2']] = dfm['filename'].str.split(expand=True)

        cols_to_keep += ["datafile_type"]
        dfm = dfm.melt(id_vars=cols_to_keep, var_name="tmp", value_name="filename")

        dfm = dfm.drop(columns=["tmp"])

    # if the filename has a path, retain just the filename
    dfm['filename'] = dfm['filename'].str.strip()  # deals with case where filename has a tab
    dfm = dfm[dfm["filename"] != ""]
    dfm = dfm[dfm["filename"].notnull()]
    dfm['filename'] = dfm.apply(lambda r: os.path.basename(r['filename']), axis=1)

    # exclude any rows starting with "None"
    dfm = dfm[~dfm["filename"].astype(str).str.startswith("None")]

    if debug:
        eprint(f"after melt and processing: \n{dfm}")
    
    return dfm

filename_column_names = [
    "Bam",
    "FASTQ",
    "FASTQ Path - Index 2",
    "FASTQ Path - Read 1",
    "FASTQ Path - Read 2",
    "File 1",
    "File 2",
    "File Name",
    "File1",
    "File2",
    "Files",
    "Index 1 File",
    "Index File 1",
    "Index file",
    "Index_file",
    "Read 1",
    "Read 1 File",
    "Read 2",
    "Read 2 File",
    "Read 3",
    "Read 3 File",
    "Read File 1",
    "Read File 2",
    "Read File 3",
    "Read_File1",
    "Read_File2",
    "Read_File3",
    "Gerald Bam",
    "Gerald Bam Path"]

# we won't be looking for Gerald Bams anymore
#
#    "Gerald Bam",
#    "Gerald Bam Path"]

pd.set_option("display.max_colwidth", 1000)

# Currently, reads a samplemap and returns a dataframe with a matched samplename and filename.  A lot of other information is discarded
# the data directory is inferred from the samplemap directory unless passed explicitly
def process_samplemap(smfn, datadir=None, debug=False):

    df = pd.read_csv(smfn, na_filter=False)
    if df.empty:
        return None

    # this will replace blanks with na and then drop those columns
    # however, this causes problems with NaN instead of blank cells
    #df = df.replace('', np.nan).dropna(axis=1, how='all')
    #df.dropna(axis=1, how='all', inplace=True) # drop empty columns

    # drop emtpy rows based on if first column is empty
    df = df[ df.iloc[:,0] != "" ]

    smpath = os.path.dirname(smfn)
    header = df.columns

    # these are the columns which indicate filenames
    cols_of_interest = [col for col in header if col in filename_column_names]
    if not cols_of_interest:
        return None

    newdf = get_filename_samplename(df, cols_of_interest, 'Library Name', debug=debug)

    newdf = newdf[["library_name", "filename"]]

    datadir = datadir if datadir else os.path.dirname(smfn)

    newdf['path'] = newdf.apply(lambda r: f"{datadir}/{r['filename']}", axis=1)
    newdf['path_valid'] = newdf.apply(lambda r: is_valid_datafile_path(datadir, r["filename"]), axis=1)

# easy to add filesize this way, holding off for now
#    newdf['filesize'] = newdf.apply(lambda r: os.path.getsize(r['path']) if r['path_valid'] == True else "NA", axis=1)
    return newdf
     
def iterate_samplemap_list(sm_list, debug=False):
    df_combined = None
    for sm in sm_list:
        # ignore anything after a '#' character
        sm = sm.split('#',1)[0].strip()
        if sm == "":
            continue
        eprint(f"Processing {sm}")
        df = process_samplemap(sm, debug=debug)

        if df is None:
            eprint(f"WARNING: {sm} is empty")
            continue

        if df_combined is None:
            df_combined = df
        else:
            df_combined = pd.concat([df_combined, df])

    return df_combined

# read in whitelist_fn
# exclude any row where 'filename' is exact match to any line in whitelist
def whitelist_filter(df, whitelist_fn):
    whitelist = []
    with open(whitelist_fn, 'r') as file:
        for line in file:
            # Each 'line' includes the trailing newline character (\n)
            whitelist.append(line.strip())  

    # do whitelist filter like,
    # https://stackoverflow.com/questions/22392786/excluding-rows-from-a-pandas-dataframe-based-on-column-value-and-not-index-value
    mask = df['path'].isin(whitelist)
    return df[~mask]



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Write out datafiles in a Samplemap.csv table")
    parser.add_argument("-d", "--debug", action="store_true", help="Print debugging information to stderr")
    parser.add_argument("-o", "--output", dest="outfn", required=True, help="Output file name")
    parser.add_argument("-i", "--input", dest="input_path", help="File with paths to Samplemap.csv")
    parser.add_argument("-w", "--whitelist", dest="whitelist_fn", help="Exclude any file which is in this list.  Requires exact string match")
    parser.add_argument("infn", nargs='*', help="Samplemap.csv paths")

    args = parser.parse_args()

    # check for whitelist existence early
    if args.whitelist_fn:
        if not os.path.isfile(args.whitelist_fn):
            eprint("Error: {args.whitelist_fn} does not exist")
            sys.exit(1)

    # We can provide paths to Samplemap.csv in one of two ways:
    # * as command line arguments (infn)
    # * In an "input_path" file, which lists paths to Samplemap.csv
    # The two sources are combined into one list and processed

    sm_list = []
    if len(args.infn) > 0:
        sm_list += args.infn

    if args.input_path:
        with open(args.input_path) as f:
            sm_list += f.read().splitlines()

    smdf = iterate_samplemap_list(sm_list, debug=args.debug)
    if smdf is None:
        eprint("No data found")
        sys.exit()
    smdf = smdf.drop_duplicates()   # this accounts for Samplemap and Samplemap2 sometimes reporting same data


    if args.whitelist_fn:
        smdf = whitelist_filter(smdf, args.whitelist_fn)

    smdf.to_csv(args.outfn, sep="\t", index=False)
    eprint(f"Written to {args.outfn}")


