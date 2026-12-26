"""그림 전수 목록: 캐시(ref/imgs.pkl)와 목록 그림.  python tools/imgs.py cache | sheet 파일 출력 [폭] [시작] | over 출력"""
import sys,os,pickle,hashlib;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import fs,tk5p
from PIL import Image,ImageDraw
W=os.path.dirname(os.path.abspath(__file__))+'/..';IX=W+'/ref/imgs.pkl'
def one(f):
    seen={};R=[]
    for p,t,w,h,o,l in tk5p.scan(f):
        k=hashlib.md5(o).hexdigest();R.append((p,t,w,h,l,k))
    return f,R
def index():return pickle.load(open(IX,'rb'))
def pic(f,r):
    d=fs.get(f);t,w,h,o,l=tk5p.load(d,r[0]);o=o.ljust(tk5p.info(d,r[0])[3],b"\0");return Image.fromarray(tk5p.rgba(t,w,h,o,True))
def sheet(L,out,tw=200,cols=8,bg=(90,60,120)):
    """L=[(이름,그림)]"""
    x=y=rh=0;WW=cols*tw;P=[]
    for n,im in L:
        s=min(1,(tw-4)/im.width,(tw*1.0)/im.height);im=im.resize((max(1,int(im.width*s)),max(1,int(im.height*s))),1)
        if x+im.width+4>WW:x=0;y+=rh;rh=0
        P.append((n,im,x,y));x+=max(im.width+4,46);rh=max(rh,im.height+12)
    o=Image.new('RGB',(WW,y+rh),bg);D=ImageDraw.Draw(o)
    for n,im,a,b in P:o.paste(im,(a,b+10),im);D.text((a,b-1),n,fill=(255,255,0))
    o.save(out);return o.size
if __name__=='__main__':
    c=sys.argv[1]
    if c=='cache':
        from multiprocessing import Pool
        F=[i for i,(s,n,f) in enumerate(fs.T) if not f and fs.get(i)[:4]==b'TK5P' ]
        with Pool(4) as p:I=dict(p.map(one,F,chunksize=2))
        pickle.dump(I,open(IX,'wb'));print(len(I),sum(map(len,I.values())),{f:len(r) for f,r in I.items()})
    elif c=='over':
        I=index();L=[]
        for f,R in I.items():
            for k in sorted({0,1,2,len(R)//2,len(R)-1}):
                if 0<=k<len(R):L.append(('%d:%d/%d'%(f,k,len(R)),pic(f,R[k])))
        n=70;[print(sheet(L[i:i+n],sys.argv[2]%(i//n),150,12)) for i in range(0,len(L),n)]
    else:
        f=int(sys.argv[2]);R=index()[f];a=int(sys.argv[5]) if len(sys.argv)>5 else 0;S=set();L=[]
        for k,r in enumerate(R):
            if r[5] in S or k<a:continue
            S.add(r[5]);L.append(('%d'%k,pic(f,r)))
            if len(L)>=int(sys.argv[6] if len(sys.argv)>6 else 80):break
        print(len(R),L[-1][0],sheet(L,sys.argv[3],int(sys.argv[4]) if len(sys.argv)>4 else 200))
