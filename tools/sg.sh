#!/bin/bash
# 공성전 지도가 멈추는지 시험: SKIP=식 bash tools/sg.sh
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; python tools/emu.py stop; rm -f emu/sstates/*; python tools/build.py | grep -E "뺌|이미지" ; python tools/emu.py quick "../Taikou Risshiden V (Korean) (Koei the Best).iso" | tail -1; python tools/menu.py 120 | tail -1 | cut -c1-40
T=200 bash tools/g.sh "x w4 x w4 x w4 left w2 left w2 left w2 # o w6 # down w1 o w5 o w3 o w3 S6 o w3 o w3 o w3 o w5 w3 o w3 # o w3 #" shots/sg.png; grep -c "VifCmd" emu/logs/emulog.txt
