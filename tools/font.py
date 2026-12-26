"""한글 글꼴: 한자 자리(0x889f~)에 한글 2350자 + 좁힌 칸 글자(사용자 정의)"""
import os,struct,numpy as np
from PIL import Image,ImageFont,ImageDraw
H=os.path.dirname(os.path.abspath(__file__));W=H+'/..'
HANGUL=[bytes([a,b]).decode('euc-kr') for a in range(0xb0,0xc9) for b in range(0xa1,0xff)];HI={c:i for i,c in enumerate(HANGUL)}
S=501;NK=2965        # 글꼴 파일의 1수준 한자 시작 번호와 개수
TTF=W+'/../SeoulHangangB.ttf';SZ=23;BASE=20
# 2수준 한자 342자 자리도 씀: 앞쪽은 좁힌 글자, 뒤쪽은 읽기 문제에 나오는 한자(원본 글꼴 그림 그대로)
import fs as _fs,quiz as _q
L2=[int.from_bytes(_fs.E[_fs.o(0x532390)+2*k:][:2],'little') for k in range(342)]
HJ={c:NK+342-len(_q.HJ)+k for k,c in enumerate(_q.HJ)};NC=NK+342-len(_q.HJ)
def seq(i,hj=0):
    assert i<NC or hj,'글자 자리 부족'
    if i>=NK:return L2[i-NK]
    i+=0x889f-0x8840-1;q,r=divmod(i,188);return((0x88+q)<<8)|(0x40+r+(r>=0x3f))
CUS=[]        # 추가 글자: (2350+k)번 = 그림(실수 배열) 24용·20용
CKEY={};CJONG=[]
def enc4(g):
    p=g.reshape(-1);return((p[0::2]&15)|(p[1::2]<<4)).astype(np.uint8).tobytes()
F=ImageFont.truetype(TTF,SZ);F4=ImageFont.truetype(TTF,SZ*4);F20=ImageFont.truetype(TTF,19*4)
from fontTools.ttLib import TTFont
CMAP=TTFont(TTF).getBestCmap();MISS=set()
def draw(s,w,H=24):
    """글 s를 폭 w(픽셀)로 H줄 높이에 그림 (0~1)"""
    s=s.replace('・','·')
    for c in s:
        if c not in ' ' and ord(c) not in CMAP:MISS.add((c,s))
    adv=H*len(s.replace(' ',''))+H//2*s.count(' ')
    K=4;f4,base=(F4,BASE) if H==24 else (F20,16.6);im=Image.new('L',(adv*K,H*K),0);d=ImageDraw.Draw(im);x=0
    for c in s:
        if c==' ':x+=H//2;continue
        d.text(((x+H/2)*K,base*K),c,font=f4,fill=255,anchor='ms');x+=H
    return np.asarray(im.resize((w,H),Image.LANCZOS if w<adv else Image.BOX)).astype(float)/255
def q4(a,g=1.0):return np.clip(np.round(np.clip(a*g,0,1)*15),0,15).astype(np.uint8)
def han(H=24):return [enc4(q4(draw(c,H,H),1.05)) for c in HANGUL]
def code(c):return seq(HI[c]).to_bytes(2,'big')
def cond(s,cells):
    """s를 cells칸(24픽셀)에 좁혀 넣은 전용 글자 코드열"""
    k=(s,cells)
    if k not in CKEY:
        a=q4(draw(s,24*cells),1.12);a2=q4(draw(s,20*cells,20),1.12);o=b''
        for i in range(cells):
            CUS.append((enc4(a[:,24*i:24*i+24]),enc4(a2[:,20*i:20*i+20])));o+=seq(2350+len(CUS)-1).to_bytes(2,'big')
            j=(ord(s[-1])-0xac00)%28 if '가'<=s[-1]<='힣' else 0;CJONG.append(0 if j==0 else 1 if j==8 else 2)
        CKEY[k]=o
    return CKEY[k]
