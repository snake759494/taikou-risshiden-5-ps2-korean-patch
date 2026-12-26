#!/bin/bash
# TR5B=n bash tools/par.sh 상태칸 : 2·3번 에뮬을 띄우고 1번의 상태를 복사해 둠
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; N=emu$((TR5B+1)); rm -f $N/sstates/*.p2s; for k in $1; do cp emu/sstates/*.0$k.p2s $N/sstates/; done; cp emu/memcards/*.ps2 $N/memcards/
for i in 1 2 3; do timeout 60 python tools/emu.py quick "../Taikou Risshiden V (Korean) (Koei the Best).iso" | grep -q 준비 && break; done; sleep 8
