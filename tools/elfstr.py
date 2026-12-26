"""ELF 문자열 목록. rows()=[(주소, 길이, 여유칸, 문자열)]"""
import re,os,sys,struct
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
D=open(H+'/../iso/SLPM_662.67','rb').read()[0x80:0x80+0x552280];B=0x100000
CH=re.compile(rb'(?:[\x81-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]|[\x20-\x7e\x0a\xa1-\xdf\x1b])+')
JPR=re.compile('[ぁ-ヶ一-鿿、。「」？！ー％　（）①-⑳□△○×]')
RNG=[(0x543b70,0x5bd000),(0x64b000,0x652280)]
# 앞에 숫자 바이트가 붙은 고정 표: (시작, 끝, 간격, 쓸 수 있는 바이트 수)
TABS=[(0x556561,0x558211,24,10),(0x5841a6,0x5849c0,34,14),(0x585a78,0x585e68,24,10),(0x593574,0x5942c2,26,10),(0x590370,0x590400,12,10),(0x582524,0x5826dc,40,14),(0x583218,0x583420,40,14),(0x5821b4,0x5821dc,40,14)]
# 앞쪽 구역의 표(무명 이름·품계·교역품): 번역은 trans/tab5.txt 에 주소 순서대로
TAB5=[(0x526ce0,0x527ba5,19),(0x52b630,0x52b748,20),(0x52c8f0,0x52d2fe,26)]
ONE=[0x553230,0x553238,0x553240,0x5b9469]
def rows(rng=RNG):
    R=_rows(rng);O={}
    for lo,hi,st,cap in TABS:
        for a in range(lo,hi+1,st):
            e=D.index(0,a-B)
            try:t=D[a-B:e].decode('cp932')
            except UnicodeDecodeError:continue
            if len(t)and JPR.search(t):O[a]=(a,e-a+B,cap,t)
    for a in ONE:
        e=D.index(0,a-B);O[a]=(a,e-a+B,e-a+B+(2 if a==0x5b9469 else 7-(e-a+B)),D[a-B:e].decode('cp932'))
    # 표 안의 기존 항목도 칸 크기를 표에 맞춤
    return sorted([O.pop(r[0]) if r[0] in O else r for r in R]+list(O.values()))
def _rows(rng):
    R=[]
    for lo,hi in rng:
        a=lo-B;end=hi-B
        while a<end:
            if D[a]==0:a+=1;continue
            m=CH.match(D,a);e=D.index(0,a)
            if m and m.end()==e and D[a-1]==0 or m and m.end()==e and a+B>=0x55ccd0 and a+B<0x5bd000 and D[a-1]<0x20:
                try:t=D[a:e].decode('cp932')
                except UnicodeDecodeError:a=e;continue
                p=a&~3;w=struct.unpack_from('<I',D,p)[0]
                if JPR.search(t) and not(e-a<=3 and 0x100000<=w<0x8c0000) and not re.search(r'^.?[\x01-\x09]',t):
                    if not(e-a<=5 and re.search(r'[!-/:-@\[-`{-~｡-ﾟ]',t) and not re.search('%',t)):
                        q=e
                        while D[q]==0:q+=1
                        R.append((a+B,e-a,q-a-1,t))
            a=e
    return R
def tab5():
    """[(주소, 원문)]"""
    return [(a,t) for lo,hi,st in TAB5 for a in range(lo,hi+1,st) if (t:=D[a-B:D.index(0,a-B)].decode('cp932'))]
if __name__=='__main__':
    R=rows();print(len(R),sum(len(r[3]) for r in R))
