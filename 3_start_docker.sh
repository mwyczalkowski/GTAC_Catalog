# Starting docker on compute1
# Based on /home/m.wyczalkowski/Projects/FSAudit/dinglab.20250701/3_start_docker.sh

BIN="/home/m.wyczalkowski/bin/WUDocker/start_docker.sh"

# https://docs.google.com/spreadsheets/d/1O3iBAwbb6m3az-yeGyv-57zw1ByuolYjfMtuHe95Ej4/edit?gid=0#gid=0
IMAGE="mwyczalkowski/python3-util:20250130"

ARGS=""

VOLS="/home/m.wyczalkowski /storage1/fs1/m.wyczalkowski/Active/Primary/HTAN.backup /storage1/fs1/m.wyczalkowski/Active/ProjectStorage/Analysis"


bash $BIN $ARGS -r -M compute1 -I $IMAGE $VOLS
