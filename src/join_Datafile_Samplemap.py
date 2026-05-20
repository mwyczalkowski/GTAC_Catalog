# Matthew Wyczalkowski
# m.wyczalkowski@wustl.edu
# Washington University School of Medicine


import argparse
import sys, os
import pandas as pd

# https://stackoverflow.com/questions/5574702/how-do-i-print-to-stderr-in-python
# Usage: eprint("Test")
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

def merge_datafile_samplemap(df, sm):
    eprint(f"Join A")
    eprint(f"Columns df:\n{df.columns}")
    # Index(['datafile', 'project_path', 'filename', 'filesize', 'project_name'], dtype='object')
    eprint(f"Columns sm:\n{sm.columns}")
    # Index(['library_name', 'filename', 'path', 'path_valid'], dtype='object')

    df = df.rename(columns={'datafile': 'path'})

    # I want to keep filename_y

    # Retain only the samplemap entries which have a valid path, then remove that column
    # update: we are keeping valid and invalid paths
    # sm = sm[sm['path_valid']]
    sm = sm.drop(['filename'], axis=1)
    eprint(f"df shape: {df.shape}")
    eprint(f"sm shape : {sm.shape}")

#    eprint(f"df\n{df}")
#    eprint(f"sm\n{sm}")
    # https://stackoverflow.com/questions/53645882/pandas-merging-101
    #joined = df.merge(sm, on="path", how="right", indicator=True)
    joined = df.merge(sm, on="path", how="outer", indicator=True)
    eprint(f"joined shape: {joined.shape}")
    eprint(f"Joined A columns:\n{joined.columns}")
#    eprint(f"joined\n{joined}")

    return joined

def merge_download(mg, dl):
    eprint("Join B")
    eprint(f"Columns mg:\n{mg.columns}")
    # Index(['path', 'project_path', 'filename', 'filesize', 'project_name', 'library_name', '_merge'], dtype='object')
    eprint(f"Columns dl:\n{dl.columns}")
    # Index(['project_path', 'project_name', 'project_type', 'samplemapPath', 'files_of_interest'], dtype='object')

    # mg = mg.drop(['_merge'], axis=1)    # maybe we want to keep this but rename it?
    mg = mg.rename(columns={"_merge": "_mergeA"})

    dl = dl.drop(['project_path'], axis=1)

    # https://stackoverflow.com/questions/53645882/pandas-merging-101
    #joined = mg.merge(dl, on="project_name", how="right", indicator=True)
    joined = mg.merge(dl, on="project_name", how="outer", indicator=True)
    eprint(f"joined shape: {joined.shape}")
    joined = joined.rename(columns={"_merge": "_mergeB"})
    eprint(f"Joined B columns:\n{joined.columns}")
#    eprint(f"joined\n{joined}")

    return joined

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Join DatafileTable and SamplemapTable")
    parser.add_argument("-d", "--debug", action="store_true", help="Print debugging information to stderr")
    parser.add_argument("-o", "--output", dest="outfn", required=True, help="Output file name")
    parser.add_argument("-A", dest="datafile_fn", required=True, help="Path to DatafileTable.csv")
    parser.add_argument("-B", dest="samplemap_fn", required=True, help="Path to SamplemapTable.csv")
    parser.add_argument("-C", dest="download_fn", required=True, help="Path to DownloadList.csv")
#    parser.add_argument("infn", nargs='+', help="Input Samplemap.csv paths")

    args = parser.parse_args()

    df = pd.read_csv(args.datafile_fn, sep="\t")
    df['filesize'] = df['filesize'].astype('Int64')

    sm = pd.read_csv(args.samplemap_fn, sep="\t")
    dl = pd.read_csv(args.download_fn, sep="\t")
    joined = merge_datafile_samplemap(df, sm) # filesize is float
    j2 = merge_download(joined, dl)

    eprint(f"Written to {args.outfn}")
    j2.to_csv(args.outfn, index=False, sep="\t") 

