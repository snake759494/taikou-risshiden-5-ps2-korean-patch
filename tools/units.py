"""번역 단위 추출: trans/units.json (대사 m, 이벤트 e, 시나리오 s). 폭 단위 = 반각 칸(전각·한글 2, 띄어쓰기 1)"""
import json,re,struct,os,sys,pickle
from collections import OrderedDict,Counter
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];W=H+'/..'
import mes
from msg import tokens,kana
from mes import num
R=mes.load()
import names as NM
SPN={0x7fe:'주인공'}
def pname(v):
    i=v&0x7ff;k=v>>11&3
    if i in SPN:n=SPN[i];return n+('' if k==0 else '의 이름' if k==1 else '의 성')
    if i not in NM.REC:return '변수 인물%X'%(i&15)+('' if k==0 else ' 이름' if k==1 else ' 성')
    a,b=NM.REC[i][2:4]
    return (a+' '+b).strip() if k==0 else b if k==1 else a
def leaf(n,d=0):
    """말투 조각의 두 꼴: 존대/평대"""
    o=[]
    for x in re.sub(r'\{IF [^}]*\}','',mes.disp(R[n])).split('|'):
        x=x.strip('$')
        m=re.fullmatch(r'<[JC](\d+)>',x)
        if m and d<3:o+=leaf(int(m[1]),d+1)
        elif x and x not in o:o.append(x)
    return o
SH={}
HUB=[71,80,89,98,107,116,123,130,137,144,151,158,165,172,179,186,193,200,207,214,221,228,235,242,249,256,263,270,277,284,291,298,305,312,319,326,333,340,347,354,355,356,363,370,371,372,379,386,393,400]
G10=set()
CALL=set()
for _i,_b in R.items():
    for _k,_x in tokens(_b):
        if _k in'CJ':CALL.add(num(_x))
for _n in range(1000,1090):
    if _n in R and _n in CALL:
        _d=re.sub(r'\{IF [^}]*\}','',mes.disp(R[_n])).split('|')
        if max(len(x) for x in _d)<=8 and not re.search('[<！？…]',''.join(_d)):G10.add(_n)
ST=(set(range(63,401))|G10|{11235,12005,12748})&set(R)
NEG=re.compile('〈원문〉|〈원문〉|〈원문〉$|〈원문〉')
for n in ST:
    d=re.sub(r'\{IF [^}]*\}','',mes.disp(R[n]));L=[x for x in d.split('|') if x and not x.startswith('<') and '$' not in x]
    if not L:L=[x for x in leaf(n) if x]
    if n in G10:z=list(dict.fromkeys(L));z=[z[0]]+z[2:3]+z[-1:] if len(z)>2 else z;SH[n]='‹'+'/'.join(dict.fromkeys(z))+'›'
    else:
        q=[L[0]] if L else ['']
        if d.split('|')[1:2] and d.split('|')[1]!=q[0]:q.append(d.split('|')[1] if not d.split('|')[1].startswith('<') else '')
        SH[n]='‹'+'/'.join(q)+'›'
PRO={14:'나',10:'나',11:'나',25:'너',26:'저자',27:'저자',32:'저자',33:'이자',34:'이자',39:'이자',49:'상대',56:'셋째',62:'셋째님',40:'님',42:'님2',43:'원숭이',44:'부인이름',24200:'손님',430:'셋째이름',3244:'상대성',4312:'상대성2',429:'직함'}
def esc(s):return s.replace('<','＜').replace('>','＞').replace('[','［').replace(']','］').replace('|','｜')
def segs(b):
    out=[];ctl=[];body=[]
    for k,x in tokens(b):
        if k in'BISJ?X':
            if body:out.append((ctl,body));ctl=[];body=[]
            ctl.append((k,x))
        else:body.append((k,x))
    out.append((ctl,body));return out
GV={'형1':'세력','형2':'거점','형3':'국','형4':'지방','보물':'보물','형6':'교역품','형7':'군단','형8':'시설','형9':'무엇','형A':'유파','수':'수','형C':'낱말'}
AT={'64':'','65':'','66':'짧게','67':'','6e':'종류','c8':'돈','cb':'정','cc':'척','69':'직함','ec':'가문','6f':'종류2'}
def VN(v):
    m=re.fullmatch(r'(인물|형\w|보물|수)(\d)\.(\w*)',v)
    if not m:return v
    return GV.get(m[1],m[1])+m[2]+AT.get(m[3],'.'+m[3])
