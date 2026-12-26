"""번역문 -> 게임 바이트. 존대 쌍·조사 표식 포함"""
import re,json,os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];W=H+'/..'
import font,ko,units
from hook import PKEY
ERR=[];PAIRS=[];PI={}
BAD=set()
def enc(s):
    if isinstance(s,tuple):return font.cond(s[1],s[2])
    o=b''
    for c in s:
        if ord("가")<=ord(c)<=ord("힣") and c not in font.HI:BAD.add(c);o+=font.cond(c,1);continue
        if c in font.HJ:o+=font.seq(font.HJ[c],1).to_bytes(2,'big');continue
        o+=font.code(c) if c in font.HI else c.encode("ascii") if ord(c)<0x80 else c.encode("cp932")
    return o
def pair(a,b):
    """공통 앞뒤를 덜어 내고 쌍 번호를 준다"""
    if (a,b)==('저','나'):pre=''
    else:
        i=0
        while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
        pre=a[:i];a,b=a[i:],b[i:]
        j=0
        while j<min(len(a),len(b))-0 and a[-1-j]==b[-1-j]:j+=1
        # 뒤쪽 공통부는 조사 판단에 영향이 없으므로 밖으로
        suf=a[len(a)-j:] if j else ''
        if j:a,b=a[:-j],b[:-j]
        if not a and not b:return enc(pre+suf)
        return enc(pre)+pcode(a,b)+enc(suf)
    return pcode(a,b)
def pcode(a,b):
    if (a,b) not in PI:PI[a,b]=len(PAIRS);PAIRS.append((a,b))
    n=PI[a,b];q,r=divmod(n,188);assert q<10,'쌍이 너무 많음';return bytes([0xf3+q,0x40+r+(r>=0x3f)])
# 긴 이름은 2바이트 표식으로 저장하고 화면에 낼 때 푼다. 저장 파일에 남으므로 순서를 바꾸지 말 것
def nametok():
    import names as NM
    S=set(NM.SUR.values());G=set(NM.GIV.values())
    for r in NM.REC.values():S.add(r[2]);G.add(r[3])
    for l in open(W+'/trans/ren.txt',encoding='utf8'):S|=set(l.strip().split('=')[1].split('|'))
    L=sorted(x for x in S|G if len(x)>4 and ' ' not in x);assert len(L)<=60,L
    # 짝수 자리=제 폭, 바로 다음=네 칸에 좁힌 꼴. 62·63번은 0x7f를 건너뛰는 자리라 비워 둔다
    for x in L:
        if len(PAIRS)==62:PAIRS.extend([('','')]*2)
        PI[x,x]=len(PAIRS);PAIRS.append((x,x));PAIRS.append((('C',x,4),)*2)
    assert len(PAIRS)<=126
    while len(PAIRS)<126:PAIRS.append(('',''))
    return len(L)
