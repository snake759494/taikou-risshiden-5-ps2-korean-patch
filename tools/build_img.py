"""그림 속 글자 한글화. new(f,k)=새 그림, build()={파일:새 바이트}"""
import sys,os,struct;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import numpy as np,cv2,imgs,fs,tk5p
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
W=os.path.dirname(os.path.abspath(__file__))+'/../..'
FN={'m':'SeoulHangangEB','b':'SeoulHangangB','g':'NanumSquareNeo-eHv','d':'NanumSquareNeo-dEb','c':'NanumSquareNeo-cBd'}
LW=np.array([.3,.59,.11,0],np.float32);SS=4;_f={}
def font(n,s):
    if(n,s)not in _f:_f[n,s]=ImageFont.truetype(f'{W}/{FN[n]}.ttf',s)
    return _f[n,s]
class C:
    def __init__(s,f,k):
        s.r=imgs.index()[f][k];d=fs.get(f);t,w,h,o,l=tk5p.load(d,s.r[0]);s.t,s.w,s.h,s.o,s.l=t,w,h,o,l;a=np.frombuffer(o,np.uint8)
        s.a=a[:w*h].reshape(h,w);P=a[w*h:].reshape(-1,256,4)[:,tk5p.SW].astype(np.float32);P[...,3]=np.minimum(P[...,3]*255/128,255);s.P=P.copy();s.P[...,:3]*=P[...,3:]/255
        s.c=s.P[:,s.a].copy();s.c0=s.c.copy()
    A=0;V=None
    def L(s):return s.c0[s.V]@LW if s.V is not None else s.c0[0][...,3] if s.A else sum(c@LW for c in s.c0)/len(s.c0)
    def raw(s):
        ch=np.abs(s.c-s.c0).max((0,3))>1.5;ys,xs=np.nonzero(ch);b=s.a.copy()
        if len(ys):
            q=s.c[:,ys,xs].transpose(1,0,2).reshape(len(ys),-1);p=s.P.transpose(1,0,2).reshape(256,-1);w=np.tile([.3,.59,.11,.35],len(s.P))**.5
            q=q*w;p=p*w
            if s.V is not None:q=q[:,4*s.V:4*s.V+4];p=p[:,4*s.V:4*s.V+4]
            i=np.concatenate([((q[j:j+4000,None]-p[None])**2).sum(-1).argmin(1) for j in range(0,len(q),4000)]);b[ys,xs]=i
        return b
    def img(s):
        b=s.raw();c=s.P[0][b].copy();c[...,:3]=np.where(c[...,3:]>0,c[...,:3]*255/np.maximum(c[...,3:],1),0);return Image.fromarray(np.clip(c,0,255).astype(np.uint8))
    def data(s):return s.raw().tobytes()+s.o[s.w*s.h:]
# ---------- 글자판
def cell(ch,fn,sz,wx=1.):
    """글자 하나: 높이 sz(px)짜리 칸을 SS배로"""
    f=font(fn,200);im=Image.new('L',(300,320));ImageDraw.Draw(im).text((40,30),ch,font=f,fill=255);b=ref(fn);x=im.getbbox()
    if not x:return None
    k=sz*SS/(b[1]-b[0]);g=im.crop((x[0],b[0]-40,x[2],b[1]+40));return cv2.resize(np.array(g),(max(1,round(g.width*k*wx)),max(1,round(g.height*k))),interpolation=cv2.INTER_AREA),40*k
def ref(fn):
    if('r',fn)not in _f:
        im=Image.new('L',(300,320));D=ImageDraw.Draw(im)
        for c in'를뱀':D.text((40,30),c,font=font(fn,200),fill=255)
        b=im.getbbox();_f['r',fn]=(b[1],b[3],b[2]-b[0])
    return _f['r',fn]
def put(A,g,x,y):
    x,y=round(x),round(y);g=g[max(0,-y):,max(0,-x):];x,y=max(x,0),max(y,0);t=A[y:y+g.shape[0],x:x+g.shape[1]];np.maximum(t,g[:t.shape[0],:t.shape[1]],out=t)
def line(H,Wd,s,fn,box,sz=None,gap=1.06,al='c',minx=.72):
    """상자에 가로로"""
    x0,y0,x1,y1=box;A=np.zeros((H*SS,Wd*SS),np.uint8);sz=sz or y1-y0;b=ref(fn);em=b[2]/(b[1]-b[0])
    un=[.45 if c==' ' else .5 if c in'!.,1' else .72 if c.isascii() else 1 for c in s]
    nat=sz*em*gap*sum(un);wx=min(1,(x1-x0)/nat)
    if wx<minx:sz*=wx/minx;wx=minx
    p=sz*em*gap*wx;x={'c':(x0+x1)/2-p*sum(un)/2,'l':x0}[al];y=(y0+y1)/2-sz/2
    for c,u in zip(s,un):
        r=cell(c,fn,sz,wx)
        if r:put(A,r[0],(x+p*u/2)*SS-r[0].shape[1]/2,y*SS-r[1])
        x+=p*u
    return A
