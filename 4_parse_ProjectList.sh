DAT="dat/ProjectList.dat"
OUT="dat/DownloadList.tsv"

# Parse download project and add accompanying information

CMD="python3 src/processProjectList.py -i $DAT -o $OUT"

>&2 echo $CMD
eval $CMD
