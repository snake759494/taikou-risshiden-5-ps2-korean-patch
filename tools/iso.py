"""ISO9660 목록/추출.  python tools/iso.py ls | x 이름 저장"""
import struct,sys,glob,os
H=os.path.dirname(os.path.abspath(__file__))
SRC=H+'/../../Taikou Risshiden V (Japan) (Koei the Best).iso'
def walk(f,lba,size,pre=''):
    f.seek(lba*2048);d=f.read(size);i=0
    while i<len(d):
        n=d[i]
        if n==0:
            i=(i//2048+1)*2048;continue
        l,=struct.unpack_from('<I',d,i+2);s,=struct.unpack_from('<I',d,i+10);fl=d[i+25];nm=d[i+33:i+33+d[i+32]].decode('latin1')
        if nm not in('\0','\1'):
            nm=nm.split(';')[0]
            if fl&2: yield from walk(f,l,s,pre+nm+'/')
            else: yield pre+nm,l,s
        i+=n
def ls(p=SRC):
    f=open(p,'rb');f.seek(16*2048);v=f.read(2048);l,=struct.unpack_from('<I',v,158);s,=struct.unpack_from('<I',v,166)
    return list(walk(f,l,s))
if __name__=='__main__':
    if sys.argv[1]=='ls':
        for x in sorted(ls(),key=lambda x:x[1]):print(*x)
    else:
        n,l,s=next(x for x in ls() if x[0]==sys.argv[2]);f=open(SRC,'rb');f.seek(l*2048);open(sys.argv[3],'wb').write(f.read(s))
