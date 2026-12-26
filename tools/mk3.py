"""상태 4(새 게임)에서 훅을 걸고 이벤트 검사에 들어갈 때까지 진행 → 상태 3 저장.  TR5B=n python tools/mk3.py [출발칸] [저장칸]"""
import sys,time;sys.path[:0]=['tools'];import ev5,pad,emu
a=sys.argv[1] if len(sys.argv)>1 else '4';b=int(sys.argv[2]) if len(sys.argv)>2 else 3
ev5.load(a);ev5.hook();k=0
while not ev5.U(ev5.Q+16) and k<200:pad.seq('o w.5');k+=1;(k%8==0) and pad.seq('x w.5')
print('훅 진입',ev5.U(ev5.Q+16),k)
if ev5.U(ev5.Q+16):ev5.P().cmd(bytes([9,b]));time.sleep(3);emu.pshot('shots/k3_%s.png'%ev5.N)
