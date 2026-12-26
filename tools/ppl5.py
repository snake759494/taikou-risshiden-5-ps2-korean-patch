"""ELF 인물 표(0x55ccd0, 0xb0바이트씩)"""
import os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
from msg import kana
D=open(H+'/../iso/SLPM_662.67','rb').read()[0x80:];B=0x100000
A=0x55ccd0;ST=0xb0
def s(a,n):return D[a-B:a-B+n].split(b'\0')[0].decode('cp932','replace')
P=[]
a=A
while True:
    y=D[a+17-B:a+34-B].split(b'\0')[0]
    if len(P)>860 and not s(a,17):break
    P.append((s(a,17),kana(y,1,0),[s(a+40+17*k-0,17) for k in range(8)]));a+=ST
    if len(P)>=1000:break
if __name__=='__main__':
    print(len(P),hex(a))
    for i,p in enumerate(P):
        v=[x for x in dict.fromkeys(p[2]) if x and x!=p[0]]
        if v or i%60==0:print(i,p[0],p[1],v)
