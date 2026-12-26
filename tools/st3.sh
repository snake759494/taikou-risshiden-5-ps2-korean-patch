#!/bin/bash
# bash tools/st3.sh a b c : 재빌드 뒤 세 에뮬의 상태 1·2·4(직업 a b c)·3(이벤트 대기)을 만든다
cd "$(dirname "$0")/.."; export PYTHONUTF8=1
T=120 bash tools/g.sh "L1 w1 left w2 left w2 o w6 x w7 S2" >/dev/null 2>&1
for n in 1 2; do TR5B=$n bash tools/par.sh "1 2" >/dev/null 2>&1 & done; wait
bash tools/nw.sh 0 $1 4 >/dev/null 2>&1 & bash tools/nw.sh 1 $2 4 >/dev/null 2>&1 & bash tools/nw.sh 2 $3 4 >/dev/null 2>&1 & wait
timeout 400 python tools/mk3.py 2>&1 | tail -1 & TR5B=1 timeout 400 python tools/mk3.py 2>&1 | tail -1 & TR5B=2 timeout 400 python tools/mk3.py 2>&1 | tail -1 & wait
ls emu*/sstates | grep -c 03.p2s
