# Find all Samplemap files in these paths:
#    htcf.wustl.edu
#    MGI_adhoc
#    MGI-globus
#    xfer.genome.wustl.edu
# Base dir: /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup

# Usage: find_Samplemap DIR
# DIR is /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/DIR
function find_Samplemap {
    P=$1
    D=/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup
    CMD="find $D/$P -name \*amplemap\* | grep -v md5"

    >&2 echo CMD = $CMD
    eval $CMD
}

mkdir -p dat

OUT="dat/Samplemap-list-A.dat"

find_Samplemap MGI-globus > $OUT
find_Samplemap htcf.wustl.edu >> $OUT
find_Samplemap MGI_adhoc >> $OUT
find_Samplemap xfer.genome.wustl.edu >> $OUT

>&2 echo Written to $OUT
