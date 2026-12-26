"""전작 번역 재사용(완전 일치)·열전 사본 -> ko/auto.tsv, 비슷한 전작 문장 -> trans/hint.json"""
import json,re,os,sys,difflib
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];T=H+'/../trans/'
import ko,glob
U=ko.load_units();V=json.load(open(T+'tr4/units.json',encoding='utf8'));K4={}
for f in sorted(glob.glob(T+'tr4/ko/job*.tsv'))+sorted(glob.glob(T+'tr4/ko/fix*.tsv')):
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\r\n').lstrip('\ufeff')
        if '\t' in l:a,b=l.split('\t',1);K4[int(a)]=b.rstrip()
def pre(s):return re.sub(r':(?=[^<>]*>)','\x02',s)
def norm(s):
    """태그를 뜻으로: 고정 인물은 이름, 나머지는 종류"""
    def f(m):
        t=m[1]
        if t[0]=='P' and ':' in t:return '<'+t.split(':',1)[1]+'>'
        return '<'+re.sub(r'[0-9]+.*','',t)+'>'
    s=re.sub('<([^<>]*)>',f,s);s=re.sub('‹[^›]*›','‹›',s);return re.sub(r'\\n|　| ','',s)
def tags(s):return re.findall('<([^<>]*)>',s)
D={}
for v in V:D.setdefault(norm(v['jp']),v)
def conv(u,v,k):
    a,b=tags(v['jp']),tags(u['jp'])
    if len(a)!=len(b):return None
    m={}
    for x,y in zip(a,b):
        x=x.split(':')[0];y=y.split(':')[0]
        if m.setdefault(x,y)!=y:return None
    try:return re.sub('<([^<>:]*)(:[^<>]*)?>',lambda q:'<'+m[q[1]]+'>',k)
    except KeyError:return None
if __name__=='__main__':
    out={};bad=0
    for u in U:
        v=D.get(norm(u['jp']))
        if not v or v['id'] not in K4:continue
        if '‹' in u['jp'] and re.findall('‹[^›]*›',u['jp'])!=re.findall('‹[^›]*›',v['jp']) and len(re.sub('[<‹][^>›]*[>›]','',u['jp']))<8:continue
        s=conv(u,v,K4[v['id']])
        if s is None or s=='-':continue
        if u['n']>3:s=s if u['jp'].count('\\n')==v['jp'].count('\\n') else s
        if ko.check(u,s):bad+=1;continue
        out[u['id']]=s
    ln=lambda u:len(re.sub('<[^>]*>','',u['jp']))
    print('재사용',len(out),sum(ln(U[i]) for i in out),'검사 탈락',bad)
    # 열전 사본 짝
    B={u['at'][0][0]:u for u in U if u['k']=='m' and len(u['at'][0])==2};pair={}
    f=lambda u:re.sub(r'\\n|[（）、　]','',u['jp'])
    for a,b in((17,28),(18,29),(19,30),(20,31)):
        for i in range(200):
            x=B.get(a*1000+i);y=B.get(b*1000+i)
            if x and y and difflib.SequenceMatcher(None,f(x),f(y),False).ratio()>=.85:pair[x['id']]=y['id']
    print('열전 짝',len(pair))
    # 전작의 비슷한 열전·보물·카드 설명
    c=[(v,norm(v['jp'])) for v in V if v['k']=='m' and v['at'][0][0]>=17000 and len(v['jp'])>30];hint={}
    from collections import defaultdict
    ix=defaultdict(set)
    for n,(v,t) in enumerate(c):
        for q in range(len(t)-3):ix[t[q:q+4]].add(n)
    for u in U:
        if u['k']!='m' or u['at'][0][0]<17000 or len(u['jp'])<=30 or u['id'] in pair or u['id'] in out:continue
        t=norm(u['jp']);C=defaultdict(int)
        for q in range(len(t)-3):
            for n in ix.get(t[q:q+4],()):C[n]+=1
        if not C:continue
        n,h=max(C.items(),key=lambda x:x[1])
        if h>=.45*(len(t)-3) and c[n][0]['id'] in K4:hint[u['id']]=[round(h/(len(t)-3),2),c[n][0]['jp'],K4[c[n][0]['id']]]
    print('비슷한 전작 글',len(hint),sum(ln(U[i]) for i in hint),'그중 .9 이상',sum(1 for h in hint.values() if h[0]>=.9))
    json.dump(dict(pair=pair,hint=hint),open(T+'hint.json','w',encoding='utf8'),ensure_ascii=False)
    os.makedirs(T+'ko',exist_ok=True)
    with open(T+'ko/auto.tsv','w',encoding='utf8') as g:
        for i,s in sorted(out.items()):g.write('%d\t%s\n'%(i,s))
