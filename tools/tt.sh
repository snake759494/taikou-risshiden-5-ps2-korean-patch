#!/bin/bash
# bash tools/tt.sh "되돌릴 패치들" : 패치를 되돌려 부팅만 시험
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; python tools/emu.py stop; python tools/tog.py $1 || exit
timeout 40 python tools/emu.py quick "../Taikou Risshiden V (Korean) (Koei the Best).iso"; sleep 4
echo "== [$1] 살아 있음: $(tasklist | grep -c tr5) / $(grep -a 'TLB\|Address' emu/logs/emulog.txt | head -1)"; python tools/emu.py stop
