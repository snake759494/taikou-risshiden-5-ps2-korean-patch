#!/bin/bash
# bash tools/bt.sh ISO파일 "키열" 출력 : 띄우고 키열 실행, 화면을 한 장으로
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; rm -f shots/s*.png
timeout 60 python tools/emu.py quick "$1"; timeout ${T:-60} python tools/emu.py go "shots/s%d.png" "$2"
python tools/mont.py ${3:-shots/m.png}; grep -i "miss\|error\|exception" emu/logs/emulog.txt | sort | uniq -c | head -${N:-6}
