#!/bin/bash
# tout.sh <W> <nom> <taille cartes> <échantillons> : construit, éclaire, exporte
set -e; cd "$(dirname "$0")"; P=$1/v/bin/python
$P cuire.py $1 $2 $3 $4 > $1/$2.log 2>&1; $P export3d.py $1 $2 >> $1/$2.log 2>&1; tail -1 $1/$2.log
