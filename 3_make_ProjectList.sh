## htcf.wustl.edu
D=/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup
paste <(ls -d $D/htcf.wustl.edu/files/*/*) <(ls -d $D/htcf.wustl.edu/files/*/* | xargs basename -a) > dat/PL1.tmp

## MGI_adhoc
paste <(ls -d $D/MGI_adhoc/*) <(ls -d $D/MGI_adhoc/* | xargs basename -a) > dat/PL2.tmp

## MGI-globus
paste <(ls -d $D/MGI-globus/*) <(ls -d $D/MGI-globus/* | xargs basename -a) > dat/PL3.tmp

## xfer.genome.wustl.edu
paste <(ls -d $D/xfer.genome.wustl.edu/gxfer1/*) <(ls -d $D/xfer.genome.wustl.edu/gxfer1/* | xargs basename -a) > dat/PL4.tmp

TMPS="dat/PL1.tmp dat/PL2.tmp dat/PL3.tmp dat/PL4.tmp"
OUT="dat/ProjectList.dat"

sort -u $TMPS > $OUT
#rm $TMPS

>&2 echo Written to $OUT
