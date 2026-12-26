"""번역문 검사. python tools/ko.py 07   (폭 단위: 한글 2칸, 띄어쓰기·숫자 1칸)"""
import json,re,sys,glob,os
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];T=H+'/../trans'
from units import wid,tagw
P=('은','이','을','와','로','이나','이라','이다','아','이여')
TAGRE=re.compile(r'<[^<>]*>|%[-+ 0-9.]*(?:l?[dsuxmwy])')
FREE=re.compile(r'<(나|너|저자|이자|님|님2|상대|셋째|손님|셋째이름|상대성|상대성2|직함|셋째님[0-9A-F]*)>')
def load_units():return json.load(open(T+'/units.json',encoding='utf8'))
def load_ko(nn=None):
    r={};fs=([] if nn else [T+'/ko/auto.tsv'])+sorted(glob.glob(T+'/ko/job%s_*.tsv'%nn if nn else T+'/ko/job*.tsv'))+([] if nn else sorted(glob.glob(T+'/ko/fix*.tsv')))
    for f in fs:
        for l in open(f,encoding='utf8'):
            l=l.rstrip('\r\n').lstrip('\ufeff')
            if '\t' in l and l.split('\t')[0].strip().isdigit():
                a,b=l.split('\t',1);r[int(a)]=b.rstrip()
    return r
def norm(s):
    s=s.replace('……','…').replace('、',', ').replace('。','.')
    s=re.sub(r'\(이(로|냐|야)\)',r'(이다)\1',s);s=re.sub(r'\(이(오|옵)\)',r'이\1',s);s=re.sub(r'\(이다\)(?!렷|야|옵|로|냐|다)','(이다)다',s)   # 번역문에 적힌 (이다)·(이로)… 를 바른 꼴로
    s=re.sub(r'\(이\)(?=[가-힣])',lambda m:'(이다)',s).replace('(이다)라','(이라)').replace('(이다)오','이오').replace('(이다)옵','이옵').replace('(이다)무','이무')
    s=re.sub(r'<([PC][0-9A-F]+|나|너|저자|이자|[^<>:]*):[^<>]*>',r'<\1>',s)
    s=s.translate({0xff10+i:0x30+i for i in range(10)}|{ord('！'):'!',ord('？'):'?',ord('（'):'(',ord('）'):')',ord('，'):',',ord('．'):'.',ord('　'):' ',ord('—'):'-',ord('–'):'-',ord('“'):'"',ord('”'):'"',ord('’'):"'",ord('‘'):"'",ord('·'):'・',ord('～'):'~'})
    return s
PAIR=re.compile(r'\[([^\[\]|]*)\|([^\[\]|]*)\]')
NMW={}
def vw(s):
    s=PAIR.sub(lambda m:max(m[1],m[2],key=wid),s)
    s=re.sub(r'(?<=[>sdumwykM\]』」])\((%s)\)'%'|'.join(P),lambda m:'이' if m[1]=='이다' else m[1][-1:],s)
    s=re.sub(r'<(셋째님[0-9A-F]+)>',lambda m:'<%s:%s>'%(m[1],NMW.get(m[1],'변수')),s)
    return wid(re.sub(r'<P([0-9A-F]{4})>',lambda m:'<P%s:%s>'%(m[1],NMW[m[1]]) if m[1] in NMW else m[0],s))
def wrap(s,W):
    out=[]
    for para in s.split('\\n'):
        ind=re.match(' *',para)[0];cur=None
        for w in re.split(r' (?![^\[\]]*\])',para[len(ind):]):
            if cur is not None and vw(cur+' '+w)>W:out.append(cur);cur=w
            else:cur=ind+w if cur is None else cur+' '+w
        out.append(cur)
    return out
NARROW=[]
def lines(u,s):
    """긴 성명(17칸)으로도 줄 수가 늘지 않으면 그쪽을 쓴다"""
    import units
    A=_lines(u,s)
    if u['n']==1:return A
    R=A
    for full,pl,px,fa in((17,13,4,12),(17,13,2,12),(17,13,0,12),(17,11,0,11),(15,11,0,11),(15,8,0,11),(17,13,4,8),(17,13,2,8),(17,13,0,8),(17,11,0,8),(17,8,0,8),(15,11,0,8)):
        units.FULLN,units.PLACE,units.PX,units.FAC=full,pl,px,fa
        try:B=_lines(u,s)
        finally:units.FULLN,units.PLACE,units.PX,units.FAC=15,8,0,8
        if len(B)<=max(len(A),min(u['n'],3)):R=B;break
    return R