ESCP=str.maketrans({'～':'~'})
def enc(s):
    o=b''
    for c in s:o+=code(c) if c in HI else c.encode('ascii') if ord(c)<0x80 else c.encode('cp932')
    return o
def fit(s,size):
    """널 포함 size바이트 칸에 들어가는 바이트열(널 제외)"""
    b=enc(s)
    if len(b)<size:return b
    n=(size-1)//2
    if s.count('('):return None
    return cond(s,n)
HALF="~%#[]_|;<>"        # 원본 반각 글꼴에 없는 글자: 안 쓰는 반각 가나 자리에 그림
HT=0x531e50        # 반각 코드표(u16, 0xffff 끝)
def half(H,d):
    """반각 글꼴 파일 d를 고쳐 돌려준다"""
    import fs
    E=fs.E;T=[];p=fs.o(HT);d=bytearray(d);n=6*H
    while 1:
        v,=struct.unpack_from('<H',E,p+2*len(T))
        if v==0xffff:break
        T.append(v&0xff)
    k0=T.index(0xa6);w=12;P=[];f=F4 if H==24 else F20
    for k,c in enumerate(HALF):
        i=k0+k;W4=max(w,int(f.getlength(c)/4)+2);im=Image.new('L',(W4*4,H*4),0);ImageDraw.Draw(im).text((W4*2,(BASE if H==24 else 16.6)*4),c,font=f,fill=255,anchor='ms')
        d[n*i:n*i+n]=enc4(q4(np.asarray(im.resize((w,H),Image.LANCZOS if W4>w else Image.BOX)).astype(float)/255,1.1));P.append((HT+2*i,ord(c)))
    return bytes(d),P
def gi(c):
    """원본 글꼴 파일 안의 한자 번호"""
    v=int.from_bytes(c.encode('cp932'),'big')
    if v in L2:return S+NK+L2.index(v)
    h,l=v>>8,v&255;return S+(h-0x88)*188+l-0x40-(l>=0x80)-(0x889f-0x8840-1)
def files():
    """{파일번호: 내용}, ELF u16 고침"""
    import fs
    O={}
    for f,H in((6,24),(8,20)):
        d=bytearray(fs.get(f));n=H*H//2;g=b''.join(han(H)+[c[H==20] for c in CUS]);assert len(g)<=NC*n
        o=bytes(d);d[S*n:S*n+len(g)]=g
        for c,i in HJ.items():k=gi(c)*n;d[(S+i)*n:(S+i)*n+n]=o[k:k+n]
        O[f]=bytes(d)
    O[5],P=half(24,fs.get(5));O[7],_=half(20,fs.get(7));return O,P
def dec4(b,w=24,h=24):
    b=np.frombuffer(b,np.uint8);p=np.empty(w*h,np.uint8);p[0::2]=b&15;p[1::2]=b>>4;return p.reshape(h,w)
if __name__=='__main__':
    cond('우쓰노미야 시로',5);O,P=files();im=[]
    import fs
    def line(b,H,ix):return np.pad(np.hstack([dec4(b[H*H//2*(S+i):][:H*H//2],H,H) for i in ix]),((0,0),(0,(24-H)*len(ix))))*17
    T='오다노부나가도요토미히데요시도쿠가와이에야쌀뷁붉꽃'
    for H,f in((24,6),(20,8)):
        im+=[line(fs.get(f),H,range(100,124)),line(O[f],H,[HI[c] for c in T if c in HI][:24]),line(O[f],H,range(2350,2374))]
    im.append(np.hstack([dec4(O[5][144*i:144*i+144],12,24) for i in range(60,108)])*17)
    im.append(np.pad(np.hstack([dec4(O[7][120*i:120*i+120],12,20) for i in range(60,108)])*17,((0,0),(0,0))))
    Image.fromarray(np.vstack([np.asarray(x)[:,:576] for x in im])).resize((1152,2*sum(x.shape[0] for x in im)),0).save(W+'/out/f.png')
