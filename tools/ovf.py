"""이름이 길 때(성명 17칸) 넘쳐서 글자가 끊기는 줄 찾기. 실제 빌드의 줄 나눔을 그대로 씀"""
import sys,collections;sys.path[:0]=['tools'];import ko,units,ktext,re
from post import post
ktext.body=lambda u,s,x:s
U=ko.load_units();K=ko.load_ko();C=collections.Counter();out=[]
for u in U:
    k=K.get(u['id'])
    if not k or u['n']==1 or '<' not in k and '%' not in k:continue
    L=ktext.text(u,post(u,k),{})
    if not isinstance(L,str):continue
    L=L.split('\\n');w0=40 if u['w']>40 and not re.search('[。●◆※]',u['jp']) else u['w']
    units.FULLN=17
    try:W=[ko.vw(l) for l in L]
    finally:units.FULLN=15
    o=[(w-w0,i) for i,w in enumerate(W) if w>w0]
    if o:C[u['k'][0],max(x[0] for x in o)]+=1;out.append('%d n%d %s %s'%(u['id'],u['n'],str(o).replace(' ',''),'/'.join(L)))
print(len(out),sorted(C.items()));print('\n'.join(out))
