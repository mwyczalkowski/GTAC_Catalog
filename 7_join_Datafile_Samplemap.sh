
SM="dat/SamplemapTable.tsv" # from 6
DF="dat/DatafileTable.tsv"
DL="dat/DownloadList.tsv"

OUT="dat/BigJoin.tsv"

CMD="python3 src/join_Datafile_Samplemap.py -A $DF -B $SM -C $DL -o $OUT "

>&2 echo $CMD
eval $CMD
