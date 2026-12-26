"""TK5P 그림: 풀기/묶기. 머리 16B: 'TK5P', u16 종류(0x10=압축, 0x02=256색, 0=RGBA), u16, u16 폭, u16 높이, u32 크기"""
import struct,sys,os
import numpy as np,numba
sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
# 거리 코드: (접두 5비트 값 → (시작값, 소비 비트))
E_=open(os.path.dirname(os.path.abspath(__file__))+'/../iso/SLPM_662.67','rb').read()
JT=[{0x480048:0,0x4800b0:1,0x480118:2,0x480188:3,0x4801f0:4,0x480258:5,0x4802c0:6,0x480320:7,0x480388:8}[x] for x in struct.unpack_from('<32I',E_,0x5b2070-0xfff80)]
JT=np.array(JT,np.int64);del E_
@numba.njit(cache=True)
def _dec(w,n,JT):
    o=np.zeros(n+300,np.uint8);p=1;pos=0;t7=np.int64(w[0]);t6=16;t8=(t7>>16)&0xffff;t4=0;t5=0
    while 1:
        if p>=len(w):return o[:pos],p
        fl=np.int64(w[p]);p+=1
        for k in range(32):
            if fl>>(31-k)&1:
                if t4==0:t5=np.int64(w[p]);p+=1
                o[pos]=(t5>>(8*t4))&255;pos+=1;t4=(t4+1)&3
            else:
                if t8&0x8000:L=1;n1=0
                elif t8&0x4000:L=(t8&0x6000)>>13;n1=2
                elif t8&0x2000:L=(t8&0x3800)>>11;n1=4
                elif t8&0x1000:L=(t8&0x1e00)>>9;n1=6
                elif t8&0x800:L=(t8&0xf80)>>7;n1=8
                elif t8&0x400:L=(t8&0x7e0)>>5;n1=10
                elif t8&0x200:L=(t8&0x3f8)>>3;n1=12
                else:
                    L=((t8&0x1fc)>>2)+128;n1=13
                    if L==255:return o[:pos],p
                for r in range(2):
                    if r==1:
                        s=t8&0x7fff;c=JT[s>>10]
                        if c==0:v=(s&0x600)>>9
                        elif c==1:v=((s&0x300)>>8)+4
                        elif c==2:v=(((s-0xc00)&0xf80)>>7)+8
                        elif c==3:v=(((s-0x1800)&0x1fc0)>>6)+32
                        elif c==4:v=(s&0x1fff)>>5
                        elif c==5:v=((s&0x1fff)|0x1000)>>4
                        elif c==6:v=(s&0x1fff)>>3
                        elif c==7:v=((s&0x1fff)|0x1000)>>2
                        else:v=(s&0x1fff)>>1
                        n1=7+c
                    if n1:
                        if t6>=n1:t6-=n1;t8=((t8<<n1)|((t7>>t6)&((1<<n1)-1)))&0xffff
                        else:
                            q=n1-t6;x=(t7&((1<<t6)-1))<<q;t7=np.int64(w[p]);p+=1;t6=32-q;t8=((t8<<n1)|x|(t7>>t6))&0xffff
                for j in range(L+1):o[pos]=o[pos-1-v];pos+=1
