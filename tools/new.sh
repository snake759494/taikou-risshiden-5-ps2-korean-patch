#!/bin/bash
# 새 게임(난마~몽환 순서 그대로 첫 시나리오, 도키치로)으로 자유 행동까지 가서 카드 1번·3번 칸 저장
cd "$(dirname "$0")/.."; export PYTHONUTF8=1
T=280 bash tools/g.sh "L1 w1 left w2 o w5 o w18 o w6 o w6 o w6 o w6 o w6 o w20 $(for i in $(seq 45); do echo -n 'o w1.7 '; done)" shots/n.png
T=280 bash tools/g.sh "$(for i in $(seq 62); do echo -n 'o w1.7 '; done) #" shots/n.png
