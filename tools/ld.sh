#!/bin/bash
# 메모리 카드 1번 저장을 불러와 3번 칸에 저장: bash tools/ld.sh
cd "$(dirname "$0")/.."; T=200 bash tools/g.sh "L1 w2 o w12 o w4 o w20 o w4 S3 #"
