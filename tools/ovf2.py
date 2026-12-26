"""세력·거점·성명이 길 때 넘쳐 자투리 줄이 생기는 문장(짧은 이름 기준 줄 나눔 그대로)"""
import sys,re;sys.path[:0]=['tools'];import ko,units,ktext
from post import post
ktext.body=lambda u,s,x:s
U=ko.load_units();K=ko.load_ko();out=[]
for u in U:
    k=K.get(u['id'])
    if not k or u['n']==1 or '<' not in k:continue
    t=ktext.text(u,post(u,k),{})
    if not isinstance(t,str):continue
    L=t.split('\\n');w0=40 if u['w']>40 and not re.search('[。●◆※]',u['jp']) else u['w']
    units.FAC,units.PLACE=11,11
    try:W=[ko.vw(l) for l in L]
    finally:units.FAC,units.PLACE=8,8
    o=[(w-w0,i) for i,w in enumerate(W) if w>w0]
    if o:out.append('%d n%d %s %s'%(u['id'],u['n'],str(o).replace(' ',''),'/'.join(L)))
print(len(out));print('\n'.join(out))
