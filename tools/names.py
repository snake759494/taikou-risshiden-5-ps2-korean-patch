"""인명·지명·용어. REC[인물번호]=(일성명,읽기,성,이름)"""
import os,re,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];T=H+'/../trans/'
import names4 as N4,ppl5
FULL=dict(N4.FULL);SUR=dict(N4.SUR);GIV=dict(N4.GIV);FH=N4.FH;UI=dict(N4.UI)
NEW={}
for l in open(T+'names_new.txt',encoding='utf8'):
    a,b=l.rstrip('\n').split('=');NEW[a]=b
FULL.update(NEW)
REC={};ALT={}
for i,(n,y,al) in enumerate(ppl5.P[:860]):
    k=FULL[n];a,b=k.split(' ',1) if ' ' in k else ('',k)
    REC[i]=(n,y,a,b)
    for q in al:
        if q:ALT[q]=FULL[q]
for f in('ui5.txt','ui_ko.txt'):
    if os.path.exists(T+f):
        for l in open(T+f,encoding='utf8'):
            l=l.rstrip('\n')
            if '=' in l:a,b=l.split('=',1);UI[a]=b
G=dict(N4.G)
G.update({k:v for k,v in FULL.items() if len(k)>1});G.update({k:v for k,v in UI.items() if len(k)>1 and k not in N4.BAD and re.search('[〈원문〉-鿿ァ-ヶ]',k) and not re.search(r'[%\\？。、（）()：:]',k) and len(k)<9})
G={k:v for k,v in G.items() if not re.fullmatch('[ぁ-ゖー]+',k)}
GV=N4.GV
if __name__=='__main__':print(len(REC),len(G))
