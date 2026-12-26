"""구간의 대사 원문·번역: python tools/seg.py 블록(16진) 구간"""
import sys,struct;sys.path[:0]=['tools'];import fs,evt,ko,units
t=struct.unpack_from('<166I',fs.E,0x536580-0x100000+0x80);U=ko.load_units();K=ko.load_ko()
fl=244+2*t.index(int(sys.argv[1],16));j=int(sys.argv[2])
for u in sorted((x for x in U if x['k'][0]=='e'),key=lambda x:x['id']):
    for a in u['at']:
        if a[0]==fl and a[1]==j:print(a[2:],u['id'],u['jp'][:110],'→',(K.get(u['id'])or'')[:110])
