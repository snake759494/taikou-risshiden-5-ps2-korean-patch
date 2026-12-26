# 삼국지7 M_MSG.S7 대사 문법 파서/빌더
import struct,sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
THR=0x20
# 0xd3~ 함수 인자: E=식, V=변수(2바이트)
FN={0x64:1,0x65:1,0x8b:1,0x96:1,**{i:2 for i in range(0x6e,0x92) if i!=0x8b}}
def typ(x):
    # 0 인 ... 18, 19 수, 20 문: 시작 1,11,21,...,91,101,111,121,131,141,151,161,171,181,191,201
    if x==0: return None
    q,r=divmod(x-1,10)
    return q if r<9 and q<21 else None
class P:
    def __init__(s,b): s.b=b; s.p=0
    def get(s):
        v=s.b[s.p] if s.p<len(s.b) else 0; s.p+=1; return v
    def digits(s):
        n=0
        while s.p<len(s.b) and 0x30<=s.b[s.p]<=0x39 and n<10: s.p+=1; n+=1
    def atom(s):          # vt+0x1c
        c=s.get()
        if c==2: s.var(s.get())
        elif c==0x25 or 0x30<=c<=0x39: s.digits()
    def var(s,x):         # TR5 2fbf10
        if x==0xc8:
            f=s.get()
            if f<0x20: s.p-=1; return
            for _ in range(FN.get(f,0)): s.atom2()
            return
        if 1<=x<=0x84:
            if s.p<len(s.b) and s.b[s.p]>=THR: s.p+=1
            return
        raise ValueError('var %02x'%x)
    def atom2(s): s.expr()
    def expr(s):
        s.atom()
        while s.p<len(s.b) and s.b[s.p]==3: s.p+=2; s.atom()
    def cmp(s):
        s.expr()
        while s.p<len(s.b) and s.b[s.p]==4: s.p+=2; s.expr()
    def cond(s):
        s.cmp()
        while s.p<len(s.b) and s.b[s.p]==6: s.p+=2; s.cmp()
def tokens(b):
    """[(종류,바이트)] 종류: T 글자, N 줄바꿈, V 변수식, C 호출, J 점프, S 선택, X 기타01, K 모드, B 블록표식, I 조건"""
    p=P(b); out=[]; n=len(b)
    def add(k,a):
        if k=='T' and out and out[-1][0]=='T': out[-1]=('T',out[-1][1]+b[a:p.p])
        else: out.append((k,b[a:p.p]))
    while p.p<n:
        a=p.p; c=p.get()
        if c==1:
            d=p.get()
            if d in b'CJ': p.p+=2; add(chr(d),a)
            elif d in b'S': p.expr(); add('S',a)
            elif d in b'R': p.expr(); add('X',a)
            else: add('X',a)
        elif c==2: p.p-=1; p.expr(); add('V',a)
        elif c in(0x1a,0x1b):
            if p.get() in b'CSBFP': p.get(); add('Q',a)
            else: add('K',a)
        elif c==10: add('N',a)
        elif c==5:
            if b[a:a+2]==b'\5\5':
                p.p=a+3; m=b[a+2]
                if m==4: p.cond(); add('I',a)
                else: add('B',a)
            else: add('?',a)
        elif 0x81<=c<=0x9f or 0xe0<=c<=0xfc: p.get(); add('T',a)
        elif c>=0x20: add('T',a)
        else: add('?',a)
    if b''.join(x[1] for x in out)!=b: raise ValueError('길이')
    return out
def load(path=None):
    d=open(path or os.path.join(ROOT,'fs/MEDIA/DATA/MESSAGE.NB9'),'rb').read()
    n=struct.unpack_from('<H',d)[0]; o=list(struct.unpack_from('<%dI'%n,d,2))
    return d,n,o
def items(path=None):
    d,n,o=load(path); u=sorted(set(o)); end=len(d.rstrip(b'\0')); nx=dict(zip(u,u[1:]+[end]))
    return [d[x:nx[x]] for x in o]
_H='〈원문〉'
def kana(bs,kat,raw):
    s='';i=0
    for ch in bs.decode('cp932','replace'):
        o=ord(ch)
        if raw or not(0xff61<=o<=0xff9f): s+=ch; continue
        c=o-0xff61+0xa1
        if c<0xa6: s+='。「」、・'[c-0xa1]; continue
        if c in(0xde,0xdf):
            if s:
                base=ord(s[-1]); k=base+(1 if c==0xde else 2)
                s=s[:-1]+('〈원문〉' if s[-1]=='〈원문〉' else '〈원문〉' if s[-1]=='〈원문〉' else chr(k))
            continue
        z=_H[c-0xa6]
        s+= z if kat or z=='ー' else chr(ord(z)-0x60)
    return s
if __name__=='__main__':
    from collections import Counter
    sys.stdout.reconfigure(encoding='utf-8'); its=items(sys.argv[1] if len(sys.argv)>1 else None); bad=0; K=Counter(); C=Counter()
    for i,b in enumerate(its):
        try:
            for k,x in tokens(b):
                K[k]+=1
                if k=='C': C[struct.unpack('<H',x[2:])[0]]+=1
                if k=='?' : K[x.hex()]+=1; 
                if k=='X': K[x[:2]]+=1
        except Exception as e: bad+=1; print(i,e,b[:60])
    print(len(its),'bad',bad,K); print(len(C),C.most_common(60))
