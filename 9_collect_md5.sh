
IN="dat/storage1-GTAC-Catalog.20260521.tsv"
#IN="tmp/storage1-GTAC-Catalog.short.tsv"
OUT="dat/md5-dev.tsv"
CALC="/storage1/fs1/m.wyczalkowski/Active/ProjectStorage/Analysis/FSAudit/mwyczalkowski.20250815/mwyczalkowski.20250815.filelist.gt_1Gb_md5.tsv.gz"
#CALC="/storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup/Work/20260429.GTAC_Catalog/tmp/filelist-md5-short.tsv"

CMD="python3 src/gather_md5.py -r -i $IN -o $OUT -c $CALC"

>&2 echo $CMD
eval $CMD
