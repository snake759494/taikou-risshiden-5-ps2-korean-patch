"""한 줄·한 쪽의 글자(스프라이트) 수가 많은 문장 찾기"""
import sys,re;sys.path[:0]=['tools'];import ko,units,ktext
from post import post
ktext.body=lambda u,s,x:s
U=ko.load_units();K=ko.load_ko();R=[]
def g(l):
    l=ko.PAIR.sub(lambda m:max(m[1],m[2],key=len),l)
    l=re.sub(r'\((은|이|을|와|로|이나|이라|이다|아|이여)\)','가',l)
    l=re.sub(r'<P([0-9A-F]{4})>',lambda m:ko.NMW.get(m[1],'가'*8),l)
    return len(units.TK.sub(lambda m:m[0] if len(m[0])==1 else '가'*(units.tagw(m[0])//2+1),l))
for u in U:
    k=K.get(u['id'])
    if not k:continue
    t=ktext.text(u,post(u,k),{})
    if not isinstance(t,str):continue
    L=t.split('\\n');G=[g(l) for l in L]
    pg=max(sum(G[i:i+3]) for i in range(0,len(G),3))
    R.append((max(G),pg,u['id'],u['k'][0],t))
if __name__=='__main__':
    for key,n in((lambda r:r[0],25),(lambda r:r[1],12)):
        for r in sorted([r for r in R if r[3]=='e'],key=key,reverse=True)[:n]:print(*r[:4],r[4][:110])
        print()
