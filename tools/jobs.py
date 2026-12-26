import json,re,os
import names as N, ko
W=ko.T+'/..'
U=ko.load_units();H=json.load(open(ko.T+'/hint.json',encoding='utf8'));A=ko.load_ko();NJ=40
JUNK=set('〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉'.split())
def gloss(t):
    t=re.sub(r'<[^>]*>|‹[^›]*›','＿',t).replace('\\n','');r={};i=0
    while i<len(t):
        for n in range(min(9,len(t)-i),1,-1):
            w=t[i:i+n];v=N.G.get(w) or N.GV.get(w)
            if v and w not in JUNK:r[w]=v;i+=n;break
        else:i+=1
    return ' ⟨%s⟩'%'; '.join('%s %s'%x for x in r.items()) if r else ''
f=lambda u:re.sub(r'\\n|[（）、　0-9０-９～？－―]|〈원문〉','',u['jp'])
P={int(a):b for a,b in H['pair'].items()};AUTO={b:a for a,b in P.items() if f(U[a])==f(U[b])};NEAR={b:a for a,b in P.items() if b not in AUTO}
json.dump({str(k):v for k,v in AUTO.items()},open(ko.T+'/copy.json','w'))
BY={a:b for b,a in NEAR.items()}
V=[]
for u in U:
    if u['id'] in A or u['id'] in AUTO or u['id'] in NEAR:continue
    V.append(u)
    if u['id'] in BY:V.append(U[BY[u['id']]])
c=[len(re.sub('<[^>]*>','',u['jp']))*(.4 if u['id'] in NEAR or str(u['id']) in H['hint'] else 1)+8 for u in V];tot=sum(c);a=0;J={}
for u,x in zip(V,c):J.setdefault('%02d'%min(NJ,1+int(a*NJ/tot)),[]).append(u);a+=x
os.makedirs(ko.T+'/jobs',exist_ok=True)
KN={'m':'','eA':'','eZ':'','eB':'혼잣말 ','eC':'해설 ','eM':'선택지 ','eV':'낱말 ','eS':'낱말 '}
for k,v in J.items():
    with open(ko.T+'/jobs/job%s.txt'%k,'w',encoding='utf8') as g:
        last=None
        for u in v:
            h=str(u['at'][0][0]) if u['k']=='m' else '%d-%d'%tuple(u['at'][0][:2])
            if h!=last and u['k']!='m':g.write('== 이벤트 %s\n'%h)
            last=h;lim='' if (u['w'],u['n'])==(40,3) else '[%dx%d] '%(u['w'],u['n'])
            sp=u.get('sp','→')
            g.write('%d %s%s%s%s%s\n'%(u['id'],lim,KN[u['k']],'{%s} '%sp if sp!='→' else '',u['jp'],gloss(u['jp'])))
            if u['id'] in NEAR:g.write('   ↑ %d의 다른 판. 다른 곳만 고쳐 같은 번역을 쓴다\n'%NEAR[u['id']])
            elif str(u['id']) in H['hint']:
                r,jp,kt=H['hint'][str(u['id'])];g.write('   ↑ 전작의 비슷한 글(%d%%): %s%s\n'%(r*100,'' if r>=.9 else jp+' ⇒ ',kt))
json.dump({k:[u['id'] for u in v] for k,v in J.items()},open(ko.T+'/jobs/ids.json','w'))
print(len(V),int(tot),'사본',len(AUTO),'다른 판',len(NEAR));print({k:(len(v),os.path.getsize(ko.T+'/jobs/job%s.txt'%k)//1024) for k,v in J.items()})
