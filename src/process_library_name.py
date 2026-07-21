# Matthew Wyczalkowski
# m.wyczalkowski@wustl.edu
# Washington University School of Medicine

# Ad hoc processing of BigJoin dataset
# * Adds library name based on filename or path informatin
# * removes debugging columns

#     1  path    /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/MGI-globus/SR007824_2/CPT007882_0004_Df1/SMRTcell1/fail_reads/m84081_250628_003659_s4.fail_reads.bc2023.bam
#     2  project_path    /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/MGI-globus/SR007824_2/CPT007882_0004_Df1/SMRTcell1/fail_reads
#     3  filename    m84081_250628_003659_s4.fail_reads.bc2023.bam
#     4  filesize    105704175984
#     5  project_name    SR007824_2
#     6  library_name
#  *  7  path_valid
#  *  8  _mergeA left_only
#     9  project_type    PacBio
#    10  samplemapPath   None
#    11  files_of_interest   None
#  * 12  _mergeB both

#     1	path	/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/MGI-globus/SR007824/CPT037958_0002Y1_de1/SMRTcell1/fail_reads/m84081_250603_210356_s2.fail_reads.unassigned.bam
#     2	project_path	/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/MGI-globus/SR007824/CPT037958_0002Y1_de1/SMRTcell1/fail_reads
#     3	filename	m84081_250603_210356_s2.fail_reads.unassigned.bam
#     4	filesize	44049798562
#     5	project_name	SR007824
#     6	library_name
# *   7	path_valid
# *   8	_mergeA	left_only
#     9	project_type	PacBio
#    10	samplemapPath	None
#    11	files_of_interest	None
# *  12	_mergeB	both
# *  13	inherited_md5
#    14	calculated_md5	d7058dfdb9844dbdf48e28d51c819665

import argparse
import sys, os, math, re
import pandas as pd

pd.set_option("display.max_colwidth", 1000)

# https://stackoverflow.com/questions/5574702/how-do-i-print-to-stderr-in-python
# Usage: eprint("Test")
def eprint(*args, **kwargs):
    print(*args, file=sys.stderr, **kwargs)

def guess_library_name(path, protocol):
    # For PacBio data the library name is 3 directory names back, e.g. CPT007882_0004_Df1 for the example below:
    # /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/MGI-globus/SR007824_2/CPT007882_0004_Df1/SMRTcell1/fail_reads/m84081_250628_003659_s4.fail_reads.bc2023.bam
    library_name = None
    if protocol == "PacBio":
        tok = path.split('/')
        library_name = tok[-4]
        return library_name

    # for Xenum data, use the directory name with leading `output-` string stripped, e.g., XETG00063__0010025__S17-6773-A2Us1_1__20240223__174236 for,
    # /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/MGI-globus/AndrewH_Ding_PDAC-precan_20240223/output-XETG00063__0010025__S17-6773-A2Us1_1__20240223__174236/experiment.xenium
    if protocol == "Xenium":
        tok = path.split('/')
        library_name = tok[-2]
        library_name = library_name[7:]
        return library_name

    filename = os.path.basename(path)
    if protocol == "CellRanger":
        library_name = filename.split('.')[0]
        eprint(f"CellRanger DEBUG: {library_name} from {filename}")
        return library_name

    # For cell ranger data, assumed library name is Anything before first `.` of filename, e.g. H_YZ-NSCLC_Patient_8-MC1_5p-NSCLC8-CTL-B_5p for the example
    #   /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/xfer.genome.wustl.edu/gxfer1/27659424519831/H_YZ-NSCLC_Patient_8-MC1_5p-NSCLC8-CTL-B_5p.prod-cwl.10x_scRNA.tar.gz

    if filename.endswith(".fastq.gz"):
        # illumina naming conventions: https://support.illumina.com/help/BaseSpace_Sequence_Hub_OLH_009008_2/Source/Informatics/BS/NamingConvention_FASTQ-files-swBS.htm
        pattern = r"^(.+?)(?=_S\d+_)"
        match = re.match(pattern, filename)
        if match:
            library_name = match.group(1)
            print(f"fastq.gz library name lookup: {filename} -> Sample: {library_name}")
            return library_name

        # Sometimes this doesn't match, e.g., pv-pkd-14755-rna.CACACTGTTG-ATTCCACACT.H3YVJDSXY_CACACTGTTG-ATTCCACACT_L001_R1.fastq.gz
        # In that case, just take the first token delimited by period.  This may need to be modified since
        library_name = filename.split('.')[0]
        return library_name

    # genome_accepted_hits.bam
    # /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/htcf.wustl.edu/files/mMgz7rXY/Li_s4794_MGI0090_Human/resl5e-14540-ct2-rna.GTCGGAGC-GGTTATAA/resl5e-14540-ct2-rna.GTCGGAGC-GGTTATAA.genome_accepted_hits.bam
    if filename.endswith(".genome_accepted_hits.bam"):
        #library_name = filename.removesuffix(".genome_accepted_hits.bam")
        library_name = filename[:-25]
        print(f".genome_accepted_hits.bam library name lookup: {filename} -> Sample: {library_name}")
        return library_name

def process_dataset(infn, library_table):
    df = pd.read_csv(infn, sep="\t", dtype=str, keep_default_na=False)

    newdf = []  # list of series
    for ix, r in df.iterrows():
        library_name = r['library_name']
        if r['path'] in library_table.values:
            f = library_table[library_table['path'] == r['path']]['library_name']
            library_name = f.iloc[0]
            eprint(f"Library lookup {library_name} for {r['path']}")
            r['path_valid'] = "LibraryLookup"

        elif not r['library_name']:
            library_name = guess_library_name(r['path'], r['project_type'])
            r['path_valid'] = "LibraryGuess"

        r['library_name'] = library_name

        newdf.append(r)

    return pd.DataFrame(newdf)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect details about download projects")
    parser.add_argument("-d", "--debug", action="store_true", help="Print debugging information to stderr")
    parser.add_argument("-i", "--input", dest="infn", required=True, help="Input file name")
    parser.add_argument("-o", "--output", dest="outfn", required=True, help="Output file name")
    parser.add_argument("-l", "--library_map", dest="libraryfn", required=True, help="Name of optional library map")
    parser.add_argument("-r", "--retain_cols", dest="retain_cols", action="store_true", help="Retain debugging columns")

    args = parser.parse_args()

    # this will overwrite any other library definitions
    if args.libraryfn:
        library_table = pd.read_csv(args.libraryfn, sep="\t")

    df = process_dataset(args.infn, library_table)

    # Drop these columns
    if not args.retain_cols:
        # Also drop rows where _mergeB is right_only.  These are rows where a project is listed but no files were found
        df = df[df._mergeB != "right_only"]

        # likewise drop rows where mergeB is left_only and mergeA is right_only.  These are files which were supposed to exist based on Samplemap but are not on disk
        unfound = (df._mergeA == 'right_only') & (df._mergeB == 'left_only')
        df = df[~unfound]

        df = df.drop(columns=["path_valid", "_mergeA", "_mergeB", "inherited_md5"])
        df = df.rename(columns={'calculated_md5': 'md5'})

    eprint(f"Writing to {args.outfn}")
    df.to_csv(args.outfn, sep="\t", index=False)