def _lines(u,s):
    for a,b in re.findall(r'<P([0-9A-F]{4}):([^<>]*)>',u['jp']):NMW[a]=b
    for a,b in re.findall(r'<(셋째님[0-9A-F]+):([^<>]*)>',u['jp']):NMW[a]=b
    if u['n']==1:return [s]
    return wrap(s,u['w'])
def check(u,s):
    e=[];jp=norm(u['jp']);s0=s;s=norm(s)
    if not s.strip():return ['빈 번역']
    if s=='-':return []
    b=re.findall(r'[ぁ-ヺー-ヿ㐀-鿿‹›]',s)
    if b:e.append('한자·가나: '+''.join(b)[:10])
    for c in set(re.findall(r'[가-힣]',s)):
        try:c.encode('euc-kr')
        except:e.append('2350자 밖: '+c)
    for c in set(re.findall(r'[^\x20-\x7e가-힣]',s)):
        try:c.encode('cp932')
        except:e.append('못 쓰는 글자: '+c)
    if re.search(r'[ㄱ-ㅣ]',s):e.append('낱자모')
    a,k=TAGRE.findall(jp),TAGRE.findall(s)
    for t in sorted(set(k)-set(a)):
        if t not in('<나>','<너>') or not re.search('<(나|너|저자|이자)|‹',jp):e.append('원문에 없는 태그 '+t)
    for t in sorted(set(a)):
        if FREE.match(t):continue
        if a.count(t)!=k.count(t) and not(t[1]=='P' and k.count(t)>=1):e.append('태그 개수 다름 %s (%d→%d)'%(t,a.count(t),k.count(t)))
    if [x for x in a if x[0]=='%']!=[x for x in k if x[0]=='%']:e.append('%태그 순서/개수')
    m=re.search(r'(?:<[^<>]*>|%[-0-9]*[smy])(은|는|이|가|을|를|과|와|으로|로|이여|여|아|야|이라|라)(?=[ ,.!?…\\]|$)',s)
    if m:e.append('태그 뒤 조사는 괄호형: '+m[0])
    t=PAIR.sub('',s)
    if '[' in t or ']' in t or '|' in t:e.append('존대 쌍 형식 오류')
    if PAIR.search(s) and not re.search(r'‹|<(나|너|저자|이자)',jp):e.append('원문에 ‹›·<나>가 없으면 쌍을 쓸 수 없음')
    for x in re.findall(r'(?<=[>sd\]])\(([가-힣]{1,2})\)',s):
        if x not in P and x in('는','가','를','과','으로','나','라','야','여'):e.append('조사 괄호형은 (은)(이)(을)(와)(로)(이나)(이라)(아)(이여)만')
    for x in re.findall(r'[>\]]\(([가-힣]+)\)',s):
        if x not in P and x not in('이사',):e.append('모르는 괄호 조사 '+x)
    if re.search(r'(?<=[가-힣 ])\((은|이|을|와|로|이나|이라|아|이여)\)',s):e.append('괄호형 조사는 태그·쌍 바로 뒤에서만')
    if e:return e
    L=lines(u,s)
    if len(L)>u['n']:e.append('줄 수 초과 %d>%d: '%(len(L),u['n'])+' / '.join(L))
    for l in L:
        if vw(l)>u['w']:e.append('폭 %d>%d: %s'%(vw(l),u['w'],l))
    return e
if __name__=='__main__':
    U=load_units();ids=json.load(open(T+'/jobs/ids.json'))
    if len(sys.argv)>1:nn='%02d'%int(sys.argv[1]);ids=ids[nn];ko=load_ko(nn)
    else:ids=sum(ids.values(),[]);ko=load_ko()
    bad=0;miss=[i for i in ids if i not in ko]
    for i in ids:
        if i in ko:
            e=check(U[i],ko[i])
            if e:
                bad+=1
                if bad<=50:print(i,' / '.join(e),'\n   ',ko[i][:200])
    print('전체 %d, 번역 %d, 빠짐 %d %s, 오류 %d'%(len(ids),len(ids)-len(miss),len(miss),miss[:20],bad))
