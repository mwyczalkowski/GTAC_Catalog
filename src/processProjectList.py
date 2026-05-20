# Matthew Wyczalkowski
# m.wyczalkowski@wustl.edu
# Washington University School of Medicine

import argparse
import sys, os
import pandas as pd
from pathlib import Path

pd.set_option("display.max_colwidth", 1000)

# https://stackoverflow.com/questions/5574702/how-do-i-print-to-stderr-in-python
# Usage: eprint("Test")
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

# https://stackoverflow.com/questions/800197/how-to-get-all-of-the-immediate-subdirectories-in-python
# returns a list of all directories in this path
def get_immediate_subdirectories(a_dir):
    return [name for name in os.listdir(a_dir)
            if os.path.isdir(os.path.join(a_dir, name))]

def get_files(a_dir):
    if a_dir is None:
        return []
    return [name for name in os.listdir(a_dir)
            if os.path.isfile(os.path.join(a_dir, name))]

# Returns the Protocol field of the first row of the Samplemap, if it exists.  None otherwise
def getSamplemapProtocol(samplemapfn):
    df = pd.read_csv(samplemapfn)
    
    header = df.columns
    if ("Protocol" in header):
        v = df["Protocol"]
        if len(v) > 0:
            return v[0]
        else:
            assert(f"Weird protocol in {samplemapfn}")
    else:
        return None

# Empirically guess what project type this is
def guess_project_type(project_path):
    dirs = get_immediate_subdirectories(project_path)

# for PacBio, there is a directory named "SMRTcell1"
    if os.path.isdir(f"{project_path}/SMRTcell1"):
        return "PacBio"
    if (len(dirs) > 0 and os.path.isdir(f"{project_path}/{dirs[0]}/SMRTcell1")):
        return "PacBio"

# if it has summary_of_services.html, mark it as such.  not entirely clear what exactly this is
    if os.path.isfile(f"{project_path}/summary_of_services.html"):
        return "Summary of Services analysis"

# xenium runs will have a number of subdirectories from the project directory, and each of these will have a file named "experiment.xenium"     
    if (len(dirs) > 0 and os.path.isfile(f"{project_path}/{dirs[0]}/experiment.xenium")):
        return "Xenium"

# Cell Ranger directories have filenames like H_YZ-NSCLC_Patient_8-MC1_5p-NSCLC8-CTL-B_5p.prod-cwl.10x_scRNA.tar.gz
    if any(Path(project_path).glob(f"*.10x_scRNA.tar.gz")):
        return "CellRanger"

# if subdirs have file genome_accepted_hits.bam then we're of that type
# not sure what type of analysis this is, exactly
    if (len(dirs) > 0):
        files = get_files(f"{project_path}/{dirs[0]}")
        for f in files:
            if f.endswith("genome_accepted_hits.bam"):
                return "genome_accepted_hits"
            
# try to figure out protocol from Samplemap Protocol
    samplemapPath = f"{project_path}/Samplemap.csv"
    if (os.path.isfile(samplemapPath)):
        protocol = getSamplemapProtocol(samplemapPath)
    
        if protocol: 
            return protocol

        return "Unspecified"  # means that Samplemap.csv exists but does not have a Protocol column

    return "Unknown"

def get_additional_files(project_path):
# Return a list of paths to other documentation files which may document the experiment.  The types of files we are
# interested in are documented in these two "atypical_files" documents:
# /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/MGI-globus/atypical_files.txt
# /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/xfer.genome.wustl.edu/atypical_files.txt
# Generally, we want all the following files:
# Files with the following extensions,
# csv (excluding Samplemap.csv)
# html, txt, md, tsv, xlsx, svg

    files_of_interest = []
    extensions_of_interest = [".csv", ".html", ".txt", ".md", ".tsv", ".xlsx", ".svg"]
    files_to_ignore = ["Samplemap.csv"]
    for f in get_files(project_path):
        if f in files_to_ignore:
            continue
        

        fn, ext = os.path.splitext(f)
        if ext in extensions_of_interest:
            files_of_interest.append(f)
     
    return files_of_interest

def process_project(fn):
    df = pd.read_csv(fn, names=["project_path", "project_name"], sep="\t")

    newdf = []  # list of series
    for ix, r in df.iterrows():
        project_path = r['project_path'] 
        eprint("Processing " + project_path)
        if not os.path.isdir(project_path):
            eprint(f"ERROR: {project_path} does not exist or is not a directory")
            continue

        project_type = guess_project_type(project_path)
        if project_type == "Unknown":
            # sometimes, data resides in a "Transfer" subdirectory, but is otherwise processed the same way
            if os.path.isdir(f"{project_path}/Transfer"):
                project_path = f"{project_path}/Transfer"
                project_type = guess_project_type(project_path)
        r['project_path'] = project_path
        r['project_type'] = project_type

        samplemapPath = f"{project_path}/Samplemap.csv"
        if not os.path.isfile(samplemapPath):
            samplemapPath = "None"
        r['samplemapPath'] = samplemapPath

        files_of_interest = get_additional_files(project_path)
        if len(files_of_interest) == 0:
            r['files_of_interest'] =  "None"
        else:
            r['files_of_interest'] =  ";".join(files_of_interest)

        newdf.append(r)

    return pd.DataFrame(newdf)



if __name__ == "__main__":
  parser = argparse.ArgumentParser(description="Collect details about download projects")
  parser.add_argument("-d", "--debug", action="store_true", help="Print debugging information to stderr")
  parser.add_argument("-i", "--input", dest="infn", help="Input ProjectList")
  parser.add_argument("-o", "--output", dest="outfn", help="Output file name")

  args = parser.parse_args()

  df = process_project(args.infn)

  eprint(f"Writing to {args.outfn}")
  df.to_csv(args.outfn, sep="\t", index=False)


