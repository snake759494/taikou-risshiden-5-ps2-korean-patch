"""이벤트 구간 강제 재생.  TR5B=n python tools/ev5.py hook            : 훅만 건다(다음 이벤트 검사 때 대기 상태로 들어감)
   TR5B=n python tools/ev5.py run 상태칸 나머지 나눔 [초]             : (차례%나눔==나머지)인 구간을 차례로 재생, out/ev5_n.txt 에 기록
   TR5B=n python tools/ev5.py one 상태칸 블록 구간 [찍을 간격 초]      : 한 구간만 재생하며 화면 저장"""
import sys,struct,time,os,re;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
import pine,pad,emu
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS32,KS_MODE_LITTLE_ENDIAN
Q=0xA0000;C=0xA8000;SITE=0x234d24;ORG=0x234a00;EXEC=0x2345b0;EXITF=0x6d3dbc
N=os.environ.get('TR5B','0');p=None
def P():
    global p
    if p is None:p=pine.P()
    return p
U=lambda a:struct.unpack('<I',P().read(a,4)[:4])[0]
W=lambda a,v:P().write(a,struct.pack('<I',v&0xffffffff))
def hook():
    s=f"""
    addiu $sp,$sp,-32
    sw $ra,0($sp)
    sw $s0,4($sp)
    sw $s1,8($sp)
    move $s1,$a0
    lui $s0,{Q>>16}
li $t0,1
    sw $t0,16($s0)
w:  lw $t0,0($s0)
    li $t1,1
    bne $t0,$t1,w
    nop
    lui $t0,{(EXITF+0x8000)>>16}
    sw $zero,{(EXITF&0xffff)-(0x10000 if EXITF&0x8000 else 0)}($t0)
    li $t1,2
    sw $t1,0($s0)
    lw $a1,4($s0)
    lw $a2,8($s0)
    jal {EXEC}
    move $a0,$s1
    sw $v0,12($s0)
    li $t1,3
    sw $t1,0($s0)
    b w
    nop
    """
    k=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN);b,_=k.asm(".set noreorder\n"+s,C)
    P().write(C,bytes(b));W(Q,0);W(Q+16,0);W(SITE,0x0c000000|C>>2)
def load(st):
    P().cmd(bytes([10,int(st)]));time.sleep(1.2);pad.install(P())
def segs():
    import evt,fs,units,pickle
    E=fs.E;T=units.load_ev();t=struct.unpack_from('<166I',E,0x536580-0x100000+0x80);R=[]
    def cnt(tr):return sum((o in units.TXT)+(cnt(c) if c is not None else 0) for o,h,c,tl in tr)
    for i in range(166):
        fl=244+2*i
        for j in range(evt.u32(fs.get(fl),4)):R.append((cnt(T[fl,j][0]),i,t[i],j))
    return R
def auto(on,m=1<<13):
    W(pad.INJ+4,1 if on else 0);pad.set_mask(m if on else 0,P())
def play(key,j,lim,shot=None,gap=6):
    """돌려줌: (결과, 초). 결과 0=끝, 1=시간 초과, 2=나가기 요청"""
    W(Q+4,key);W(Q+8,j);W(Q,1);t=time.time();auto(1);k=0;nx=t+1.2;r=1;alt=0
    while time.time()-t<lim:
        time.sleep(.05);q=U(Q)
        if q==3:r=0;break
        if U(EXITF):r=2;break
        if shot and time.time()>nx:
            emu.pshot(shot%k);k+=1;nx=time.time()+gap
    auto(0);return r,time.time()-t
def duel(r=1):
    """대결을 하지 않고 결과(1=승, 2=패)로 돌아오게"""
    k=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN);b,_=k.asm(f'.set noreorder\nlhu $v0,0x10($a0)\nori $v0,$v0,{r}\njr $ra\nsh $v0,0x10($a0)',0x1c9840);P().write(0x1c9840,bytes(b))
def steps(key,j,n,name):
    """한 쪽씩 넘기며 화면 저장"""
    W(Q+4,key);W(Q+8,j);W(Q,1);k=0;last=None;time.sleep(.6)
    for _ in range(int(os.environ.get('SK','0'))):pad.seq('o w.4 o w.4')
    while k<n and U(Q)!=3 and not U(EXITF):
        f='shots/%s_%d.png'%(name,k);emu.pshot(f);k+=1;pad.seq('o w.6 o w.6')
    return k,U(Q)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='hook':hook()
    elif c=='state':print(U(Q),U(SITE)==(0x0c000000|C>>2))
    elif c=='one':
        load(sys.argv[2]);print(play(int(sys.argv[3],16),int(sys.argv[4]),float(os.environ.get('LIM','60')),'shots/ev_%d.png',float(sys.argv[5]) if len(sys.argv)>5 else 1))
    elif c=='read':
        load(sys.argv[2]);duel();print(steps(int(sys.argv[3],16),int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]))
    elif c=='run':
        st,a,b=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);end=time.time()+float(sys.argv[5]) if len(sys.argv)>5 else 9e18
        fn=H+'/../out/ev5_%s.txt'%N;done=set()
        for f in os.listdir(H+'/../out'):
            if f.startswith('ev5_'):done|={tuple(l.split()[:2]) for l in open(H+'/../out/'+f)}
        L=[x for n,x in enumerate(segs()) if n%b==a and ('%x'%x[2],str(x[3])) not in done];log=open(fn,'a');k=0;fresh=0;EL=H+'/../emu%s/logs/emulog.txt'%('' if N=='0' else int(N)+1);pos=os.path.getsize(EL)
        os.makedirs(H+'/../shots/ev',exist_ok=True);print('남은 구간',len(L))
        for n,i,key,j in L:
            if time.time()>end:break
            if not fresh:load(st);duel(int(os.environ.get('DUEL','1')));fresh=12
            sh=H+'/../shots/ev/%x_%d_%%d.png'%(key,j) if n>=12 and not os.environ.get('NOSHOT') else None
            r,t=play(key,j,min(200,15+n*.7),sh,9)
            z=os.path.getsize(EL);e=0
            if z>pos:
                with open(EL,'rb') as fh:fh.seek(pos);e=len(re.findall(rb'TLB Miss|Address Error|Unhandled',fh.read(),re.I))
                pos=z
            if e:r=9;print('오류!','%x'%key,j,flush=True)
            if r==1 or r==9:
                try:emu.pshot(H+'/../shots/ev/STOP_%x_%d.png'%(key,j))
                except Exception:pass
            log.write('%x %d %d %d %.1f\n'%(key,j,n,r,t));log.flush();k+=1;fresh=0 if r else fresh-1
        print('재생',k)
