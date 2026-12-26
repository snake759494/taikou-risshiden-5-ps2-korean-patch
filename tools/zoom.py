"""확대 보기(눈금 포함): zoom.py 출력 배율 폭 f:k[:x0,y0,x1,y1] ...   (NEW=1 이면 새 그림)"""
import sys,os;sys.path[:0]=['tools']
from imgs import *
I=index();out,s,WW=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);x=y=rh=0;P=[]
if os.environ.get('NEW'):import build_img
for a in sys.argv[4:]:
    q=a.split(':');f,k=int(q[0]),int(q[1]);im=pic(f,I[f][k]) if not os.environ.get('NEW') else build_img.new(f,k)
    b=tuple(map(int,q[2].split(','))) if len(q)>2 else (0,0)+im.size
    im=im.crop(b);W2,H2=im.width*s,im.height*s
    if x+W2+30>WW:x=0;y+=rh;rh=0
    P.append((a,im,b,x,y));x+=W2+30;rh=max(rh,H2+26)
o=Image.new('RGB',(WW,y+rh),(90,60,120));D=ImageDraw.Draw(o)
for a,im,b,x,y in P:
    o.paste(im.resize((im.width*s,im.height*s),0),(x+22,y+22),im.resize((im.width*s,im.height*s),0));D.text((x+22,y),a,fill=(255,255,0))
    for t in range((b[0]+9)//10*10,b[2],10):X=x+22+(t-b[0])*s;D.line((X,y+(17 if t%50 else 12),X,y+21),fill=(255,255,255))
    for t in range((b[0]+49)//50*50,b[2],50):D.text((x+24+(t-b[0])*s,y+9),str(t),fill=(255,255,255))
    for t in range((b[1]+9)//10*10,b[3],10):Y=y+22+(t-b[1])*s;D.line((x+(17 if t%50 else 8),Y,x+21,Y),fill=(255,255,255))
    for t in range((b[1]+19)//20*20,b[3],20):D.text((x,y+18+(t-b[1])*s),str(t),fill=(255,255,255))
o.save(out);print(o.size)
