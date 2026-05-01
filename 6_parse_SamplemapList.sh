#DAT="dat/Samplemap-list-short.dat"

DEBUG=1

if [ "$DEBUG" == 1 ]; then
    # use LIST for testing one-off, DAT otherwise
    OUT="dat/SamplemapTable-debug.tsv"
    LIST="/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/xfer.genome.wustl.edu/gxfer1/1001812154160/Samplemap.csv"
    WLIST="dat/whitelist-dev.tsv"
    CMD="python3 src/processSamplemapList.py -o $OUT -d $LIST -w $WLIST"
else
    OUT="dat/SamplemapTable-dev.tsv"
    DAT="dat/Samplemap-list-dev.dat"
    # Parse download project and add accompanying information
    CMD="python3 src/processSamplemapList.py -i $DAT -o $OUT "
fi

>&2 echo $CMD
eval $CMD
