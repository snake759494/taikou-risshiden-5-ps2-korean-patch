"""TAI5MSG.DAT 읽기/표시. 번호 = 블록*1000+순번"""
import sys,struct,os
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];W=H+'/..'
from msg import tokens,kana
DEC=bytes((x-0xa5)&255 for x in range(256));ENC=bytes((x+0xa5)&255 for x in range(256))
def load():
    d=open(W+'/iso/TAI5MSG.DAT','rb').read();R={}
    for b in range(33):
        p,s=struct.unpack_from('<II',d,8*b);q=d[p:p+s].translate(DEC)
        n,=struct.unpack_from('<H',q);o=struct.unpack_from('<%dI'%n,q,2);u=sorted(set(o))+[len(q)]
        for i in range(n):R[b*1000+i]=q[o[i]:u[u.index(o[i])+1]]
    return R
def num(x):return struct.unpack('<H',x[2:4])[0] if len(x)==4 else -1
GR=['인물','형1','형2','형3','형4','보물','형6','형7','형8','형9','형A','수','형C']
def vname(x):
    c=x[1]
    if c==0xc8 or c>0x82:return '식'+x[1:].hex()
    g,i=divmod(c-1,10);return '%s%d.%s'%(GR[g],i,x[2:].hex())
def disp(b,js=lambda n:''):
    out='';kat=raw=False
    for k,x in tokens(b):
        if k=='T':out+=kana(x,kat,raw)
        elif k=='N':out+='\\n'
        elif k=='K':
            c=chr(x[1])
            if c=='K':kat=True;raw=False
            elif c=='H':kat=raw=False
            elif c=='k':kat=raw=True
        elif k in'CJ':out+='<%s%d>'%(k,num(x))
        elif k=='V':out+='<%s>'%vname(x)
        elif k=='B':out+='|' if x[2]==5 else '{B%s}'%x.hex()
        elif k=='I':out+='{IF %s}'%x[3:].hex(' ')
        elif k=='?' and x==b'\0':out+='$'
        else:out+='{%s %s}'%(k,x.hex())
    return out