FLD={'65':'성','66':'이름','67':''}
def show(body,tg):
    out='';kat=raw=False
    for k,x in body:
        if k=='T':out+=esc(kana(x,kat,raw))
        elif k=='N':out+='\\n'
        elif k=='K':
            c=chr(x[1])
            if c=='K':kat=True;raw=False
            elif c=='H':kat=raw=False
            elif c=='k':kat=raw=True
        elif k=='C':
            n=num(x)
            if n in ST:out+=SH[n];continue
            t='<%s>'%PRO[n] if n in PRO else '<C%d:%s>'%(n,'/'.join(leaf(n))[:40].replace('<','').replace('>',''))
            tg[re.sub(':.*>','>',t)]=x.hex();out+=t
        elif k=='V':
            v=mes.vname(x);m=re.fullmatch(r'인물(\d)\.(6[567])',v)
            t='<인물%s%s>'%(m[1],FLD[m[2]]) if m else '<%s>'%VN(v)
            tg[t]=x.hex();out+=t
    return out
EV={'0':'인물V','1':'수','4':'거점','5':'지명5','6':'지명6',';':'지명;','<':'지명<','=':'지방','>':'보물','?':'물건','@':'군단','A':'가문','B':'상가','C':'세력C','D':'세력D','E':'세력E','F':'유파','G':'국','H':'특산','M':'날짜','N':'문구N','Q':'문구Q','S':'문구S','Z':'낱말Z','e':'거점e','&':'문구&','3':'인물W'}
MC=[14,25,32,49,56,71,80,89,98,116,123,137,144,130,158,151,165,172,179,186,200,207,214,221,228,235,242,249,256,270,277,284,62,347,354,326,312,107,355,363,379,291,393,371,370,193,263,356,372,386,400,305]
def evdisp(b,tg):
    """이벤트 문자열 -> 표시. b=널 제외"""
    out='';i=0;run=b''
    def fl():
        nonlocal out,run
        if run:out+=esc(kana(run,0,0));run=b''
    while i<len(b):
        c=b[i]
        if 0x81<=c<=0x9f or 0xe0<=c<=0xfc:run+=b[i:i+2];i+=2;continue
        if c==10:fl();out+='\\n';i+=1;continue
        if c==0x5c:
            fl();d=chr(b[i+1])
            if d=='#':
                h=b[i:i+6];v=int(h[2:],16);t='<P%04X:%s>'%(v,pname(v));tg['<P%04X>'%v]=h.hex();out+=t;i+=6;continue
            if d=='%':
                n=int(b[i+2:i+4],16);a=n in(2,4,0x20);h=b[i:i+(7 if a else 4)];i+=len(h);q=MC[n]
                if q in ST:tg['~%02X'%n]=h.hex();out+=SH[q];continue
                t='<%s'%PRO[q]
                if a:v=int(h[4:],16);t+=h[4:].decode();tg[t+'>']=h.hex();t+=':'+pname(v)
                else:tg[t+'>']=h.hex()
                out+=t+'>';continue
            if d in'&M' or d=='<' and 0:h=b[i:i+(4 if d=='&' else 5)]
            else:h=b[i:i+5]
            t='<%s%s>'%(EV.get(d,'?'+d),h[2:].decode('cp932','replace'));tg[t]=h.hex();out+=t;i+=len(h);continue
        run+=b[i:i+1];i+=1
    fl();return out
TK=re.compile(r'<[^<>]*>|%[-+ 0-9.]*(?:l?[dsuxmwy]|％)|.')
FULLN=15      # 주인공 등 변하는 성명의 폭(긴 이름은 17)
FAC=8;PLACE=8;PX=0   # 거점 이름 폭("이시야마 마을"=13), 바뀔 수 있는 인명의 여유
def tagw(g):
    if g[0]=='%':return 8 if g[-1]=='s' else 5
    f=g[1:-1]
    if f[0]=='P' and re.match('P[0-9A-F]{4}',f):
        n=int(f[1:5],16)
        if ':' in f and '변수' not in f and '주인공' not in f:return wid(f.split(':',1)[1])+PX
        return FULLN if not n&0x1800 else 8
    if re.match(r'(수\d돈)',f):return 8
    if re.match(r'(수|날짜)',f):return 4
    if re.match(r'(님|님2)$',f):return 3
    if re.match(r'(나|너|원숭이|저자|이자)$',f):return 4
    if re.match(r'인물\d(성|이름)',f):return 8
    if re.match(r'인물\d(가문|직함)',f):return 12
    if re.match(r'인물|셋째이름',f):return FULLN
    if f[:3]=='셋째님':
        q=f.split(':',1)[1] if ':' in f else ''
        return (wid(q)+PX if q and '변수' not in q and '주인공' not in q else FULLN)+3
    if re.match(r'(상대|셋째|손님)',f):return 11
    if re.match(r'(보물|교역품|물건)',f):return 14
    if re.match(r'(세력|가문|상가)',f):return FAC
    if re.match(r'(거점|지명|낱말|유파)',f):return PLACE
    return 8
