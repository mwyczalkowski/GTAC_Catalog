# Find all BAM and FASTQ files in these paths:
#    htcf.wustl.edu
#    MGI_adhoc
#    MGI-globus
#    xfer.genome.wustl.edu
# Base dir: /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup

# Usage: find_Samplemap DIR
# DIR is /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/DIR
function find_datafile_bam {
    P=$1
    D=/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup
    CMD="find $D/$P -name \*bam | grep -v md5"
    >&2 echo CMD = $CMD
    eval $CMD
}

function find_datafile_fastq {
    P=$1
    D=/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup
    CMD="find $D/$P -name \*fastq.gz | grep -v md5"
    >&2 echo CMD = $CMD
    eval $CMD
}


function find_datafile {
    find_datafile_bam $1
    find_datafile_fastq $1
}

OUT="dat/DatafileList.dat"

find_datafile MGI-globus > $OUT
find_datafile htcf.wustl.edu >> $OUT
find_datafile MGI_adhoc >> $OUT
find_datafile xfer.genome.wustl.edu >> $OUT

>&2 echo Written to $OUT
