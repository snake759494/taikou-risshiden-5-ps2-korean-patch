"""역어셈블/교차참조: python tools/da.py f 주소…(함수) | r 주소…(참조) | c 주소…(호출처)"""
import sys,struct,os,pickle,capstone as C
H=os.path.dirname(os.path.abspath(__file__));W=H+'/..'
E=open(W+'/iso/SLPM_662.67','rb').read();D=E[0x80:0x80+0x552280];B=0x100000;CE=0x537000
import numpy as np
WD=np.frombuffer(D[:len(D)&~3],'<u4')
md=C.Cs(C.CS_ARCH_MIPS,C.CS_MODE_MIPS64|C.CS_MODE_LITTLE_ENDIAN)
R='zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
GP=None
def cstr(a):
    if not B<=a<B+len(D):return ''
    e=D.find(b'\0',a-B,a-B+80)
    if e<=a-B+1:return ''
    try:s=D[a-B:e].decode('cp932')
    except:return ''
    return repr(s) if all(c>=' ' or c=='\n' for c in s) else ''
def refs():
    """(주소,값) 전부: lui 후 24명령 안의 addiu/적재/저장 + gp 상대"""
    p=W+'/ref/refs.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))
    O={};hi=[None]*32
    n=(CE-B)//4
    gp=gpval()
    for i in range(n):
        w=int(WD[i]);op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff;si=im-(im>>15<<16)
        if w==0x03e00008:hi=[None]*32;continue
        if op==15:hi[rt]=im<<16;continue
        if op in(9,24,25,0x1a,0x1b,0x1e,0x1f,0x20,0x21,0x22,0x23,0x24,0x25,0x26,0x27,0x28,0x29,0x2a,0x2b,0x2e,0x37,0x3f,0x31,0x39):
            b=gp if rs==28 else hi[rs]
            if b is not None:
                v=(b+si)&0xffffffff;O.setdefault(v,[]).append(B+4*i)
            if op==9 or op in(24,25):hi[rt]=v if (b is not None) else None
            elif op<0x28 or op in(0x37,0x1a,0x1b,0x1e):hi[rt]=None
        elif op==0:
            rd=w>>11&31;f=w&63
            if f in(0x21,0x2d) and rd:
                hi[rd]=None if rt else hi[rs]
            elif f not in(8,9,0x18,0x19,0x1a,0x1b):hi[rd]=None
        elif op in(8,10,11,12,13,14):
            if op==13 and hi[rs] is not None:hi[rt]=hi[rs]|im;O.setdefault(hi[rt],[]).append(B+4*i)
            else:hi[rt]=None
    pickle.dump(O,open(p,'wb'));return O
def gpval():
    global GP
    if GP is None:
        for i in range(0,400):          # lui gp / addiu gp
            w=int(WD[i])
            if w>>16==0x3c1c:h=(w&0xffff)<<16
            if w>>16==0x279c:GP=(h+((w&0xffff)^0x8000)-0x8000);break
    return GP or 0
def bounds(a):
    i=(a-B)//4;s=i
    while s>0 and WD[s-1]!=0x03e00008 and not (WD[s-2]==0x03e00008):s-=1
    while WD[s]==0:s+=1
    e=i
    while True:
        if WD[e]==0x03e00008:break
        e+=1
    # 앞쪽 분기가 jr ra 뒤로 가면 이어짐
    while True:
        m=max([k+1+(((int(WD[k])&0xffff)^0x8000)-0x8000) for k in range(s,e+1) if int(WD[k])>>26 in(1,4,5,6,7,20,21,22,23,17) and (int(WD[k])>>26!=17 or (int(WD[k])>>21&31)==8)],default=0)
        if m<=e+1:break
        e=m
        while WD[e]!=0x03e00008:e+=1
    return B+4*s,B+4*(e+2)
def dis(a,e):
    hi={};gp=gpval()
    for p in range(a,e,4):
        w=int(WD[(p-B)//4]);op=w>>26;rs,rt,im=w>>21&31,w>>16&31,w&0xffff;si=im-(im>>15<<16)
        x=next(md.disasm(D[p-B:p-B+4],p),None);t=f'{x.mnemonic} {x.op_str}' if x else f'.word {w:08x}'
        if op==28:t=f'mmi {w:08x} {R[w>>11&31]},{R[rs]},{R[rt]}'
        if op==30:t=f'lq ${R[rt]},{si:#x}(${R[rs]})'
        if op==31:t=f'sq ${R[rt]},{si:#x}(${R[rs]})'
        if op==0 and w&63 in(0x18,0x19) and w>>11&31:t=f'mult ${R[w>>11&31]},${R[rs]},${R[rt]}'
        c=''
        if op==15:hi[rt]=im<<16
        elif op in(9,0x20,0x21,0x23,0x24,0x25,0x28,0x29,0x2b,0x37,0x3f,0x31,0x39) and (rs in hi or rs==28):
            v=((gp if rs==28 else hi[rs])+si)&0xffffffff;c=f'; {v:x} {cstr(v)}'
            if op==9:hi[rt]=v
        print(f'{p:x}: {t} {c}')
if __name__=='__main__':
    k=sys.argv[1];A=[int(x,16) for x in sys.argv[2:]]
    if k=='f':
        for a in A:s,e=bounds(a);print(f'### {s:x}-{e:x}');dis(s,e)
    elif k=='d':dis(A[0],A[1])
    elif k=='r':
        O=refs()
        for a in A:print(f'{a:x}:',' '.join('%x(f%x)'%(x,bounds(x)[0]) for x in O.get(a,[])))
    elif k=='c':
        for a in A:
            j=np.nonzero(WD[:(CE-B)//4]==(0x0c000000|a>>2))[0];print(f'{a:x}:',' '.join('%x(f%x)'%(B+4*i,bounds(B+4*i)[0]) for i in j))
