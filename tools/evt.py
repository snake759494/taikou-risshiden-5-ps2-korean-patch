"""TR5 이벤트 스크립트 파서. 가변 크기 명령은 게임 처리기를 모의실행해 크기를 얻는다."""
import struct,os,sys,pickle
from collections import Counter
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
import fs
u32=lambda x,p:struct.unpack_from('<I',x,p)[0]
u16=lambda x,p:struct.unpack_from('<H',x,p)[0]
FILES=[i for i in range(244,575,2)]
def sections(b):
    n=u32(b,4);o=list(struct.unpack_from('<%dI'%(n+1),b,8));return [b[o[i]:o[i+1]] for i in range(n)]
class Sim:
    ACT=0x23ac50;PB=0x23ab00;VAL=0x246b60
    REAL=[(0x23ac50,0x242d10),(0x246700,0x251d00),(0x3432f0,0x343370)]
    def __init__(s):
        from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS64,UC_MODE_LITTLE_ENDIAN,UC_HOOK_BLOCK
        import unicorn.mips_const as M
        s.M=M;d=bytearray(open(H+'/../iso/SLPM_662.67','rb').read()[0x80:0x80+0x552280])
        for a in range(0x130000,0x260000,4):
            w,=struct.unpack_from('<I',d,a);op=w>>26
            if op==28 and w&0x3f==0x28 and (w>>16&31)==0: w=(w&0x03e00000)|(w&0xf800)|0x25
            elif op==31: w=(w&0x3ffffff)|63<<26
            elif op==30: w=(w&0x3ffffff)|55<<26
            else: continue
            struct.pack_into('<I',d,a,w)
        u=s.u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS64|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x2000000);s.img=bytes(d);u.mem_write(0x100000,s.img)
        s.rv=0;s.jr=0x90000;u.mem_write(s.jr,struct.pack('<II',0x03e00008,0));s.pb=[]
        def hk(u,a,sz,_):
            if a==0x90000 or (0x100000<=a and not any(x<=a<y for x,y in s.REAL)):
                if u.reg_read(M.UC_MIPS_REG_RA)==a:return
                u.reg_write(M.UC_MIPS_REG_V0,s.rv);u.reg_write(M.UC_MIPS_REG_PC,u.reg_read(M.UC_MIPS_REG_RA))
        u.hook_add(UC_HOOK_BLOCK,hk)
        def pb(u,a,sz,_):s.pb.append(u.reg_read(M.UC_MIPS_REG_A1)-0x1a00000)
        u.hook_add(UC_HOOK_BLOCK,pb,begin=s.PB,end=s.PB+4)
    def run(s,fn,cmd,rv=0):
        u,M=s.u,s.M;s.pb=[];s.rv=rv
        u.mem_write(0,struct.pack('<I',s.jr)*0x1000);u.mem_write(0x1a00000,cmd[:4096].ljust(4096,b'\0'));u.mem_write(0x1b00000,b'\0'*256)
        u.mem_write(0x1b00014,struct.pack('<I',0x1b00080));u.mem_write(0x1b00080,struct.pack('<8I',*[s.jr]*8))
        u.reg_write(M.UC_MIPS_REG_GP,0x660000);u.reg_write(M.UC_MIPS_REG_SP,0x1800000)
        a,b=(0x1b00000,0x1a00000);u.reg_write(M.UC_MIPS_REG_A0,a);u.reg_write(M.UC_MIPS_REG_A1,b);u.reg_write(M.UC_MIPS_REG_RA,0x90100)
        u.emu_start(fn,0x90100,count=200000)
        return u.reg_read(M.UC_MIPS_REG_V0)&0xffffffff
SIM=None;C={}
def slen(x,p): return (x.index(0,p)-p+4)&~3
def sim(fn,x,p,n=64):
    global SIM
    k=(fn,bytes(x[p:p+n]))
    if k not in C:
        if SIM is None:SIM=Sim()
        C[k]=SIM.run(fn,k[1])
    return C[k]