def sur(s):return enc(s) if len(s)<=4 else pcode(s,s)
giv=sur
def ruby(s):return enc(s[:4])
TK=re.compile(r'(?:\{(?P<cs>[^{}:]*):(?P<cn>\d)\})|(<지명<[^<>]*>|<[^<>]*>)|\[([^\[\]|]*)\|([^\[\]|]*)\]|(%[-+ 0-9.]*(?:l?[dsuxmwykMc]))|\\n|(?<=[>\]sdumwykM』」])\((은|이|을|와|로|이나|이라|이다|아|이여)\)|(.)',re.S)
def body(u,s,extra):
    """태그는 u['tag'](16진) 또는 extra"""
    tg=u['tag'];o=b'';fmt='%' in u['jp']
    if u.get('k','m')[0]=='e':s=re.sub(r'(^|\\n)((?:  )+)',lambda m:m[1]+'\u3000'*(len(m[2])//2),s)   # 줄 앞 빈칸은 전각으로
    if u.get('k','m')[0]=='e' or u.get('n',1)>1 and u['w']<=45 and not re.search('[。●◆※]',u['jp']):   # 대사창은 한 줄에 글자 30개까지(넘으면 글자가 사라지거나 멈춤)
        for l in s.split('\\n'):
            n=sum(1 if len(g[0])==1 else units.tagw(g[0])//2 for g in units.TK.finditer(re.sub(r'\((?:은|이|을|와|로|이나|이라|이다|아|이여)\)','가',ko.PAIR.sub(lambda m:max(m[1],m[2],key=len),l))))
            if n>30:ERR.append((u['id'],'한 줄 글자 %d'%n,l[:60]))
    for m in TK.finditer(s):
        if m['cs']:o+=font.cond(m['cs'],int(m['cn']));continue
        m=[m[0]]+list(m.groups()[2:])
        if m[1]:
            t=re.sub(r':[^<>]*>','>',m[1])
            h=tg.get(t) or tg.get(m[1]) or extra.get(t)
            if h is None and '%' in t:o+=enc(t);continue
            if h is None:ERR.append((u['id'],m[1],s[:80]));continue
            o+=bytes.fromhex(h) if isinstance(h,str) else h
        elif m[2] is not None:o+=pair(m[2],m[3])
        elif m[4]:o+=m[4].encode()
        elif m[0]=='\\n':o+=b'\n'
        elif m[5]:o+=bytes([0xf2,0x50+PKEY[m[5]]])
        else:o+='％'.encode('cp932') if m[6]=='%' else enc(m[6])
    return o
BIO=lambda u:u['w']==44 and re.match(r'[^\\（]{0,6}～[^\\]*\\n',u['jp'])
REFLOW=[];ORPH=[];WIDE=[]
def wide(u,s,L):
    """세력·거점 이름이 길 때(11칸) 넘치는 줄이 있으면 이어지는 문장의 줄바꿈을 풀어 넓은 폭으로 다시 나눔. 쪽 수가 늘지 않을 때만"""
    o=units.FULLN,units.PLACE,units.FAC;W=u['w'];best=L
    try:
        units.FULLN,units.PLACE,units.FAC=15,11,11
        if max(map(ko.vw,L))<=W:return L
        pg=lambda M:[(len(M)+2)//3]
        for t in(s,re.sub(r'(?<![.?!…,\])다오까요네군지라소게죠나])\\n *(?! )',' ',s),re.sub(r'(?<![.?!…다오까요네군지라소죠])\\n *(?! )',' ',s)):
            for f,p,a in((17,13,12),(17,11,11),(15,11,11)):
                units.FULLN,units.PLACE,units.FAC=f,p,a;M=ko.wrap(t,W)
                if pg(M)<=pg(L):WIDE.append(u['id']);return M
    finally:units.FULLN,units.PLACE,units.FAC=o
    return best
JOIN=lambda a,b:bool(re.search(r'([은는을를의에와과로며한할던된될려]|[가-힣]면|[가-힣]인|(?<!라)(?<!다)고|으니|[가-힣]들어|[에으]서|[^다라까해]도)\s*$',a) or re.search(r'해\s*$',a) and re.match(r'\s*(오[는던고]|온|주[는고]|버[리린]|나[가간])',b))
def text(u,s,extra):
    s=ko.norm(s)
    if s.strip()=='-':return b''
    if BIO(u):   # 인물 정보의 열전 칸: 가로 220픽셀(전각 18, 반각 8), 13줄까지
        v=ko.vw;ko.vw=lambda x:sum(18 if ord(c)>0x7f else 8 for c in x)
        try:L=ko.wrap(s,220)
        finally:ko.vw=v
        if len(L)>14:ERR.append((u['id'],'열전 줄',len(L)))
        return body(u,'\\n'.join(L),extra)
    if u['id'] in range(16413,16431):   # 미니 게임 목록의 설명 칸: 전각 16자, 7줄
        L=ko.wrap(re.sub(r'(?<=[.])\\n','\0',s).replace('\\n',' ').replace('\0','\\n'),32)
        if len(L)>7:L=ko.wrap(s.replace('\\n',' '),32)
        if len(L)>7:ERR.append((u['id'],'설명 줄',len(L)))
        return body(u,'\\n'.join(L),extra)
    if u['w']>40 and u['n']>1 and not re.search('[。●◆※]',u['jp']):u=dict(u,w=40)   # 대사 상자는 전각 20자에서 게임이 줄을 자름
    if u['id'] in range(300,1011) and u['n']>1:u=dict(u,w=36)      # 도박 말풍선: 전각 18자
    L=ko.lines(u,s)
    if '\\n\\n' in s:return body(u,'\\n'.join(L),extra)   # 빈 줄로 쪽을 나눈 글은 그대로
    if u['n']>1 and u['w']<=40 and len(L)>3 and not re.search('[。●◆※]',u['jp']):   # 대사: 다음 쪽에 자투리만 남으면 문장 중간의 줄바꿈을 풀어 봄
        M=ko.lines(u,re.sub(r'(?<![.?!…,\])다오까요네군지라소게죠나])\\n *',' ',s))
        if (len(M)+2)//3<(len(L)+2)//3:L=M;REFLOW.append(u['id'])
    if L is not None and u['n']>1 and u['w']<=40 and not re.search('[。●◆※]',u['jp']) and u['id'] not in REFLOW:   # 넘친 자투리가 한 줄로 남고 문장이 이어지면 다음 줄과 붙임
        P=s.split('\\n');Q=[P[0]];ch=0
        for x in P[1:]:
            W=ko.lines(u,Q[-1])
            if len(W)>1 and ko.vw(W[-1])<=16 and JOIN(Q[-1],x) and x.strip():Q[-1]=Q[-1].rstrip()+' '+x.lstrip();ch=1
            else:Q.append(x)
        if ch:
            M=ko.lines(u,'\\n'.join(Q))
            if len(M)<=len(L):ORPH.append((u['id'],L,M));L=M
    if u['n']>1 and u['w']<=40 and not re.search('[。●◆※]',u['jp']):L=wide(u,s,L)
    return body(u,'\\n'.join(L),extra)
NLONG=nametok();NNAME=len(PAIRS)
