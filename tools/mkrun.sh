#!/bin/bash
# TR5B=n bash tools/mkrun.sh 이름 씨앗 초 상태칸 : 다른 사본에서 무작위 조작(1번 사본의 상태를 가져옴)
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; N=emu$([ -n "$TR5B" ] && echo $((TR5B+1))); [ $N = emu ] || rm -f $N/sstates/*; [ $N = emu ] || cp emu/sstates/*.0$4.p2s $N/sstates/; [ $N = emu ] || cp emu/memcards/*.ps2 $N/memcards/
for i in 1 2 3; do timeout 60 python tools/emu.py quick "../Taikou Risshiden V (Korean) (Koei the Best).iso" | grep -q 준비 && break; done; sleep 8
python tools/mk.py $1 $2 $3 $4; python tools/emu.py stop; python tools/sheet.py $1
