"""python tools/tog.py [이름…]|all : ISO 안 실행 파일의 해당 패치를 원래대로 되돌림(시험용). 인자 없으면 새로 만든 ELF 그대로"""
import sys,os,struct;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import iso
P=dict(msg=[0x2fc170],ev=[0x232328],han=[0x232ef8],pf=[0x345f9c,0x34dbf4,0x472ed4,0x472fdc,0x473114],nm=[0x3057b0,0x3057b4],full=[0x2324c0,0x232958,0x232a9c,0x2fcfe0,0x2fd414],draw=[0x472d00,0x472d04],alc=[0x34c0a8,0x34d97c],buf=list(range(0x318574,0x318598,4)),heap=[0x1001d0,0x1001d8,0x1005c8,0x1005d4,0x100618,0x10062c])
K=iso.SRC.replace('(Japan)','(Korean)');l,s=[(l,s) for n,l,s in iso.ls(K) if n=='SLPM_662.67'][0]
o=open(os.path.dirname(os.path.abspath(__file__))+'/../iso/SLPM_662.67','rb').read();B=os.path.dirname(os.path.abspath(__file__))+'/../out/elf.bak'
with open(K,'r+b') as f:
    f.seek(l*2048);d=f.read(s)
    if os.path.exists(B) and len(sys.argv)>1 and sys.argv[1]!='new' and os.path.getsize(B)==s:d=open(B,'rb').read()
    else:open(B,'wb').write(d)
    d=bytearray(d)
    for n in(P if sys.argv[1:]==['all'] else sys.argv[1:]):
        for a in P.get(n,[]):d[a-0xfff80:a-0xfff7c]=o[a-0xfff80:a-0xfff7c]
    f.seek(l*2048);f.write(d)
