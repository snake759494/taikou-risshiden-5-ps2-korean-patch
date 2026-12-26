"""PINE 기반 백그라운드 패드 입력: scePadRead(0x124b80) 끝에 훅을 걸어 0xF0100 의 마스크(active-high)를 버튼에 합성."""
import struct,time,sys,os
sys.path.insert(0,os.path.dirname(__file__));import pine
CAVE=0xF0000;INJ=0xF0100
BTN=dict(select=0,sel=0,l3=1,r3=2,start=3,up=4,right=5,down=6,left=7,l2=8,r2=9,l1=10,r1=11,tri=12,o=13,x=14,sq=15)
def J(a): return (2<<26)|((a>>2)&0x3ffffff)
def install(p=None):
    p=p or pine.P()
    # 0xF0100 마스크(반), 0xF0104 != 0 이면 자동 연타
    asm=".set noreorder\n"+"""ld $ra,0x40($sp)
 lui $t0,0xf
 beqz $s2,out
 lhu $t2,0x100($t0)
 lw $t1,0x108($t0)
 addiu $t1,$t1,1
 sw $t1,0x108($t0)
 lw $t1,0x104($t0)
 beqz $t1,go
 nop
 lw $t1,0x108($t0)
 srl $t1,$t1,3
 andi $t1,$t1,1
 subu $t1,$zero,$t1
 and $t2,$t2,$t1
go: nor $t2,$t2,$zero
 lhu $t1,2($s2)
 and $t1,$t1,$t2
 sh $t1,2($s2)
out: j 0x124cc4
 nop"""
    from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS64,KS_MODE_LITTLE_ENDIAN
    p.write(CAVE,bytes(Ks(KS_ARCH_MIPS,KS_MODE_MIPS64|KS_MODE_LITTLE_ENDIAN).asm(asm,CAVE)[0]))
    p.write(INJ+4,b'\0'*8)
    p.write(INJ,b'\0\0\0\0')
    p.write(0x124cbc,struct.pack('<I',J(CAVE)))
def set_mask(m,p=None):
    (p or pine.P()).write(INJ,struct.pack('<HBB',m,255 if m>>15&1 else 0,0))
def ticks(p):return struct.unpack('<I',p.read(INJ+8,4)[:4])[0]
def wait(sec,p=None,least=0):
    """게임 프레임(1/60초) 기준으로 기다림. 느릴 때만 길어지고 최대 6배"""
    p=p or pine.P();a=ticks(p);t=time.time();n=max(least,int(sec*50))
    while (ticks(p)-a)&0xffffffff<n and time.time()-t<sec*6+1.5:time.sleep(0.02)
def press(names,hold=0.12,gap=0.2,p=None):
    p=p or pine.P();m=0
    for n in names.split('+'): m|=1<<BTN[n]
    set_mask(m,p);wait(hold,p,5);set_mask(0,p);wait(gap,p,5)
V=3   # 에뮬 배속
FR=60  # 1초당 수직동기 수(gs_nVSyncCount). (0이면 실제 시간으로 기다림). 부하가 심할 때 게임 안 시간으로 기다리기
U=lambda p,a:struct.unpack('<I',p.read(a,4)[:4])[0]
def cwait(a,n,lim,p):
    b=U(p,a);t=time.time()
    while (U(p,a)-b)&0xffffffff<n and time.time()-t<lim:time.sleep(.012)
def fwait(sec,p):cwait(0x65d0c4,sec*60,sec*2+4,p)      # 수직동기 수(게임 안 시간)
def step(n,p):cwait(0x652288,n,2.5,p)                  # 게임 주 반복 수(초당 20)
def tk(p,a,n):
    """게임이 패드를 n번 읽을 때까지(최대 2초)"""
    t=time.time()
    while (ticks(p)-a)&0xffffffff<n and time.time()-t<2:time.sleep(.02)
def seq(s,gap=0.35/2):
    p=pine.P()
    for k in s.split():
        if k[0] in 'SL' and k[1:].isdigit(): p.cmd(bytes([9 if k[0]=='S' else 10,int(k[1:])])); time.sleep(2.5); install(p); continue     # S1 저장, L1 불러오기
        if FR:
            if k[0]=='w' and k[1:2] in tuple('.0123456789'): fwait(float(k[1:]),p);continue
            m=0
            for n in k.split('+'): m|=1<<BTN[n]
            set_mask(m,p);step(2,p);set_mask(0,p);step(4,p);continue
        if k[0]=='w' and k[1:2] in tuple('.0123456789'): time.sleep(float(k[1:])/V);continue
        press(k.rstrip('~'),hold=(.07 if k[-1]=='~' else .2)/V,gap=gap,p=p)
if __name__=='__main__':
    if sys.argv[1]=='install': install()
    else: seq(' '.join(sys.argv[1:]))
