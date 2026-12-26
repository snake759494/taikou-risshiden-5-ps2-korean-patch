"""python tools/poke.py 주소=값… (16진 32비트) | hero(주인공 모두 열기) | card(카드 모두)"""
import sys;sys.path.insert(0,'tools');import pine
p=pine.P();N={'hero':['1e9070=3e00008','1e9074=24020001'],'omake':['1d99dc=c0f66b0','1e8030=3e00008','1e8034=24020500'],'card':['1e8250=3e00008','1e8254=24020001']}
for a in sys.argv[1:]:
    for q in N.get(a,[a]):
        x,v=q.split('=');p.write(int(x,16),int(v,16).to_bytes(4,'little'));print(q,p.read(int(x,16),8)[:4].hex())
