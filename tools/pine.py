"""PCSX2 PINE 메모리 읽기/쓰기"""
import socket,struct
import os
PORT=28173+int(os.environ['TR5B']) if os.environ.get('TR5B') else 28173
class P:
    K=None
    def __init__(s):
        if P.K is None:P.K=socket.create_connection(('127.0.0.1',PORT),5)
        s.k=P.K
    def cmd(s,b):
        try:return s._cmd(b)
        except Exception:
            P.reset();raise
    @staticmethod
    def reset():
        try:P.K.close()
        except Exception:pass
        P.K=None
    def _cmd(s,b):
        s.k.sendall(struct.pack('<I',len(b)+4)+b);r=b''
        while len(r)<4 or len(r)<struct.unpack('<I',r[:4])[0]: 
            c=s.k.recv(65536)
            if not c:raise OSError('끊김')
            r+=c
        assert r[4]==0,r[:8];return r[5:]
    def read(s,a,n):
        o=b''
        while n>0:
            c=min(n//8+1,5000);o+=s.cmd(b''.join(struct.pack('<BI',3,a+8*i) for i in range(c)));a+=8*c;n-=8*c
        return o
    def write(s,a,d):
        for k in range(0,len(d),4000): s.cmd(b''.join(struct.pack('<BIB',4,a+k+i,v) for i,v in enumerate(d[k:k+4000])))
def mem(): return P().read(0x100000,0x1f00000)[:0x1f00000]
