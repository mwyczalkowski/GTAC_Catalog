DAT="curated_data/ProjectList.dat"
OUT="dat/DownloadList.tsv"

# Parse download project and add accompanying information
# Note that "Unspecified" means that Samplemap.csv exists but does not have a Protocol column

CMD="python3 src/processProjectList.py -i $DAT -o $OUT"

>&2 echo $CMD
eval $CMD
