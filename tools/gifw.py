"""상태 파일의 그리기 목록 해석: python tools/gifw.py 상태파일 [v]"""
import sys,struct,zipfile,collections
f=sys.argv[1];M=zipfile.ZipFile(f).read('eeMemory.bin') if f.endswith('p2s') else open(f,'rb').read()
u=lambda a:struct.unpack_from('<I',M,a&0x1ffffff)[0]
q=lambda a:struct.unpack_from('<2Q',M,a&0x1ffffff)
BUF=0x76f360
def chain(a):
    """(종류,주소,쿼드 수,VIF 명령 둘)"""
    R=[];st=[];n=0
    while n<20000:
        n+=1;t=u(a);c=t>>28&7;z=t&0xffff;ad=u(a+4);v=(u(a+8),u(a+12))
        if c==1:R.append(('cnt',a+16,z,v));a=a+16+16*z
        elif c==3:R.append(('ref',ad,z,v));a+=16
        elif c==4:R.append(('refs',ad,z,v));a+=16
        elif c==0:R.append(('refe',ad,z,v));break
        elif c==2:R.append(('next',a+16,z,v));a=ad
        elif c==5:R.append(('call',a+16,z,v));st.append(a+16+16*z);a=ad
        elif c==6:
            R.append(('ret',a+16,z,v))
            if not st:break
            a=st.pop()
        else:R.append(('end',a+16,z,v));break
    return R
if __name__=='__main__':
    for i in(0,1):
        R=chain(BUF+i*0xa0000);print('버퍼',i,len(R),collections.Counter(r[0] for r in R),sum(r[2] for r in R)*16)
        print(collections.Counter((r[0],'%02x'%(r[3][0]>>24),'%02x'%(r[3][1]>>24)) for r in R))
        if len(sys.argv)>2:
            for r in R[:int(sys.argv[2])]:print(r[0],hex(r[1]),r[2],[hex(x) for x in r[3]],[hex(x) for x in q(r[1])] if r[2] else '')
    print('커서',hex(u(0x658370-0x566c)),'색인',u(0x658370-0x5670),'채널',hex(u(0x658370-0x60f0)))
RN={0:'PRIM',1:'RGBAQ',2:'ST',3:'UV',4:'XYZF2',5:'XYZ2',6:'TEX0',7:'TEX0_2',8:'CLAMP',0xa:'FOG',0xc:'XYZF3',0xd:'XYZ3',0x14:'TEX1',0x18:'XYOFF',0x40:'SCIS',0x42:'ALPHA',0x47:'TEST',0x4c:'FRAME',0x4e:'ZBUF'}
def packets(a,z):
    """GIF 패킷을 (레지스터,값,주소) 목록으로"""
    e=a+16*z
    while a<e:
        lo,hi=q(a);n=lo&0x7fff;fl=lo>>58&3;nr=lo>>60 or 16;a+=16
        if fl>=2:yield 'IMG',n,a;a+=16*n;continue
        for _ in range(n):
            for r in range(nr):
                k=hi>>4*r&15
                if fl==0:
                    x,y=q(a)
                    if k==14:yield y&0xff,x,a
                    elif k in(4,5):yield k,x&0xffff|(x>>32&0xffff)<<16|(y&0xffffffff)<<32,a
                    else:yield k,x,a
                    a+=16
                else:
                    yield k,struct.unpack_from('<Q',M,a&0x1ffffff)[0],a;a+=8
        a=(a+15)&~15
def prims(b):
    """(패킷번호, 종류, [(x,y)...], [(u,v)], 색, TEX0)"""
    P=None;V=[];ox=oy=0;t0=0;col=0;uv=[];out=[];st={}
    N={0:1,1:2,2:2,3:3,4:3,5:3,6:2}
    for i,r in enumerate(chain(BUF+b*0xa0000)):
        if not r[2] or r[3][1]>>24!=0x50:continue
        for k,v,a in packets(r[1],r[2]):
            if k=='IMG':continue
            if k==0:P=v;V=[]
            elif k==1:col=v&0xffffffff
            elif k==3:uv.append((v&0x3fff,v>>16&0x3fff))
            elif k==2:uv.append(struct.unpack('<2f',struct.pack('<Q',v)))
            elif k in(6,7):t0=v
            elif k==0x18:ox,oy=v&0xffff,v>>32&0xffff
            elif k in(4,5,0xc,0xd):
                V.append(((v&0xffff)-ox,(v>>16&0xffff)-oy))
                n=N.get((P or 0)&7,1)
                if len(V)>=n:
                    if k in(4,5):out.append((i,(P or 0)&7,[(x/16,y/16) for x,y in V[-n:]],uv[-n:],col,t0,a))
                    if (P or 0)&7 in(1,0,3,6):V=[];uv=[]
            else:out.append((i,RN.get(k,hex(k)),v))
    return out
