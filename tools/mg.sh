#!/bin/bash
# 미니게임 n번을 상태 8번(목록)에서 실행: bash tools/mg.sh n → shots/mg_n.png
cd "$(dirname "$0")/.."; d=""; for i in $(seq 1 $1); do d="$d down w.8"; done
T=200 bash tools/g.sh "L8 w1 o w5 $d # o w6 # down w.6 o w3 # o w3 # o w2 # o w2 # x w2 up w.6 o w4 # o w3 # o w3 left w.5 o w2 # right w.4 o w4 # down w.5 o w5 #" shots/mg_$1.png
