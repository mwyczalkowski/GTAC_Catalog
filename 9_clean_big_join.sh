
IN="dat/BigJoin-md5.tsv"
#IN="dat/BigJoin-dev.tsv"
OUT="dat/storage1-GTAC-Catalog.tsv"
LM="curated_data/LibraryMap.tsv"     # this is hand-curated

CMD="python3 src/process_library_name.py -i $IN -o $OUT -l $LM"

>&2 echo $CMD
eval $CMD
