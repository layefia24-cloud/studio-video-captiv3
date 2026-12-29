#!/bin/bash
# assembler.sh <W> <sortie> : page de la visite interactive (les maisons sont ajoutées par web.py)
cd "$(dirname "$0")"; mkdir -p "$2"; cp index.html visite.js "$2/"; sed "s#from 'three'#from './three.module.js'#" ../moteur.js > "$2/moteur.js"; cp "$1"/js/node_modules/three/build/three.{module,core}.js "$2/"