def wid(s,jp=False):
    n=0
    for m in TK.finditer(s):
        g=m[0]
        if g in'‹›/' and jp:continue
        if len(g)>1:n+=tagw(g)
        elif jp and g!='　' and ord(g)<0x80:n+=1
        elif jp:n+=2
        else:n+=1 if ord(g)<0x80 else 2
    return n
JP=re.compile(r'[぀-ヿ㐀-鿿〈원문〉Ａ-Ｚａ-ｚ]')
def walk(t):
    for i,(o,h,c,tl) in enumerate(t):
        yield o,h,(i,)
        if c is not None:
            for a,b,p in walk(c):yield a,b,(i,)+p
def load_ev():return pickle.load(open(W+'/trans/ev.pkl','rb'))
def cut(b):
    """4바이트 정렬된 널끝 문자열들"""
    o=[];p=0
    while p<len(b):
        e=b.index(0,p);o.append(b[p:e]);p=(e+4)&~3
    return o
TXT={0x11:'eA',0x12:'eB',0x13:'eC',0x15:'eM',0x1e:'eV',0x4a:'eS',0x5a:'eZ'}
def evstr(o,h):
    if o==0x5a:return cut(h[4:])[2:3]
    if o==0x15:return cut(h[4:])[:h[1]]
    return [h[4:].split(b'\0')[0]]
SKIPB=()
def dim(i,w,L):
    b,k=divmod(i,1000)
    if b==0:return max(w+4,20),L
    if 28<=b<=32 or 17<=b<=20 and k<200:return 44,7
    if b==22 and k<400:return 32,5
    if b==23:return max(w,32),L
    if w<=40 or L==1:return 40,(L+2)//3*3
    if L<=3:return (w,L) if w<=52 else (40,3)
    return min(w,52),L
def build():
    U=[];seen={}
    def add(kind,jp,at,w,n,tg,sp=''):
        k=(kind[0],jp,w,n)
        if k in seen:U[seen[k]]['at'].append(at);return
        seen[k]=len(U);u=dict(id=len(U),k=kind,jp=jp,w=w,n=n,at=[at],tag=tg)
        if sp:u['sp']=sp
        U.append(u)
    for i,b in R.items():
        if i<400 or i in ST or i==400:continue
        for j,(ctl,body) in enumerate(segs(b)):
            tg={};t=show(body,tg);q=re.sub(r'<[^>]*>|‹[^›]*›','',t)
            if not JP.search(q):continue
            L=t.split('\\n');w=max(wid(l,1) for l in L)
            add('m',t,[i,j],*dim(i,w,len(L)),tg)
    T=load_ev()
    who=lambda v:'주인공' if v==0x7fe else '' if v==0x7ff else pname(v)
    for (a,b),(t,_) in sorted(T.items()):
        for o,h,p in walk(t):
            if o not in TXT:continue
            at=[a,b,list(p)]
            for q,s in enumerate(evstr(o,h)):
                tg={};d=evdisp(s,tg)
                if not JP.search(re.sub(r'<[^>]*>|‹[^›]*›','',d)):continue
                sp='';v,=struct.unpack('<I',h[:4])
                if o in(0x11,0x5a):sp=who(v>>10&0x7ff)+'→'+who(v>>21&0x7ff)
                w=max(wid(l,1) for l in d.split('\\n'));n=d.count('\\n')+1
                if o==0x15:w,n=max(w,24),1
                elif o in(0x1e,0x4a):w,n=max(w,16),1
                else:w,n=40,(n+2)//3*3
                add(TXT[o],d,at+([q] if o==0x15 else []),w,n,tg,sp)
    return U
if __name__=='__main__':
    U=build();json.dump(U,open(W+'/trans/units.json','w',encoding='utf8'),ensure_ascii=False,indent=0)
    print(len(U),Counter(u['k'] for u in U));C=Counter()
    for u in U:C[u['k']]+=len(re.sub('<[^>]*>','',u['jp']))
    print(C)
    import random;random.seed(5)
    for u in random.sample(U,30):print(u['id'],u['k'],u['at'][0],u.get('sp',''),u['jp'][:150])
    M={}
    for u in U:
        m=max(wid(l,1) for l in u['jp'].split('\\n'));M.setdefault(u['k'],Counter())[m]+=1
    for k in M:print(k,sorted(M[k].items())[-6:])
