"""대사(TAI5MSG.DAT) 다시 묶기 -> out/TAI5MSG.DAT"""
import struct,sys,os,re
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];W=H+'/..'
import mes,units,ktext,ko
from post import post
from units import ST,segs
from mes import num
enc=ktext.enc
C=lambda n:b'\x01C'+struct.pack('<H',n)
EXTRA={'<%s>'%v:C(k) for k,v in units.PRO.items()}
# 화자 자신을 가리키는 말은 저/나로
SELF=set('〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉'.split())
MAC=dict(x.split('=') for x in '''〈원문〉=나리 〈원문〉=그대 〈원문〉=귀공 〈원문〉=그대 〈원문〉=자네 〈원문〉=그대 〈원문〉=자네 〈원문〉=너 〈원문〉=여보
〈원문〉=주군 〈원문〉=주군 〈원문〉=법주님 〈원문〉=주군 〈원문〉=큰주군 〈원문〉=아가씨 〈원문〉=작은_주군 〈원문〉=도련님 〈원문〉=스승님 〈원문〉=스승님
〈원문〉=두목님 〈원문〉=두령 〈원문〉=총지배인 〈원문〉=큰주인님 〈원문〉=큰주인님 〈원문〉=작은_주인님 〈원문〉=지배인
〈원문〉=아버님 〈원문〉=어머님 〈원문〉=아버님 〈원문〉=어머님 〈원문〉=할머님 〈원문〉=할아버님 〈원문〉=숙모님 〈원문〉=숙부님 〈원문〉=숙모님 〈원문〉=숙부님
〈원문〉=누님 〈원문〉=누님 〈원문〉=형님 〈원문〉=형님 〈원문〉=형님 〈원문〉=남편 〈원문〉=마님 〈원문〉=여주인 〈원문〉=여주인 〈원문〉=주인장
〈원문〉=그분 〈원문〉=이분 〈원문〉=이분 〈원문〉=그자 〈원문〉=이자 〈원문〉=그이 〈원문〉=이이 〈원문〉=그놈 〈원문〉=이놈
〈원문〉=구보님 〈원문〉=전하 〈원문〉=상국 〈원문〉=좌부 〈원문〉=우부 〈원문〉=내부 〈원문〉=원숭이
〈원문〉=구니 〈원문〉=세나 〈원문〉=도쿠 〈원문〉=오키쿠 〈원문〉=하야카와 〈원문〉=오후유 〈원문〉=메고 〈원문〉=오요시 〈원문〉=오고 〈원문〉=오에이 〈원문〉=오타마 〈원문〉=오후쿠 〈원문〉=오우메 〈원문〉=하쓰 〈원문〉=데루 〈원문〉=미나미'''.split())
MAC={k:v.replace('_',' ') for k,v in MAC.items()}
def mac(i,q,var):
    if q in SELF:return ktext.pcode('저','나')
    if q in('〈원문〉','〈원문〉') or q=='〈원문〉' and (var or i in(40,42)):return b'\xf2\x5b'
    if q=='〈원문〉':return enc('주인장' if i==49 else '부군')
    return enc(MAC[q])
TITLE='다이묘 국주 성주 가로 부장 사무라이_대장 아시가루_대장 아시가루_조장 낭인'.split()
ROOT={1:'<형60.65>(을) 손에 넣었습니다!',2:'<형60.65>(을) 사용합니다',3:'<인물2.67>의\\n<형C0.64>(이) <수0.64> 올랐습니다',4:'<인물2.67>의\\n<형C0.64>(이) <수0.64> 내려갔습니다',
5:'돈 <수0.c8>(을) 손에 넣었습니다',6:'<보물0.67>(을) 손에 넣었습니다',7:'<형C0.64>의 기능이 <수0.64>(으로) 올랐습니다'.replace('(으로)','(로)'),8:'<인물2.67>(은) 힘이 다했다…'}
SOLO={(1136,0):'9[입니다|다]'}
POL=re.compile('〈원문〉|〈원문〉|〈원문〉|〈원문〉')
KEEP={71,1018,11235,12005,12748}|set(range(63,71))      # 이 구간만 존대/평대 표식으로 바꿔 쓴다
def rep(n):return 71 if n<=400 else 1018 if n in units.G10 else n
def load():
    U=ko.load_units();K=ko.load_ko();M={}
    for u in U:
        if u['k']!='m':continue
        for a in u['at']:M[tuple(a)]=(u,post(u,K.get(u['id'])))
    for a,t in SOLO.items():M[a]=(dict(id='S%d'%a[0],k='m',jp='',w=48,n=3,at=[list(a)],tag={}),t)
    return M