def spots(H,Wd,L,fn):
    """L=[(글자,cx,cy,크기)]"""
    A=np.zeros((H*SS,Wd*SS),np.uint8)
    for c,x,y,sz in L:
        g,o=cell(c,fn,sz);put(A,g,x*SS-g.shape[1]/2,(y-sz/2)*SS-o)
    return A
def fat(A,r):
    n=int(np.ceil(r*SS));yy,xx=np.mgrid[-n:n+1,-n:n+1];return cv2.dilate(A,(np.hypot(yy,xx)<=r*SS+.3).astype(np.uint8)) if r>0 else A
def dn(A,c):return cv2.resize(A,(c.w,c.h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def over(c,a,col):
    """col: (V,4)·(V,H,1,4) 곱한 색"""
    for v in range(len(c.c)):q=np.asarray(col[v],np.float32);c.c[v]=c.c[v]*(1-a[...,None])+q*a[...,None]
def mask(c,box,dark=True,thr=.42,ab=None):
    x0,y0,x1,y1=box;L=c.L()[y0:y1,x0:x1];M=np.zeros((c.h,c.w),bool)
    m=np.quantile(L,.6 if dark else .4);
    if ab is None:
        b=cv2.GaussianBlur(np.where((m-L if dark else L-m)>12,m,L).astype(np.float32),(0,0),6);D=(b-L)if dark else(L-b);hi=np.quantile(D,.97);M[y0:y1,x0:x1]=D>max(hi*thr,6)
    else:M[y0:y1,x0:x1]=(L<ab)if dark else(L>ab)
    return M
def erase(c,M,g=2,box=None,r=3):
    H=nd.binary_dilation(M,np.ones((3,3)),iterations=g)
    if box:z=np.zeros_like(H);z[box[1]:box[3],box[0]:box[2]]=1;H&=z
    for v in range(len(c.c)):
        q=np.clip(c.c[v],0,255).astype(np.uint8);h=H.astype(np.uint8);n=cv2.inpaint(q[...,:3].copy(),h,r,cv2.INPAINT_TELEA);a=cv2.inpaint(q[...,3].copy(),h,r,cv2.INPAINT_TELEA)
        c.c[v][H]=np.dstack([n,a])[H]
    return H
def core(c,M,q=.35,dark=True):
    """획의 알맹이 색(색표마다)"""
    L=c.L();t=np.quantile(L[M],q if dark else 1-q);K=M&((L<=t)if dark else(L>=t));return np.stack([np.median(x[K],0) for x in c.c0])
def rep(c,box,s,dark=True,fn='m',sz=None,at=None,thr=.42,g=2,bold=0,ab=None,vert=None,alpha=1,gap=1.06):
    """바탕 위 글자를 지우고 같은 자리·같은 색으로"""
    M=mask(c,box,dark,thr,ab);ys,xs=np.nonzero(M);col=core(c,M,dark=dark);erase(c,M,g,box);b=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    if vert:A=spots(c.h,c.w,vert,fn)
    else:
        t=at or (max(box[0]+1,b[0]-6),b[1],min(box[2]-1,b[2]+6),b[3]);A=line(c.h,c.w,s,fn,t,sz,gap)
    over(c,dn(fat(A,bold),c)*alpha,col)
def strk(c,box,A,w=1.6,clear=True,glow=0,light=True,rim=None,fill=None):
    """투명 바탕 + 테두리 글자. 색은 원본에서"""
    x0,y0,x1,y1=box;Z=np.zeros((c.h,c.w),bool);Z[y0:y1,x0:x1]=1;al=c.c0[c.V or 0][...,3];L=c.L();z=Z&(al>150);t=np.quantile(L[z],[.12,.9]);
    F=np.stack([np.median(x[z&((L>=t[1]*.97)if light else(L<=t[0]))],0) for x in c.c0]) if fill is None else fill
    R=np.stack([np.median(x[z&((L<=t[0]+4)if light else(L>=t[1]-4))],0) for x in c.c0]) if rim is None else rim
    if clear:c.c[:,Z]=0
    o=dn(fat(A,w),c)
    if glow:o=np.clip(cv2.GaussianBlur(o,(0,0),glow)*1.5,0,1)
    k=~Z;b=c.c.copy();over(c,o,R);over(c,dn(A,c),F);c.c[:,k]=b[:,k]
def word(c,s,rows=None,fn='m',ol=None,w1=4,w2=4,sz=None,box=None,bold=1.2,sh=None):
    """큰 결과 글자: 줄무늬 채움 + 흰 테 + 어두운 테 + 흰 번짐. 원본에서 줄마다 채움색을 잼"""
    c0=c.c0[0];al=c0[...,3]>250;L=c0@LW;mx=c0[...,:3].max(-1);mn=c0[...,:3].min(-1);ys,xs=np.nonzero(al);X=(xs.min(),ys.min(),xs.max()+1,ys.max()+1)
    ed=al&~nd.binary_erosion(al,np.ones((3,3)),iterations=2);dk=ed&(L<110);ol=np.median(c0[dk],0) if ol is None else np.array(ol,np.float32)
    F=al&(mn<185)&(np.abs(c0-ol).max(-1)>30)&(L>40);F=nd.binary_erosion(F,np.ones((3,3)),iterations=2);R=np.full((c.h,4),np.nan)
    for y in range(c.h):
        if F[y].sum()>8:R[y]=np.median(c0[y][F[y]],0)
    g=np.nonzero(~np.isnan(R[:,0]))[0]
    for j in range(4):R[:,j]=np.interp(np.arange(c.h),g,R[g,j])
    wt=np.array([230,228,226,255],np.float32) if 1 else 0
    x0,y0,x1,y1=box or (6,X[1]+w1+w2+1,c.w-6,X[3]-w1-w2-1);A=fat(line(c.h,c.w,s,fn,(x0,y0,x1,y1),sz),bold);S0=c.c[0]
    c.c[:]=0;o=dn(fat(A,w1+w2),c);gl=np.clip(cv2.GaussianBlur(dn(fat(A,w1+w2+1.5),c),(0,0),2.6),0,1);one=lambda q:[q]
    over(c,gl*.85,one(np.array([235,235,235,255])));over(c,o,one(ol));over(c,dn(fat(A,w1),c),one(wt))
    # 입체: 오른쪽 아래 어둡게, 왼쪽 위 밝게
    mv=lambda A,d:cv2.warpAffine(A,np.float32([[1,0,d*SS],[0,1,d*SS]]),(A.shape[1],A.shape[0]))
    over(c,dn(mv(A,1.3),c)*.8,one(np.array([60,50,50,255])));over(c,dn(A,c),one(R[:,None,:]))
    hi=dn(np.minimum(A,255-mv(A,1.2)),c);hc=np.clip(R[:,None,:]*.45+np.array([255,250,235,255])*.55,0,255);over(c,hi*.9,one(hc))
# ---------- 일감
J={}
def job(f,*ks):
    def d(fn):
        for k in ks:J[f,k]=fn
        return fn
    return d
def signs():
    def col(s,L,sz):return[(c,x,y,sz) for c,(x,y) in zip(s,L)]
    def dv(s,x,y0,y1,sz,wob=3):n=len(s);p=(y1-y0)/n;return[(c,x+(wob if i%2 else -wob),y0+p*(i+.5),sz) for i,c in enumerate(s)]
    return{26:((70,18,104,56),col('성',[(87,36)],26)),27:((44,4,84,84),dv('무가저택',62,6,82,19)),28:((14,2,76,90),col('성연병장',[(59,18),(32,28),(43,52),(34,76)],23)),
    29:((22,4,62,64),dv('쌀가게',40,6,62,19)),30:((14,18,48,76),dv('마구간',31,21,74,18)),31:((14,82,56,140),col('주점',[(31,98),(41,122)],23)),32:((70,10,110,68),col('여관',[(86,26),(94,50)],23)),
    33:((22,4,62,60),col('민가',[(37,20),(46,43)],23)),34:((22,4,62,64),col('상가',[(43,20),(36,46)],23)),35:((12,4,54,84),col('의원',[(38,28),(30,56)],25)),36:((72,6,116,88),col('다인집',[(90,22),(94,46),(99,70)],23)),
    37:((20,8,56,42),col('절',[(38,25)],25)),38:((10,2,54,80),col('대장간',[(28,18),(37,42),(35,66)],23)),39:((14,6,58,86),col('장인집',[(33,23),(30,46),(38,70)],23)),40:((12,4,54,84),col('남만사',[(34,20),(28,44),(32,68)],23)),
    41:((78,16,124,124),col('남만상관',[(99,34),(106,58),(95,82),(100,106)],23)),42:((14,4,58,86),dv('공가저택',36,7,84,19)),43:((14,6,56,64),col('어소',[(32,23),(38,48)],23)),44:((18,6,52,42),col('상좌',[(28,18),(40,32)],16)),
    45:((12,10,56,66),col('도장',[(36,26),(28,50)],23)),46:((16,16,64,142),col('해외교역소',[(37,32),(45,55),(32,78),(40,101),(33,125)],22)),47:((70,46,120,150),col('닌자저택',[(95,62),(102,85),(86,108),(94,132)],23)),
    48:((20,48,58,146),dv('마을연병장',38,51,144,18)),49:((74,20,122,124),dv('마을수련장',98,24,121,19)),50:((14,4,56,82),col('닌자집',[(32,20),(38,44),(32,68)],23)),
    51:((12,2,68,96),col('해적저택',[(46,20),(54,44),(25,56),(31,82)],23)),52:((16,2,74,96),col('요새',[(54,13),(60,33)],18)+col('연병장',[(30,32),(36,56),(30,80)],22)),
    53:((12,2,68,96),col('요새',[(48,13),(55,33)],18)+col('수련장',[(26,32),(34,56),(31,80)],22)),54:((14,2,66,82),col('조선소',[(41,18),(48,43),(32,67)],23)),55:((60,2,106,84),col('해적집',[(83,20),(88,44),(77,68)],23)),56:((14,2,56,62),col('자택',[(31,22),(36,47)],23))}
SG=signs()
def sign(c,k):
    box,L=SG[k];x0,y0,x1,y1=box;q=c.c0[0];Z=np.zeros((c.h,c.w),bool);Z[y0:y1,x0:x1]=1;l=q@LW;rg=q[...,:3].max(-1)-q[...,:3].min(-1)
    G=Z&(rg<26)&(l>118)&(l<215)&(q[...,3]>200);D=Z&(l<75)&(rg<30)&(q[...,3]>200);ol=np.median(q[G&nd.binary_dilation(D,iterations=2)],0);dk=np.median(q[D],0)
    G=Z&(np.abs(q-ol).max(-1)<42);M=nd.binary_closing(np.pad(G|(D&nd.binary_dilation(G,iterations=6)),8),np.ones((3,3)),iterations=2)[8:-8,8:-8]&Z;M=nd.binary_opening(M,np.ones((3,3)),iterations=2);M=nd.binary_fill_holes(M);M=nd.binary_dilation(M,np.ones((3,3)),iterations=4)&Z
    A=spots(c.h,c.w,L,'m');new=dn(fat(A,3.4),c);erase(c,M,0,None,4);over(c,new,[ol]);over(c,dn(fat(A,.35),c),[dk])
    if k==34:
        M=np.zeros((c.h,c.w),bool)
        for a,b,d,e in((86,22,100,39),(82,39,98,54),(77,54,94,69),(70,69,88,84)):M[b:e,a:d]|=(l<70)[b:e,a:d]&(q[b:e,a:d,3]>200)
        erase(c,M,1);over(c,dn(spots(c.h,c.w,[('장',90,40,18),('사',83,64,18)],'m'),c),[(38,22,24,255)])
for k in SG:J[83,k]=lambda c,k=k:sign(c,k)
for k,(s,R) in {1:('음악 감상',116),2:('패 일람',92),3:('이벤트 CG',148),4:('이어서',136),5:('미니 게임',136),6:('신무장 등록',142),7:('옵션',124),8:('처음부터',136),9:('전투 지도',113)}.items():
    def f(c,s=s,R=R):
        for d,e in((0,0),(228,2)):rep(c,(15+d,185,R-1+d,209),s,True,'b',at=(17+d,187,R-3+e+d,206),sz=19,thr=.35)
    J[23,k]=f
@job(21,1)
def _(c):c.A=1;rep(c,(28,2,205,38),'불러오는 중',False,'m',at=(38,6,196,33),sz=26,thr=.25,g=4)
@job(22,4)
def _(c):
    A=line(c.h,c.w,'태합입지전 V','m',(220,284,420,304),18);o=dn(fat(A,1.6),c);over(c,cv2.GaussianBlur(o,(0,0),1.)*.9,[(20,16,40,255)]);over(c,dn(A,c),[(250,246,232,255)])
@job(20,0)
def _(c):
    for y in(262,286):rep(c,(264,y+1,286,y+15),'메모',False,'g',at=(263,y+1,287,y+14),sz=12,g=1)
    for x in(33,105):rep(c,(x,483,x+29,501),'메모',False,'g',at=(x-1,483,x+30,500),sz=16,g=1)
@job(20,1)
def _(c):
    rep(c,(83,23,97,37),'좋',True,'g',at=(82,23,98,38),sz=13,g=1);rep(c,(103,23,117,37),'악',True,'g',at=(102,23,118,38),sz=13,g=1)
@job(20,5)
def _(c):
    for y in range(181,300,28):strk(c,(230,y,255,min(y+26,c.h)),spots(c.h,c.w,[('체',237,y+8,12),('력',247,y+17,12)],'g'))
for k,s in((4,'공'),(5,'수')):J[26,k]=lambda c,s=s:rep(c,(3,3,21,21),s,True,'m',at=(2,3,22,20),sz=16,g=1)
NUM='일이삼사오육'
def nums(c):
    L=c.c0[0][...,3];col=np.median(c.c0[0][L>=L.max()*.8],0);c.c[:]=0;over(c,dn(sum([line(c.h,c.w,s,'g',(24*i,1,24*i+22,c.h-1),16) for i,s in enumerate(NUM)]),c),[col])
for f,k in((53,5),(62,2),(67,16)):J[f,k]=nums
def one(s,sz=16):
    def f(c):L=c.c0[0][...,3];col=np.median(c.c0[0][L>=L.max()*.8],0);c.c[:]=0;over(c,dn(line(c.h,c.w,s,'g',(0,0,c.w,c.h),sz),c),[col])
    return f
for k,s in((2,'발'),(6,'문'),(7,'명'),(8,'회'),(10,'권'),(11,'장')):J[53,k]=one(s)
@job(54,0)
def _(c):
    for x0,y in((6,4),(54,4),(104,6),(150,4)):rep(c,(x0,y,x0+36,y+19),'정지',True,'g',at=(x0+2,y+2,x0+34,y+17),sz=14)
@job(54,12)
def _(c):rep(c,(4,4,78,22),'대박!',True,'g',at=(6,5,76,21),sz=15)
@job(56,1)
def _(c):rep(c,(144,96,168,114),'다음',True,'g',at=(140,97,170,114),sz=14);rep(c,(195,90,245,112),'수로',True,'g')
@job(57,1)
def _(c):rep(c,(34,362,190,384),'획득한 개수',True,'g',at=(37,365,175,383),sz=16);rep(c,(160,394,186,416),'개',True,'g',sz=17)
@job(58,1)
def _(c):rep(c,(120,86,220,108),'건재',True,'g',at=(130,88,210,107),sz=18)
@job(63,3)
def _(c):
    q=c.c0[0];red=np.median(q[(q[...,0]>200)&(q[...,1]<90)],0);A=fat(line(c.h,c.w,'성공','m',(8,7,124,47),40),1);c.c[:]=0;g=np.clip(cv2.GaussianBlur(dn(fat(A,4.5),c),(0,0),2),0,1);over(c,g*.8,[(250,240,190,255)]);over(c,dn(fat(A,2.2),c),[(250,238,190,255)]);over(c,dn(A,c),[red])
for k in(13,14,15):J[63,k]=lambda c:(setattr(c,'A',1),rep(c,(75,4,99,28),'약',False,'g',at=(75,6,99,26),sz=17))
for k,s in((20,'가'),(21,'나'),(22,'다')):
    def f(c,s=s):
        for i in range(6):
            x=round(i*70);d=i<5;y=1 if i==2 else 0
            rep(c,(x+36,4+y,x+62,33+y),'약',d,'g',at=(x+37,7+y,x+60,27+y),sz=18);rep(c,(x+4,34+y,x+63,95+y),s,d,'m',at=(x+6,40+y,x+60,92+y),sz=48,g=3,bold=1)
    J[63,k]=f
def mato(c):rep(c,(34,360,152,384),'맞힌 과녁',True,'g',at=(37,364,155,382),sz=16);rep(c,(158,394,184,416),'개',True,'g',sz=17)
J[64,4]=mato
@job(65,9)
def _(c):
    mato(c);m=lambda x,s:rep(c,(x-1,316,x+23,346),s,True,'m',at=(x-2,319,x+24,338),sz=18,ab=None);m(57,'강');m(254,'약')
@job(66,0)
def _(c):rep(c,(42,88,126,112),'군  학',True,'g',sz=20)
@job(66,2)
def _(c):
    for j in range(8):
        for i in range(4):rep(c,(24*i+4,16*j+3,24*i+21,16*j+13),NUM[i],True,'g',at=(24*i+3,16*j+2,24*i+22,16*j+14),sz=11,g=1)
for j in range(16):J[66,5+j]=lambda c,s=NUM[j%4]:rep(c,(8,6,44,27),s,True,'g',at=(8,6,44,27),sz=20)
@job(70,0)
def _(c):rep(c,(6,8,84,38),'한 장 더',True,'b',at=(8,12,83,36),sz=22)
@job(70,1)
def _(c):rep(c,(14,8,84,38),'승부!',True,'b',at=(16,12,83,36),sz=23)
@job(70,12)
def _(c):
    for i in range(4):
        for j in range(3):x=88*i;y=32*j;rep(c,(x+8,y+6,x+42,y+23),'객',True,'g',at=(x+12,y+6,x+42,y+23),sz=17)
@job(70,13)
def _(c):
    for i in range(3):
        for j in range(2):x=48*i;y=32*j;rep(c,(x+6,y+6,x+27,y+23),'객',True,'g',at=(x+5,y+6,x+28,y+23),sz=16)
def oya(c):
    for x in range(0,c.w-60,88):rep(c,(x+18,4,x+62,26),'선',True,'g',ab=62,at=(x+22,6,x+58,24),sz=17)
J[70,56]=J[73,1]=oya
@job(70,58)
def _(c):
    for i,s in enumerate('망통 한끗 두끗 세끗 네끗 다섯끗 여섯끗 일곱끗 여덟끗 아홉끗 싯핀 굿핀 아라시'.split()):x=72*(i%3);y=22*(i//3);rep(c,(x+4,y+3,x+68,y+18),s,True,'g',at=(x+6,y+3,x+66,y+18),sz=14)
@job(73,0)
def _(c):rep(c,(5,4,58,22),'굴림',True,'g',at=(6,5,57,22),sz=16)
for k,s in enumerate(('압승','적중','대성공!','패배','무승부','완벽!','완전 승리!','무상 돌파!','대박!','승리','당대 제일!','전문 정답!','훌륭함')):J[72,k]=lambda c,s=s:word(c,s)
for k,s in((0,'군의'),(1,'전투 개시')):J[95,k]=lambda c,s=s:word(c,s)
for k,s in((5,'무승부'),(6,'승리'),(7,'패배')):J[101,k]=lambda c,s=s:word(c,s)
@job(101,1)
def _(c):
    q=c.c0[0];R=np.zeros((c.h,4));al=nd.binary_erosion((q[...,3]>250)&(q[...,0]>170),np.ones((3,3)));g=[y for y in range(c.h) if al[y].sum()>4]
    for y in g:R[y]=np.median(q[y][al[y]],0)
    for j in range(4):R[:,j]=np.interp(np.arange(c.h),g,R[g,j])
    A=fat(line(c.h,c.w,'연승 중','m',(4,8,c.w-6,60),48),1);c.c[:]=0;mv=lambda A,d:cv2.warpAffine(A,np.float32([[1,0,d*SS],[0,1,d*SS]]),(A.shape[1],A.shape[0]))
    over(c,cv2.GaussianBlur(dn(mv(fat(A,1),2),c),(0,0),.8)*.85,[(50,42,30,255)]);over(c,dn(mv(A,.8),c),[(150,100,20,255)]);over(c,dn(A,c),[R[:,None]]);over(c,dn(np.minimum(A,255-mv(A,1)),c)*.7,[(255,250,190,255)])
def small(c,s):
    q=c.c0[0];rg=q[...,:3].max(-1)-q[...,:3].min(-1);F=nd.binary_erosion((q[...,3]>250)&(rg>50));g=[y for y in range(c.h) if F[y].sum()>2];R=np.zeros((c.h,4))
    for y in g:R[y]=np.median(q[y][F[y]],0)
    for j in range(4):R[:,j]=np.interp(np.arange(c.h),g,R[g,j])
    A=fat(line(c.h,c.w,s,'m',(4,6,c.w-6,c.h-8),42),1);c.c[:]=0;over(c,cv2.GaussianBlur(dn(fat(A,3.2),c),(0,0),.7)*.85,[(60,55,60,255)]);over(c,dn(fat(A,2),c),[(238,236,236,255)]);over(c,dn(A,c),[R[:,None]])
J[101,2]=lambda c:small(c,'승');J[101,3]=lambda c:small(c,'패')
def di(x,y,s):return[(s[0],x+8,y+8,13),(s[1],x+18,y+17,13)]
@job(101,0)
def _(c):
    c.V=1
    for i in range(7):x=1+26*i;strk(c,(x,181,x+25,206),spots(c.h,c.w,di(x,181,'체력'),'g'))
    for j in(0,30):
        for x,s in((2,'공격'),(48,'방어'),(94,'명중'),(140,'이동')):
            strk(c,(x-1,209+j,x+44,239+j),spots(c.h,c.w,[(s[0],x+11,220+j,18),(s[1],x+32,228+j,18)],'d'),2)
@job(93,1)
def _(c):
    for x in(160,186,212):strk(c,(x,25,x+26,50),spots(c.h,c.w,di(x+1,26,'체력'),'g'))
    strk(c,(2,82,122,108),line(c.h,c.w,'군의 예약 중','d',(6,85,120,104),18),1.6,glow=1.2,rim=[(48,128,24,255)]*len(c.c))
@job(96,0)
def _(c):
    for x in(160,186,212):strk(c,(x,25,x+24,50),spots(c.h,c.w,di(x+1,26,'체력'),'g'))
    strk(c,(2,82,124,108),line(c.h,c.w,'군의 예약 중','d',(6,85,120,104),18),1.6,glow=1.2,rim=[(48,128,24,255)]*len(c.c))
def wi(c):
    b=c.c.copy();strk(c,(0,0,c.w,c.h),sum([line(c.h,c.w,'위','g',(16*i,1,16*i+15,15),12) for i in range(4)]),1.3)
J[88,24]=J[93,2]=wi
@job(83,14)
def _(c):rep(c,(15,10,76,32),'대방침',True,'m',at=(17,12,72,30),sz=17);rep(c,(15,38,72,58),'전  략',True,'m',at=(17,39,68,56),sz=17);rep(c,(15,76,72,96),'방  침',True,'m',at=(17,78,68,95),sz=17)
@job(83,15)
def _(c):rep(c,(30,10,72,27),'무장',True,'m',sz=15);rep(c,(150,10,192,27),'주명',True,'m',sz=15);rep(c,(276,10,320,27),'평가',True,'m',sz=15)
def rec(c):rep(c,(42,6,112,37),'마주',True,'b',sz=18);rep(c,(170,6,343,37),'게임 내 연월',True,'b',sz=18);rep(c,(346,6,450,37),'갱신일',True,'b',sz=18)
J[82,0]=J[82,2]=rec
# ---------- 34: 미니 게임 설명용 축소 화면(200x142). (글자, x0,y0,x1,y1[, 밝은 글자])
def LG(*a):
    X={4:(115,136,157,178),3:(137,157,178),2:(157,178),1:(178,)}[len(a)];return[(s,x,126,x+12,134,1) for s,x in zip(a,X)]
def TB(d):return[('년',21,11,27,18),('월',33,11,38,18),('일',44+d,11,50+d,18),('관',71,11,77,18),('문',86+d,11,92+d,18),('가쓰야마관',136,11,156,18)]
def NU(n,x0,x1):return[(NUM[i],x0+(x1-x0)*i/n+1,112,x0+(x1-x0)*(i+1)/n-1,120) for i in range(n)]
M34={0:[('문',55,13,62,20),('정답이오',60,30,105,40),('큰 쪽은 이쪽인 듯하구려',43,108,142,119),('상대가 큼',112,126,136,134,1),('같음',144,126,157,134,1),('내가 큼',165,126,190,134,1)],
1:[('권',55,13,62,20),('군',17,30,26,37),('학',33,30,42,37)]+LG('선택','중지','해제','결정'),2:[('발',55,13,62,20)],
3:[('가',99,40,117,54),('나',99,70,117,87)]+[('약',143,y,149,y+7) for y in(27,60,70)]+[('선택',97,126,109,134,1),('틀 비움',118,126,142,134,1),('틀 해제',151,126,169,134,1),('결정',178,126,190,134,1)],
4:[('다음',47,32,55,39),('수로',62,29,78,38)]+LG('선택','결정'),5:[('획득한 광석',13,112,57,121),('개',52,121,59,129)]+LG('선택'),6:[('건재',46,29,63,38)]+LG('선택','해제','결정'),7:LG('이동'),
8:[('대박!',15,42,38,50)]+[('정지',x,84,x+8,92) for x in(58,79,100)]+[('아케치 미쓰히데',13,99,45,108),('좋아 좋아, 잘한다',28,108,108,117)],
9:[('발',55,12,62,20),('약',79,100,87,107),('맞힌 과녁',13,112,50,121),('개',51,121,59,129)]+LG('사각','활 힘','발사'),10:[('문',55,13,62,20)]+LG('선택','결정')+NU(6,22,73),
11:TB(0)+[('이제 됐어',133,28,153,38),('상인',36,41,54,49),('검술 사범',149,50,189,58),('선',18,52,28,60),('수상한 처녀',149,86,189,94),('도도 다카토라',156,122,189,131),('객',72,52,79,60),('객',98,52,105,60),('객',123,52,130,60),('객',153,65,159,72),('객',153,102,159,109),('끗',50,125,62,131),('끗',75,125,88,131),('닢',156,116,163,123)],
12:TB(0)+[('윽… 한 번 더인가…',109,25,156,34),('조소카베 모토치카',34,43,81,51),('취한 남자',136,43,169,51),('선',144,52,161,60),('취한 여자',34,109,67,117),('마을 남자',144,109,169,117),('이월금',75,118,96,127),('관',14,52,21,60),('관',168,52,175,60),('관',14,118,21,126),('관',168,118,175,126),('관',118,118,124,126)],
13:[('회',56,13,63,20)]+LG('선택','중지','결정'),14:[('문',55,13,62,20)]+NU(5,22,64)+LG('선택','정정','결정'),15:NU(6,21,73)+LG('선택','삭제','정정','결정'),
16:[('발',55,13,62,20),('맞힌 과녁',13,112,50,121),('개',51,121,59,129)]+LG('사각','발사'),
17:TB(0)+[('이거 졌구먼…',107,25,157,34),('수상한 처녀',34,43,74,51),('취한 남자',136,43,169,51),('선',143,52,161,60),('승려',34,109,53,117),('도도 다카토라',136,109,169,117),('닢',56,25,63,33),('닢',183,60,190,68),('닢',28,126,35,133),('닢',183,126,190,133)]}
def m34(k):
    def f(c):
        for q in M34[k]:
            s,x0,y0,x1,y1=q[0],*map(round,q[1:5]);lt=len(q)>5
            b=(x0,y0,x1,y1);M=mask(c,b,not lt,.3);col=core(c,M,.2,not lt);l=c.L()
            R=nd.binary_dilation(M,np.ones((3,3)))[y0:y1,x0:x1]
            for y in range(y0,y1):
                q=l[y,x0:x1];z=q<=np.quantile(q,.4) if lt else q>=np.quantile(q,.6);z=x0+np.nonzero(z)[0];m=x0+np.nonzero(R[y-y0])[0]
                if len(m):c.c[:,y,m]=np.median(c.c0[:,y,z],1)[:,None]
            if s=='끗':s='여덟 끗'
            over(c,np.clip(dn(fat(line(c.h,c.w,s,'g',(x0,y0+.3,x1,y1-.3),min(y1-y0-.6,13),1.04,minx=.5),.12),c)*1.15,0,1),col)
        if k==3:
            red=np.array([206,22,20,255],np.float32);b=(135,31,172,48);A=fat(spots(c.h,c.w,[('성',143.5,40,16),('공',163.5,40,16)],'m'),.3);over(c,cv2.GaussianBlur(dn(fat(A,3),c),(0,0),.7),[(250,240,200,255)]);over(c,dn(A,c),[red])
    return f
for k in M34:J[34,k]=m34(k)
_c={}
def new(f,k):
    c=C(f,k)
    if(f,k)in J:J[f,k](c)
    return c.img()
def tab(f):
    """실행 파일의 그림 위치표 (파일 위치, 간격) 또는 None"""
    global _E
    if'_E'not in globals():_E=open(W+'/work/iso/SLPM_662.67','rb').read()
    o=[r[0] for r in imgs.index()[f]];p=0x400000
    while len(o)>1:
        p=_E.find(struct.pack('<I',o[1]),p+1)
        if p<0:return None
        for st in(4,8):
            if all(struct.unpack_from('<I',_E,p+st*(k-1))[0]==x for k,x in enumerate(o)):return p-st,st
PATCH=[]
def build(log=print):
    """바뀐 파일 {번호:바이트}. 새 압축이 원래 자리보다 크면 위치표를 고쳐 뒤로 밀고, 표를 모르는 파일은 가장자리 단계를 줄여 맞춤"""
    I=imgs.index();out={};n=0;PATCH.clear()
    for f in sorted({f for f,k in J}):
        b=fs.get(f);H={I[f][k][5]:k for g,k in J if g==f};done={};R=I[f];E=[]
        for k,r in enumerate(R):
            end=R[k+1][0] if k+1<len(R) else len(b);old=b[r[0]:end]
            if r[5] not in H:E.append(old);continue
            if r[5] not in done:
                c=C(f,H[r[5]]);J[f,H[r[5]]](c);d=c.data();assert len(d)==len(c.o);e=tk5p.enc(d) if r[1]&16 else d
                if not tab(f):
                    for st in(24,40,64,96,128):
                        if len(e)<=len(old)-16:break
                        ch=np.abs(c.c-c.c0).max((0,3))>1.5;B0=c.c.copy();q=B0[...,3:];z=np.round(q/st)*st;c.c=np.where(ch[None,...,None],B0*np.minimum(z,255)/np.maximum(q,1),B0);e=tk5p.enc(c.data());c.c=B0;log('  줄임',f,k,st,len(e),len(old)-16)
                done[r[5]]=e
            e=done[r[5]];n+=1;u=tk5p.load(b,r[0])[4];T=old[u:]                     # 그림 뒤에 다른 자료가 붙은 칸은 그대로 둠
            if any(T):assert 16+len(e)<=u,(f,k);E.append((old[:16]+e).ljust(u,b'\0')+T)
            else:E.append((old[:16]+e).ljust(len(old),b'\0'))
        if any(len(e)>(R[k+1][0] if k+1<len(R) else len(b))-R[k][0] for k,e in enumerate(E)):
            assert tab(f),f;p=0;o=[]
            for k,e in enumerate(E):o.append(p);E[k]=e.ljust((len(e)+3)//4*4,b'\0');p+=len(E[k])
            PATCH.append((*tab(f),[r[0] for r in R],o,len(b),p));log('  위치표',f,len(b),p)
        out[f]=b''.join(E)
    log('그림',n,'파일',len(out));return out
def patch(e):
    for a,st,old,new,s0,s1 in PATCH:
        for k,(x,y) in enumerate(zip(old,new)):
            assert struct.unpack_from('<I',e,a+st*k)[0]==x;struct.pack_into('<I',e,a+st*k,y)
        q=a+st*len(old)
        if struct.unpack_from('<I',e,q)[0]==s0:struct.pack_into('<I',e,q,s1)
