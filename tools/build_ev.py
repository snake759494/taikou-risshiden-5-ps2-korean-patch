"""이벤트(파일 244~574 짝수) 다시 묶기 -> {파일번호: 내용}"""
import struct,sys,os,re
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];W=H+'/..'
import evt,units,ktext,ko,fs
import names as NM
from post import post
from units import cut,TXT,MC,ST
EX={'<%s>'%units.PRO[q]:b'\\%%%02X'%i for i,q in enumerate(MC) if q in units.PRO and i not in(2,4,0x20)}
EX.update({'<나>':b'\\%00','<너>':b'\\%01'})
NO=set()
from build_scen import table
TMP=table('tmpnames.txt');REN=table('ren.txt')
MIS=dict(l.rstrip('\n').split('=') for l in open(W+'/trans/mis.txt',encoding='utf8') if '=' in l)
from msg import kana
def pack(L):return b''.join(s+b'\0'*(4-len(s)%4) for s in L)
def has_st(b):
    """원문에 말투 조각이나 나/너가 있는가"""
    i=0
    while i<len(b):
        c=b[i]
        if 0x81<=c<=0x9f or 0xe0<=c<=0xfc:i+=2;continue
        if b[i:i+2]==b'\\%':return True
        i+=1
    return False
def nm(s,T,enc):
    if not s:return s
    j=s.decode('cp932');k=T.get(j) or NM.UI.get(j) or NM.FULL.get(j) or NM.GIV.get(j) or NM.SUR.get(j)
    if not k:NO.add(j);return s
    return enc(k)
def build(log=print):
    U=ko.load_units();K=ko.load_ko();T=units.load_ev();L={};miss=set();odd=[];mx=0
    for u in U:
        if u['k'][0]=='e':
            t=post(u,K.get(u['id']))
            for a in u['at']:L[a[0],a[1],tuple(a[2]),a[3] if len(a)>3 else 0]=(u,t)
    def one(s,o,at,q):
        if (*at,q) not in L:return s
        u,k=L[(*at,q)]
        if k is None:miss.add(u['id']);return ktext.enc('(%d)'%u['id'])
        t=ktext.text(u,k,EX)
        if '[' in k or '<나' in k:
            if has_st(s):t=b'\\%05'+t
            else:odd.append(k[:40])
        return t
    def node(o,h,p,a,b):
        if o==0x3c:                              # 인물 이름 바꾸기: 성, 이름, 읽기(성, 이름)
            q=cut(h[4:]);z=(q[0].decode('cp932'),q[1].decode('cp932'));k=REN.get(z) or (NM.SUR.get(z[0]) if z[0] else '',NM.GIV.get(z[1]))
            if None in k:NO.add('|'.join(z));return h
            q[0]=ktext.sur(k[0]);q[1]=ktext.giv(k[1]);assert max(map(len,q[:2]))<9,k
            q[2],q[3]=(ktext.enc(x.replace(' ','')[:4]) for x in k);return h[:4]+pack(q)
        if o==0x42:                              # 주명 이름(12바이트까지)
            t=ktext.enc(MIS[h[12:].split(b'\0')[0].decode('cp932')]);assert len(t)<12;return h[:12]+pack([t])
        if o not in TXT:return h
        at=(a,b,p)
        if o==0x5a:
            q=cut(h[4:]);z=(kana(q[0],0,0),kana(q[1],0,0))
            if z in TMP:q[0]=ktext.sur(TMP[z][0]);q[1]=TMP[z][1].encode() if TMP[z][1][:1]=='\\' else ktext.giv(TMP[z][1])
            else:q[0]=nm(q[0],NM.SUR,ktext.sur);q[1]=nm(q[1],NM.GIV,ktext.giv)
            q[2]=one(q[2],o,at,0);return h[:4]+pack(q)
        if o==0x15:
            q=cut(h[4:]);return h[:4]+pack([one(s,o,at,i) if i<h[1] else s for i,s in enumerate(q)])
        return h[:4]+pack([one(h[4:].split(b'\0')[0],o,at,0)])
    def size(o,h,n):
        w=struct.unpack_from('<I',h)[0]
        if o in(0,1,2,0xe,0xf):w=w&0xff|n>>2<<8
        elif o in(6,7):w=w&0x1ff|n>>2<<9
        elif o in(4,5,9):assert n<0x8000,(o,n);w=w&0x7ffff|(n>>2)<<19
        elif o==8:assert n>>2<0x10000;w=w&0xffff|(n>>2)<<16
        elif o in(0xc,0xd):assert n>>2<0x200,(o,n);w=w&~(0x1ff<<16)|(n>>2)<<16
        else:raise SystemExit('모르는 블록 %x'%o)
        return struct.pack('<I',w)+h[4:]
    def flat(t,pre,a,b):
        out=b''
        for i,(o,h,c,tl) in enumerate(t):
            h2=node(o,h,pre+(i,),a,b)
            if c is not None:
                q=flat(c,pre+(i,),a,b);n=len(h2)+len(q)+len(tl);old=len(h)+len(evt.flat(c))+len(tl)
                assert size(o,h,old)==h,(hex(o),h.hex(),old)
                out+=size(o,h2,n)+q+tl
            else:out+=h2
        return out
    O={};tot=0
    for f in evt.FILES:
        b=fs.get(f);n,=struct.unpack_from('<I',b,4);o0=struct.unpack_from('<%dI'%(n+1),b,8);q=b'';off=[]
        for j in range(n):
            t,tl=T[f,j];off.append(o0[0]+len(q));r=flat(t,(),f,j)+tl;mx=max(mx,len(r));q+=r
        off.append(o0[0]+len(q));r=b[:8]+struct.pack('<%dI'%(n+1),*off)+b[12+4*n:o0[0]]+q+b[o0[-1]:]
        if r!=b:O[f]=r;tot+=len(r)
    log('이벤트 파일 %d개 %d B, 최대 구간 %d, 미번역 %d'%(len(O),tot,mx,len(miss)))
    if odd:log('근거 없는 쌍',len(odd),odd[:10])
    if NO:log('이름 없음',sorted(NO))
    return O
if __name__=='__main__':
    O=build();print('쌍',len(ktext.PAIRS),'오류',len(ktext.ERR),ktext.ERR[:10]);print(max((len(b),f,fs.T[f][1]) for f,b in O.items()))
