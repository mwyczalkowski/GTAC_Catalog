# Find all BAM and FASTQ files in these paths:
#    htcf.wustl.edu
#    MGI_adhoc
#    MGI-globus
#    xfer.genome.wustl.edu
# Base dir: /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup

D="/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup"
# Usage: find_Samplemap DIR
# DIR is /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/DIR
function find_datafile_bam {
    P=$1
    CMD="find $D/$P -name \*bam | grep -v md5"
    >&2 echo CMD = $CMD
    eval $CMD
}

function find_datafile_fastq {
    P=$1
    CMD="find $D/$P -name \*fastq.gz | grep -v md5"
    >&2 echo CMD = $CMD
    eval $CMD
}

function find_datafile_cram {
    P=$1
    CMD="find $D/$P -name \*cram | grep -v md5"
    >&2 echo CMD = $CMD
    eval $CMD
}

# Report on the existence of the file experiment.xenium
function find_datafile_xenium {
    P=$1
    CMD="find $D/$P -name experiment.xenium | grep -v md5"
    >&2 echo CMD = $CMD
    eval $CMD
}

function find_10x_cell_ranger {
    P=$1
    #CMD="find $D/$P ( -name \*10x_scRNA.tar.gz -o -name \*10x_scVDJ_tcell.tar.gz -o \*10x_scBarcode.tar.gz ) | grep -v md5"
    CMD="find $D/$P -name \*10x_scRNA.tar.gz -o -name \*10x_scVDJ_tcell.tar.gz -o -name \*10x_scBarcode.tar.gz | grep -v md5"
    >&2 echo CMD = $CMD
    eval $CMD
}

function find_datafile {
    find_datafile_bam $1
    find_datafile_fastq $1
    find_datafile_cram $1
    find_datafile_xenium $1
    find_10x_cell_ranger $1
}

OUT="dat/DatafileList.dat"

find_datafile MGI-globus > $OUT
find_datafile htcf.wustl.edu >> $OUT
find_datafile MGI_adhoc >> $OUT
find_datafile xfer.genome.wustl.edu >> $OUT

>&2 echo Written to $OUT
