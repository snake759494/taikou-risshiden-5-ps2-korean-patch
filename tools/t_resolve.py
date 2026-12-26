"""조사·존대 처리기를 unicorn으로 시험"""
import sys,os;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from unicorn import *;from unicorn.mips_const import *
import hook,ktext,font
from ktext import enc
def dec(b):
    R={font.code(c):c for c in font.HANGUL};o='';i=0
    while i<len(b):
        if b[i]>=0x81 and b[i:i+2] in R:o+=R[b[i:i+2]];i+=2
        elif b[i]>=0x81:o+=b[i:i+2].decode('cp932','replace');i+=2
        else:o+=chr(b[i]);i+=1
    return o
P=hook.PKEY;p=lambda k:bytes([0xf2,0x50+P[k]])

pr=ktext.pair('저','나');q=ktext.pair('했습니다','했다')
T=[(b'\xf2\x40'+pr+p('이')+enc(' 노부나가')+p('을')+enc(' 공격')+q,'제가 노부나가를 공격했습니다'),
(b'\xf2\x41'+pr+p('이')+enc(' 하시바 히데요시')+p('와')+enc(' 성')+p('로')+q,'내가 하시바 히데요시와 성으로했다'),
(enc('돌')+p('로')+enc(' 오다 100')+p('이나')+enc(' 10')+p('을'),'돌로 오다 100이나 10을'),
(p('님')+p('을')+enc(' 가'),'주군을 가'),(enc('아사이')+p('님')+p('이')+enc(' 와')+b'\n'+p('님')+enc(', ')+p('님')+p('은'),'아사이 님이 와\n주군, 주군은'),
(enc('노부나가')+p('이다')+enc('냐 신겐')+p('이다')+enc('냐'),'노부나가냐 신겐이냐'),
]
T+=[(ktext.giv(a),a) for a,b in ktext.PAIRS if isinstance(a,str) and len(a)==4 and a==b]
N=[0,0]
base=0x8b7700;code,l=hook.build(enc,ktext.PAIRS,base,ktext.NNAME)
U0=Uc(UC_ARCH_MIPS,UC_MODE_MIPS64+UC_MODE_LITTLE_ENDIAN);U0.mem_map(0,0x1000000);U0.mem_write(0x100000,open(os.path.dirname(os.path.abspath(__file__))+'/../iso/SLPM_662.67','rb').read()[0x80:0x80+0x552280]);U0.mem_write(base,code)
for b,w in T:
    u=U0;u.mem_write(base,code);u.mem_write(0x900000,b+b'\0')
    u.reg_write(UC_MIPS_REG_4,0x900000);u.reg_write(UC_MIPS_REG_29,0x980000);u.reg_write(UC_MIPS_REG_31,0x9f0000)
    u.emu_start(l['resolve'],0x9f0000,count=200000);r=bytes(u.mem_read(0x900000,300)).split(b'\0')[0];g=dec(r)
    N[g==w]+=1
    if g!=w or len(T[0])<0:print('맞음' if g==w else '?',repr(g),r.hex() if w is None else '')

print('맞음',N[1],'틀림',N[0],'쌍',len(ktext.PAIRS))
# 이름 입력: 저장(h_enc) -> 펼침(h_dec)·표시(resolve) 왕복
def run(fn,b,n,src=0x900000,dst=0x901000):
    u=U0;u.mem_write(base,code);u.mem_write(src,b+b'\0');u.mem_write(dst,b'\xee'*32)
    for r,v in((4,dst),(5,src),(6,n),(29,0x980000),(31,0x9f0000)):u.reg_write(UC_MIPS_REG_0+r,v)
    u.emu_start(l[fn],0x9f0000,count=400000);assert u.reg_read(UC_MIPS_REG_29)==0x980000;return bytes(u.mem_read(dst,32))
import random;random.seed(4);H=font.HANGUL;bad=0
S=[(''.join(random.choice(H) for _ in range(k)),n) for n in(7,9) for k in(1,2,3,4) for _ in range(60)]+[('가가가가',7),('힝힝힝힝',7),('노부나가',7),('노부유키',7)]+[(a,9) for a,b in ktext.PAIRS[:126] if isinstance(a,str) and a]+[(a,7) for a,b in ktext.PAIRS[:126] if isinstance(a,str) and a]
for s,n in S:
    r=run('h_enc',enc(s),n);e=r.split(b'\0')[0]
    if len(e)>=n or r[n:]!=b'\xee'*(32-n):bad+=1;print('넘침',s,r.hex());continue
    u=U0;u.mem_write(base,code);u.mem_write(0x900000,e+p('이')+b'\0')
    u.reg_write(UC_MIPS_REG_4,0x900000);u.reg_write(UC_MIPS_REG_29,0x980000);u.reg_write(UC_MIPS_REG_31,0x9f0000);u.emu_start(l['resolve'],0x9f0000,count=200000)
    g=dec(bytes(u.mem_read(0x900000,64)).split(b'\0')[0]);j=(ord(s[-1])-0xac00)%28
    if g!=s+('이' if j else '가'):bad+=1;print('?',s,g,e.hex())
print('이름 왕복',len(S),'틀림',bad)

# 인물 성명 만들기 h_nm / h_full
def name(fn,sr,gv):
    u=U0
    u.mem_write(0x900000,(0).to_bytes(4,'little')+(0x900100).to_bytes(4,'little'));u.mem_write(0x900100,sr.ljust(9,b'\0')+gv.ljust(7,b'\0'))
    for r,v in((4,0x900000),(29,0x980000),(31,0x9f0000)):u.reg_write(UC_MIPS_REG_0+r,v)
    u.emu_start(l[fn],0x9f0000,count=400000);assert u.reg_read(UC_MIPS_REG_29)==0x980000
    return bytes(u.mem_read(u.reg_read(UC_MIPS_REG_2),64)).split(b'\0')[0]
import names as NM;c=0
for i,r in NM.REC.items():
    if i%4 and len(r[2])<5 and len(r[3])<5:continue
    s,g=ktext.sur(r[2]),ktext.giv(r[3].replace(' ',''));f=dec(name('h_full',s,g));w=(r[2]+' '+r[3].replace(' ','')).strip();n=name('h_nm',s,g);c+=1
    if f!=w or len(n)>16 or len(r[2])<5 and len(r[3])<5 and dec(n).replace(' ','')!=w.replace(' ',''):print('?',w,'|',f,'|',len(n),dec(n))
print('성명 시험',c)
