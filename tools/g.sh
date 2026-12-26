#!/bin/bash
# bash tools/g.sh "키열" [모음그림] : 실행하고 화면 모음 shots/m.png
cd "$(dirname "$0")/.."; export PYTHONUTF8=1; D=shots/e${TR5B:-0}; mkdir -p $D; for i in {0..40}; do rm -f $D/s$i.png; done
rm -f ${2:-shots/m.png}; timeout ${T:-170} python tools/emu.py go "$D/s%d.png" "$1" | tail -3; SD=$D python tools/mont.py ${2:-shots/m.png}
