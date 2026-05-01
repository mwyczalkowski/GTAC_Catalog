DAT="dat/DatafileList.dat"
#DAT="dat/DatafileList-short.dat"
OUT="dat/DatafileTable.tsv"

DLL="dat/DownloadList.tsv"
#DLL="dat/ProjectList/DLL.short.dat"      # testing

# Parse download project and add accompanying information

CMD="python3 src/processDatasetList.py -i $DAT -o $OUT -l $DLL"

>&2 echo $CMD
eval $CMD