V8={3:(0x49,),0xd:(1,),0x11:(3,4),0x12:(3,4,6,7),0x13:(2,3),0x14:(3,4),0x15:(3,4),0x17:(1,),0x8d:(0,),0x91:(2,3,0xb),0x92:(2,3,6),0x93:(2,3),0x94:(2,3),0x95:(2,3),0x97:(0,)}
def val(x,p): return 8 if x[p+1]&0x7f in V8.get(x[p],()) else 4
SZ={o:4 for o in range(0x14,0x5e)};SZ.update({0x27:8,0x36:8,0x38:8,0x40:8,0x49:8,0x4d:8,0x5b:8,0x41:12,0x45:12,0x32:0x30,0x33:0x24,0x34:0x30})
VAR={0x3c,0x42,0x48}

def cmd(x,p):
    op=x[p]
    if op in(0,1,2):return u32(x,p)>>8<<2,p+4
    if op in(4,5,9):return u16(x,p+2)>>3<<2,p+4
    if op==8:return u16(x,p+2)<<2,p+4
    if op in(0xc,0xd):return (u16(x,p+2)&0x1ff)<<2,p+(x[p+1]>>4<<2)
    if op in(0xe,0xf):return u32(x,p)>>8<<2,p+4
    if op in(0xa,0xb):return u16(x,p+2)>>3<<2,None
    if op in(6,7):return u32(x,p)>>9<<2,p+4+(val(x,p+4) if x[p+1]&1 else 0)
    if op in(0x11,0x12,0x13,0x1e,0x4a):return 4+slen(x,p+4),None
    if op in(0x5a,0x15):
        q=p+4
        for _ in range(3 if op==0x5a else x[p+1]):q+=slen(x,q)
        return q-p,None
    if op==0x10:
        m=x[p+1]&3
        a=val(x,p+4) if m==3 else 0
        return 4+a+val(x,p+4+a),None
    if op==3:return 4,None
    if op in(0x16,0x17,0x18,0x19):return u16(x,p+4)<<2,None
    if op==0x1c:return u32(x,p)>>11<<2,None
    if op in VAR:return sim(Sim.ACT,x,p,1024),None
    if op in SZ:return SZ[op],None
    raise ValueError('op %x'%op)
def tree(x,p,end,err,tag=()):
    out=[]
    while p<end and x[p]:
        try:r,q=cmd(x,p)
        except Exception as e:err.append((tag,hex(p),repr(e)[:80],x[p:p+20].hex(' ',4)));break
        if r<=0 or p+r>end or r&3: err.append((tag,hex(p),hex(end),r,x[p:p+20].hex(' ',4)));break
        if q:
            c,t=tree(x,q,p+r,err,tag+((x[p],hex(p),r),));out.append((x[p],x[p:q],c,t))
        else: out.append((x[p],x[p:p+r],None,b''))
        p+=r
    return out,x[p:end]
def flat(t): return b''.join(h+(flat(c)+tl if c is not None else b'') for o,h,c,tl in t)
if __name__=='__main__':
    import collections
    E=[];cnt=Counter();sz=collections.defaultdict(Counter);tails=Counter()
    def walk(t):
        for o,h,c,tl in t:
            cnt[o]+=1
            if c is None:sz[o][len(h)]+=1
            else:walk(c);tails[len(tl)]+=1
    ns=0
    F=FILES if len(sys.argv)<2 else [int(a) for a in sys.argv[1:]]
    for f in F:
        for k,s in enumerate(sections(fs.get(f))):
            ns+=1;er=[];t,tl=tree(s,0,len(s),er);tails['S%d'%len(tl)]+=1
            if flat(t)+tl!=s:er.append('왕복')
            if er:E.append((f,k,er[:1]))
            walk(t)
    print(ns,'구간','오류',len(E));[print(e) for e in E[:25]]
    print(sorted(cnt.items()));print({hex(o):dict(c.most_common(4)) for o,c in sz.items() if o not in(0x11,0x12,0x13)});print([(k,v) for k,v in tails.items() if k not in(4,'S4')][:20])
