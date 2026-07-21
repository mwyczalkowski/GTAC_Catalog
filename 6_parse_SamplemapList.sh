#DAT="dat/Samplemap-list-short.dat"

DEBUG=0

if [ "$DEBUG" == 1 ]; then
    # use LIST for testing one-off, DAT otherwise
    OUT="dat/SamplemapTable-debug.tsv"
    LIST="/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/MGI-globus/SR005738/Samplemap.csv"
    WLIST="curated_data/whitelist-20260501.tsv"
    CMD="python3 src/processSamplemapList.py -o $OUT -d $LIST -w $WLIST"
else
    OUT="dat/SamplemapTable.tsv"
#    DAT="dat/Samplemap-list-debug.dat"
    DAT="curated_data/Samplemap-list-E.dat"  
    # Parse download project and add accompanying information
    WLIST="curated_data/whitelist-20260501.tsv"
    CMD="python3 src/processSamplemapList.py -i $DAT -o $OUT -w $WLIST"
fi

>&2 echo $CMD
eval $CMD
