"""TAI5DATA.DAT 파일 표"""
import struct,os
W=os.path.dirname(os.path.abspath(__file__))+'/..'
E=open(W+'/iso/SLPM_662.67','rb').read();o=lambda a:a-0x100000+0x80
TAB=0x527ef0
def table():
    R=[];a=TAB
    while 1:
        s,n,f=struct.unpack_from('<3I',E,o(a))
        if f>8 or n>0x20000000 or (n==0 and s==0 and len(R)>5):break
        R.append((s,n,f));a+=12
    return R
T=table()
_D=None
def data():
    global _D
    if _D is None:_D=open(W+'/iso/TAI5DATA.DAT','rb')
    return _D
def get(i):
    s,n,f=T[i];d=data();d.seek(s*2048);return d.read(n)
if __name__=='__main__':
    print(len(T),hex(TAB+12*len(T)))
    for i,(s,n,f) in enumerate(T):
        if f:print(i,'f%d'%f,s,n);continue
        d=get(i) if n<4e7 else b''
        if not d:data().seek(s*2048);d=data().read(64)
        print(i,'s%d'%s,n,d[:24].hex(' '))