def build(log=print):
    R=mes.load();M=load();out={};miss=0;st=[];odd=[]
    for i,b in R.items():
        o=b''
        for j,(ctl,bd) in enumerate(segs(b)):
            for k,x in ctl:o+=x if k!='J' or num(x) not in ST or i in ST else b''
            if not bd:continue
            if (i,j) in M:
                u,s=M[i,j]
                if s is None:miss+=1;o+=enc('(%d)'%u['id']);continue
                g=[rep(num(x)) for k,x in bd if k=='C' and num(x) in ST];sty=g[0] if g else None
                t=ktext.text(u,s,EXTRA)
                if sty is None and any(k=='C' and num(x) in units.PRO for k,x in bd):sty=71
                if '[' in s or '<나' in s:
                    if sty is None:odd.append((i,j,s[:60]))
                    else:o+=C(sty)
                o+=t;continue
            txt=mes.disp(b''.join(x for k,x in bd))
            if i in ST:
                if i in KEEP:o+=b'\xf2'+(b'\x40' if POL.search(txt) else b'\x41')
                continue
            if i<10:
                if i==0:o+=enc(TITLE[j].replace('_',' '))
                elif i in ROOT:o+=ktext.body(dict(tag={'<%s>'%mes.vname(x):x.hex() for k,x in bd if k=='V'},jp='',id=i),ROOT[i],{})
                continue
            if i<400:
                q=re.sub(r'<[^>]*>','',txt).replace('$','')
                if q:
                    v=mac(i,q,any(k=='V' for k,x in bd));did=False
                    for k,x in bd:
                        if k=='T':
                            if not did:o+=v;did=True
                        elif k!='K':o+=x
                else:o+=b''.join(x for k,x in bd if k!='K' and not(k=='?' and x==b'\0'))
                continue
            for k,x in bd:
                if k=='K' or k=='C' and num(x) in ST:continue
                o+=x
            if any(k=='C' and num(x) in ST for k,x in bd):st.append((i,j,txt))
        out[i]=o if o.endswith(b'\5\5\5') else o+b'\5\5\5' if b.rstrip(b'\0').endswith(b'\5\5\5') else o
    B=[]
    for b in range(33):
        n=sum(1 for i in R if i//1000==b);p=2+4*n;D=b'';seen={};O=[]
        for k in range(n):
            t=out[b*1000+k]
            if t not in seen:seen[t]=p+len(D);D+=t
            O.append(seen[t])
        q=struct.pack('<H',n)+struct.pack('<%dI'%n,*O)+D;B.append(q.ljust((len(q)+63)&~63,b'\0'))
    log('대사 묶음 최대 %d, 뿌리 %d, 미번역 %d, 합 %d'%(max(map(len,B[1:])),len(B[0]),miss,sum(map(len,B))))
    p=0x140;hd=b'';F=b''
    for q in B:hd+=struct.pack('<II',p,len(q));F+=q;p+=len(q)
    d=open(W+'/iso/TAI5MSG.DAT','rb').read();res=hd+d[len(hd):0x140]+F.translate(mes.ENC)
    if st:log('말투 조각만 있던 구간',len(st),st[:60])
    if odd:log('근거 없는 쌍',len(odd),odd[:20])
    os.makedirs(W+'/out',exist_ok=True);open(W+'/out/TAI5MSG.DAT','wb').write(res);return B
if __name__=='__main__':
    build();print('쌍',len(ktext.PAIRS),'이름',ktext.NNAME,'태그 오류',len(ktext.ERR),ktext.ERR[:10])
