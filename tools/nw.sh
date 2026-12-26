#!/bin/bash
# bash tools/nw.sh 에뮬(0~2) "아래키 수" 상태칸 : 주 메뉴(2번)에서 직업별 새 게임
cd "$(dirname "$0")/.."; [ $1 != 0 ] && export TR5B=$1; d=""; for i in $(seq 1 $2); do d="$d down w.8"; done
T=280 bash tools/g.sh "L2 w2 right w3 o w9 o w5 o w5 o w4 $d # o w5 # o w5 # o w5 # o w9 w3 # o w4 o w4 # o w4 # o w4 # o w4 # o w4 # o w4 # S$3 w1" shots/n$3_$1.png
