#!/bin/bash
# 시험 시작: 띄우고 주 메뉴에서 전부 열고 1번 칸에 저장
cd "$(dirname "$0")/.."; export PYTHONUTF8=1
python tools/emu.py quick "../Taikou Risshiden V (Korean) (Koei the Best).iso" | tail -1; python tools/menu.py 120 | tail -1; python tools/unlock.py
python tools/emu.py go "shots/z%d.png" "x w4 x w4 x w4 x w5 S1"
