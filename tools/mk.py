"""무작위 조작으로 새 화면 모으기: TR5B=n python tools/mk.py 이름 씨앗 초 상태칸 [첫 입력]"""
import sys,time,random,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np;from PIL import Image
import emu,pad,pine
nm,seed,sec,st=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4];R=random.Random(seed)
os.makedirs('shots/mk',exist_ok=True)
K=['o']*46+['down']*14+['right']*7+['left']*7+['up']*6+['x']*8+['tri']*3+['sq']*2+['l1']*2+['r1']*3+['r2']*2
if os.environ.get('KEYS')=='go':K=['o']*70+['down']*8+['right']*6+['left']*6+['up']*5+['x']*2+['sq']*1+['r1']*1
S=[];n=0;t=time.time();log=open('shots/mk/%s.txt'%nm,'w')
if st!='-':pad.seq('L'+st)
if len(sys.argv)>5:pad.seq(sys.argv[5])
same=0
while time.time()-t<sec:
    ks=[R.choice(K) for _ in range(R.choice((1,1,2,3)))]
    pad.seq(' w.4 '.join(ks)+' w1.6');log.write(' '.join(ks)+'\n');log.flush()
    f='shots/mk/_t%s.png'%nm
    if not emu.pshot(f):log.write('화면 없음\n');continue
    im=Image.open(f).convert('RGB');a=np.asarray(im.convert('L').resize((160,120)),int)
    if a.max()<20:continue
    if S and min((np.abs(a-b)>28).mean() for b in S)<.03:
        same+=1
        if same>60 and st!='-':pad.seq('L'+st);same=0      # 막히면 처음 상태로
        continue
    same=0;S.append(a);im.save('shots/mk/%s_%03d.png'%(nm,n));n+=1
print(nm,n)
