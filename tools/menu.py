"""START를 눌러 주 메뉴까지 가서 1번 칸에 상태 저장: python tools/menu.py"""
import sys,os,time;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import emu,pad,pine
from PIL import Image
def sig(f):
    im=Image.open(f).convert('RGB').resize((64,48));return im
import numpy as np
REF={}
def like(im,n):
    if n not in REF:REF[n]=np.asarray(Image.open(os.path.dirname(os.path.abspath(__file__))+'/../ref/%s.png'%n).convert('RGB'),float)
    a=np.asarray(im,float);return a.mean()>20 and np.corrcoef(a.ravel(),REF[n].ravel())[0,1]>.85
def ismenu(im):return like(im,'menu') or like(im,'menu2') or like(im,'menu3')
def tap(b,s=0):pad.seq(b)
if __name__=='__main__':
    p=pine.P();t=time.time()
    if p.read(0xF0000,4)[:4]!=bytes.fromhex('4000bfdf'):pad.install()
    # 화면 저장 한 번이 게임 안 십여 초라, 한 번 볼 때마다 두 번씩 누른다(동영상→타이틀→메뉴)
    k=0
    while time.time()-t<float(sys.argv[1] if len(sys.argv)>1 else 70):
        pad.seq('start w3 start w3' if k%2 else 'start w3');k+=1
        emu.pshot('shots/x.png')
        if ismenu(sig('shots/x.png')):print('메뉴 %.0f초'%(time.time()-t));sys.exit()
    print('못 감');sys.exit(1)
