"""gp 거쳐 쓰는 글 참조 찾기: python tools/gpr.py 글주소"""
import sys,struct;sys.path[:0]=['tools'];import fs
E=fs.E;gp=0x658370;W=struct.unpack_from('<%dI'%(0x427000//4),E,0x80);t=int(sys.argv[1],16);b=struct.pack('<I',t);i=0
while (i:=E.find(b,i+1))>0:
    a=i+0xfff80;print('포인터',hex(a),[hex(0x100000+4*k) for k,w in enumerate(W) if w&0xffff==(a-gp)&0xffff and w>>21&31==28 and w>>26 in(35,9)] if abs(a-gp)<0x8000 else '')