def dec(b):
    n=struct.unpack_from('<I',b)[0];w=np.frombuffer(b[4:4+(len(b)-4)//4*4]+b'\0'*64,'<u4').astype(np.int64)
    o,p=_dec(w,n,JT);return o.tobytes(),4+4*p
def info(d,p=0):
    t,_,w,h,s=struct.unpack_from('<4HI',d,p+4);return t,w,h,s
def load(d,p=0):
    """-> (종류,폭,높이,풀린 자료, 차지한 길이)"""
    t,w,h,s=info(d,p)
    if t&0x10:o,l=dec(d[p+16:]);return t,w,h,o,16+l
    return t,w,h,d[p+16:p+16+s],16+s
SW=np.array([(i&0xe7)|((i&8)<<1)|((i&16)>>1) for i in range(256)])
def rgba(t,w,h,o,sw=False):
    a=np.frombuffer(o,np.uint8)
    if not t&2:c=a[:w*h*4].reshape(h,w,4).copy()
    else:
        P=a[PO(w,h,o):PO(w,h,o)+1024].reshape(256,4);c=(P[SW] if sw else P)[a[XO:XO+w*h]].reshape(h,w,4).copy()
    c[...,3]=np.minimum(c[...,3].astype(int)*255//128,255);return c
XO=0
def PO(w,h,o):return w*h
def scan(f):
    """파일 안의 그림들 -> [(위치, 종류, 폭, 높이, 자료, 차지한 길이)]"""
    import fs
    d=fs.get(f);p=0;L=[]
    while 1:
        p=d.find(b'TK5P',p)
        if p<0:return L
        t,w,h,s=info(d,p)
        if t in(0,2,0x10,0x12) and 0<w<=2048 and 0<h<=2048 and (s==w*h*4 if not t&2 else (s-w*h)%1024==0 and w*h<s<=w*h+1024*16):
            t,w,h,o,l=load(d,p);L.append((p,t,w,h,o,l));p+=max(16,l//4*4-4)
        else:p+=4
# ---------- 묶기: 최적 구문 분석
@numba.njit(cache=True)
def _lb(n):                      # 복사 길이 n(2..255) 비트
    L=n-1
    return 1 if L<2 else 3 if L<4 else 5 if L<8 else 7 if L<16 else 9 if L<32 else 11 if L<64 else 13 if L<128 else 14
@numba.njit(cache=True)
def _db(v):
    return 6 if v<4 else 7 if v<8 else 8 if v<32 else 9 if v<128 else 10 if v<256 else 11 if v<512 else 12 if v<1024 else 13 if v<2048 else 14
@numba.njit(cache=True)
def _parse(b):
    n=len(b);last=np.full(65536,-1,np.int64);prev=np.full(n,-1,np.int64)
    for i in range(n-1):
        k=int(b[i])<<8|int(b[i+1]);prev[i]=last[k];last[k]=i
    C=np.full(n+1,1<<60,np.int64);FL=np.zeros(n+1,np.int64);FD=np.zeros(n+1,np.int64);C[0]=0
    for i in range(n):
        c=C[i]
        if c+9<C[i+1]:C[i+1]=c+9;FL[i+1]=1
        j=prev[i];m=1;mx=min(255,n-i)
        while j>=0 and i-j<=4096 and m<mx:
            if b[j+m]==b[i+m]:
                l=2
                while l<mx and b[j+l]==b[i+l]:l+=1
                if l>m:
                    d=c+1+_db(i-j-1)
                    for q in range(m+1,l+1):
                        e=d+_lb(q)
                        if e<C[i+q]:C[i+q]=e;FL[i+q]=q;FD[i+q]=i-j-1
                    m=l
            j=prev[j]
    o=[(np.int64(0),np.int64(0))];i=n
    while i>0:o.append((FL[i],FD[i]));i-=FL[i]
    return o[:0:-1]
@numba.njit(cache=True)
def _pack(b,T):
    N=len(T)+1;W=np.zeros(len(b)//2+N//2+64,np.uint32);nw=0
    bits=np.zeros(N*32+64,np.uint8);nb=0
    # 1) 비트열
    for k in range(N):
        if k<N-1 and T[k][0]==1:continue
        if k==N-1:x=0b00000001111111<<2;w=16
        else:
            L=T[k][0]-1;v=T[k][1]
            if L<128:
                z=0
                while (2<<z)<=L:z+=1
                x=L;w=2*z+1                          # z개의 0 + L
            else:x=(L-128);w=14
            for q in range(w-1,-1,-1):bits[nb]=(x>>q)&1;nb+=1
            if v<4:x=v;w=6
            elif v<8:x=(2<<2)|(v-4);w=7
            elif v<32:x=(0xc00>>7)+(v-8);w=8
            elif v<128:x=(0x1800>>6)+(v-32);w=9
            elif v<256:x=(0x2000>>5)+v;w=10
            elif v<512:x=(0x3000>>4)+v;w=11
            elif v<1024:x=(0x4000>>3)+v;w=12
            elif v<2048:x=(0x5000>>2)+v;w=13
            else:x=(0x6000>>1)+v;w=14
        for q in range(w-1,-1,-1):bits[nb]=(x>>q)&1;nb+=1
    # 2) 읽는 차례대로 낱말 배치
    bw=0;c=0
    def_=0
    for q in range(32):W[0]|=np.uint32(int(bits[q])<<(31-q))
    nw=1;bw=1;i=0;lw=0;lc=0;fw=0
    for k in range(N):
        if k%32==0:fw=nw;nw+=1
        if k<N-1 and T[k][0]==1:
            W[fw]|=np.uint32(1<<(31-k%32))
            if lc==0:lw=nw;nw+=1
            W[lw]|=np.uint32(int(b[i])<<(8*lc));lc=(lc+1)&3;i+=1
        else:
            if k==N-1:break
            c+=_lb(T[k][0])+_db(T[k][1]);i+=T[k][0]
            while c+16>32*bw:
                for q in range(32):
                    if 32*bw+q<nb:W[nw]|=np.uint32(int(bits[32*bw+q])<<(31-q))
                nw+=1;bw+=1
    return W[:nw]
def enc(raw):
    b=np.frombuffer(raw,np.uint8);T=_parse(b);return struct.pack('<I',len(raw))+_pack(b,T).astype('<u4').tobytes()
