
DF="dat/DatafileTable.tsv"
SM="dat/SamplemapTable.tsv"
DL="dat/ProjectList/DownloadList.20250822.dat"

OUT="dat/DatafileSamplemapDownloadlistJoin.tsv"

CMD="python3 src/join_Datafile_Samplemap.py -A $DF -B $SM -C $DL -o $OUT "

>&2 echo $CMD
eval $CMD
