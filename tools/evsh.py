"""shots/ev 의 화면을 12장씩 모음(이미 본 것은 out/evseen.txt): python tools/evsh.py [장수] → shots/es_k.png"""
import glob,os,sys;from PIL import Image
P='out/evseen.txt';S=set(open(P).read().split()) if os.path.exists(P) else set();n=int(sys.argv[1]) if len(sys.argv)>1 else 3
F=[f for f in sorted(glob.glob('shots/ev/*.png'),key=os.path.getmtime)[:-3] if os.path.basename(f) not in S]
if len(sys.argv)>2:F=[f for f in F if sys.argv[2] in f]
step=max(1,len(F)//(12*n));G=F[::step][:12*n]
for k in range(0,len(G),12):
    o=Image.new('RGB',(1536,1536))
    for i,f in enumerate(G[k:k+12]):
        try:o.paste(Image.open(f).convert('RGB').resize((512,384)),(i%3*512,i//3*384))
        except Exception:pass
    o.save('shots/es_%d.png'%(k//12));print(k//12,[os.path.basename(f)[:-4] for f in G[k:k+12]])
open(P,'a').write('\n'.join(os.path.basename(f) for f in F)+'\n');print('전체',len(F))
