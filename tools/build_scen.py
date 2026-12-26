"""시나리오(파일 10~17): 제목·소개문·인물 이름 -> {파일: 내용}"""
import struct,sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];W=H+'/..'
import fs,ktext,font,names as NM
def table(p):
    r={}
    for l in open(W+'/trans/'+p,encoding='utf8'):
        if '=' in l:
            a,b=l.rstrip('\n').split('=',1);b=tuple(b.split('|'));r[tuple(a.split('|'))]=b if len(b)>1 else ('',)+b
    return r
SC=table('scen_names.txt')
def name(k,s,g):
    if (s,g) in SC:return SC[s,g]
    if k<860 and s+g==NM.REC[k][0]:return NM.REC[k][2],NM.REC[k][3].replace(' ','')
    if s=='〈원문〉':return '엑스트라',g[1:].translate({0xff10+i:0x30+i for i in range(10)})
    if g[:1]=='〈원문〉':return '','임시'+g[1:].translate({0xff10+i:0x30+i for i in range(10)})
    a,b=NM.SUR.get(s,'') if s else '',NM.GIV.get(g,'') if g else ''
    if s and not a or g and not b:raise SystemExit('이름 없음 %d %s|%s'%(k,s,g))
    return a,b
def wrap(t,n=20):
    """소개문은 한 줄 전각 10자에서 무조건 꺾이므로 낱말 단위로 빈칸을 채워 넘긴다"""
    w=lambda s:sum(2 if ord(c)>0x7f else 1 for c in s);L=[]
    for x in t.split():
        if L and w(L[-1])+1+w(x)<=n:L[-1]+=' '+x
        else:
            while w(x)>n:L.append(x[:n//2]);x=x[n//2:]
            L.append(x)
    return ''.join(l+'\n'*(w(l)<n) for l in L[:-1])+L[-1]
def people(x,p,r):
    for k in range(1200):
        q=p+24*k;s=x[q:q+9].split(b'\0')[0].decode('cp932');g=x[q+9:q+18].split(b'\0')[0].decode('cp932')
        if not s and not g:continue
        a,c=name(k,s,g);A=ktext.sur(a);C=ktext.giv(c);assert len(A)<9 and len(C)<9,(a,c)
        x[q:q+9]=A.ljust(9,b'\0');x[q+9:q+18]=C.ljust(9,b'\0')
        if k<1140:                           # 읽는 법(반각 가나 10+10) -> 한글 앞 네 자(정렬용)
            q=r+44*k;x[q:q+20]=ktext.enc(a.replace(' ','')[:4]).ljust(10,b'\0')+ktext.enc(c.replace(' ','')[:4]).ljust(10,b'\0')
def build(log=print):
    T=open(W+'/trans/scen_text.txt',encoding='utf8').read().rstrip('\n').split('\n');O={}
    for i,f in enumerate(range(10,18)):
        x=bytearray(fs.get(f));t=ktext.enc(T[2*i]);assert len(t)<17;x[113:130]=t.ljust(17,b'\0')
        b=ktext.enc(wrap(T[2*i+1].replace('…','… ')));assert len(b)<=400,(i,len(b));x[130:531]=b.ljust(401,b'\0')
        o=struct.unpack_from('<25I',x,4);p=[q for q in o if x[q:q+4]=='〈원문〉'.encode('cp932')][0]
        people(x,p,o[16])
        O[f]=bytes(x)
    x=bytearray(fs.get(86))                      # 공성전 지도(훈련)용 저장 자료
    P=lambda a,n,b:x.__setitem__(slice(a,a+n),b.ljust(n,b'\0'))
    people(x,0x2f1c8,0x1be84)
    P(0x1c,12,ktext.sur('기노시타'));P(0x28,12,ktext.giv('도키치로'));P(0x34,12,ktext.enc('오다가'));P(0x40,12,ktext.enc('하리마국'));P(0x50,12,ktext.enc('미키성'))
    P(0x5bc8,9,ktext.sur('하시바'));P(0x5bd1,9,ktext.giv('히데요시'));O[86]=bytes(x)
    log('시나리오',len(O));return O
if __name__=='__main__':build()
