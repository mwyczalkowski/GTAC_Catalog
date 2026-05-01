# Matthew Wyczalkowski
# m.wyczalkowski@wustl.edu
# Washington University School of Medicine

import argparse
import sys, os
import pandas as pd

pd.set_option("display.max_colwidth", 1000)

# https://stackoverflow.com/questions/5574702/how-do-i-print-to-stderr-in-python
# Usage: eprint("Test")
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

def process_datafile(infn, dl):
    allRows = []
    with open(infn) as f:
        for datafile in f:
            datafile = datafile.strip()
            if not os.path.isfile(datafile):
                raise Exception(f"{datafile} does not exist")

            ll = [pp in datafile for pp in dl['project_path']]
            matched = dl[ll]

            # if more than one match, use the longest match (this might match e.g. .../MGI-globus/SR007824_2 and .../MGI-globus/SR007824_2)
            if len(matched) > 1:
                longest_ix = matched.project_path.str.len().idxmax()
                matched_project_name = matched['project_name'][longest_ix]
#                eprint(f"More than one project matches dataset {datafile}:\n {matched}")
#                eprint(f"Going with: {matched_project_name}")
            elif len(matched) == 0:
                raise Exception(f"Project unmatched for {datafile}")
            else:
                matched_project_name = matched['project_name'].tolist()[0]

            # TODO: continue here
            # here we're doing a join of sorts with the project list based on paths

            path, filename = os.path.split(datafile)
            filesize = os.path.getsize(datafile)
            r = pd.Series({'datafile':datafile, 'project_path':path, 'filename':filename, 'filesize':filesize, 'project_name':matched_project_name})
            allRows.append(r)

    return pd.DataFrame(allRows)



# As input we expect a list of datafiles, full paths
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect details about Datafiles")
    parser.add_argument("-d", "--debug", action="store_true", help="Print debugging information to stderr")
    parser.add_argument("-i", "--input", dest="infn", help="Input Datafile List")
    parser.add_argument("-o", "--output", dest="outfn", help="Output file name")
    parser.add_argument("-l", "--download_list", dest="download_list_fn", help="Filename to DownloadList file")

    args = parser.parse_args()

    dl = pd.read_csv(args.download_list_fn, sep="\t")

    df = process_datafile(args.infn, dl)

    eprint(f"Writing to {args.outfn}")
    df.to_csv(args.outfn, sep="\t", index=False)


