#!/bin/bash
# 다시 빌드하고 시험 시작 상태까지
set -o pipefail; cd "$(dirname "$0")/.."; export PYTHONUTF8=1; python tools/emu.py stop; for i in 1 2; do TR5B=$i python tools/emu.py stop; done; rm -f emu/sstates/*; python tools/build.py | tail -4 && bash tools/boot.sh
