"""한자 읽기 문제: 문제 60개와 보기의 한글 표기. T[원문]=번역, HJ=문제에 쓰는 한자"""
import re,os,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
import fs
LO,HI=0x5864c0,0x587a57
E=fs.E
S=[(LO+m.start(),m[0].decode('cp932')) for m in re.finditer(rb'[^\0]+',E[fs.o(LO):fs.o(HI)])]
K1='아이우에오 카키쿠케코 사시스세소 타치쓰테토 나니누네노 하히후헤호 마미무메모 야 유 요 라리루레로 와오'.replace(' ','')
B1='〈원문〉'
M=dict(zip(B1,K1));M.update(zip('〈원문〉','가기구게고자지즈제조다지즈데도바비부베보파피푸페포'))
FIRST=dict(zip('〈원문〉','가기구게고다지데도'))
YO={'〈원문〉':'캬큐쿄','〈원문〉':'샤슈쇼','〈원문〉':'차추초','〈원문〉':'냐뉴뇨','〈원문〉':'햐휴효','〈원문〉':'먀뮤묘','〈원문〉':'랴류료','〈원문〉':'갸규교','〈원문〉':'자주조','〈원문〉':'뱌뷰뵤','〈원문〉':'퍄퓨표'}
YF={'〈원문〉':'갸규교','〈원문〉':'자주조'}
def kana(s):
    s=s.replace('〈원문〉','〈원문〉').replace('〈원문〉','〈원문〉');o='';i=0
    while i<len(s):
        c=s[i];y=s[i+1:i+2]
        if c=='〈원문〉':o=o[:-1]+chr(ord(o[-1])+4)
        elif c=='〈원문〉':o=o[:-1]+chr(ord(o[-1])+19)
        elif y and y in '〈원문〉':
            o+=(YF if i==0 and c in YF else YO)[c]['〈원문〉'.index(y)];i+=1
        elif c=='〈원문〉' and o and i and (s[i-1] in '〈원문〉'):pass   # 장음
        else:o+=FIRST[c] if i==0 and c in FIRST else M[c]
        i+=1
    return o
P={'〈원문〉':'인명 ','〈원문〉':'교역품 ','〈원문〉':'다기 ','〈원문〉':'비기 ','〈원문〉':'명소 ','〈원문〉':'관직 ','〈원문〉':'관위 '}
Q={'〈원문〉':'성','〈원문〉':' 마을','〈원문〉':' 관','〈원문〉':' 요새','〈원문〉':' 요새','〈원문〉':' 마을','〈원문〉':' 신사','〈원문〉':' 료이','〈원문〉':' 도모마사','〈원문〉':' 다카히로','〈원문〉':' 마사이에','〈원문〉':' 미치후사','〈원문〉':' 가쓰테루','〈원문〉':' 간베에','〈원문〉':' 젠소','〈원문〉':' 사다나가','〈원문〉':' 히사토라','〈원문〉':' 효에사부로','':''}
T={};HJ=[]
for a,t in S:
    m=re.fullmatch('(.*?)「(.+?)」(.*)',t)
    if m:
        T[t]=P.get(m[1],m[1])+'「'+m[2]+'」'+Q[m[3]]
        for c in m[2]:
            if '〈원문〉'<=c<='鿿' and c not in HJ:HJ.append(c)
    else:T[t]=kana(t)
# 인물 정보·이름표와 같은 표기로 맞춘 정답
T.update({'〈원문〉':'간베노스케'})
if __name__=='__main__':
    print(len(S),len(HJ),''.join(HJ));print(' | '.join(k+'='+v for k,v in T.items()))
    q=[v for k,v in T.items() if '「' not in v]
    for i in range(0,len(q),4):
        if len(set(q[i:i+4]))<4:print('겹침',q[i:i+4])
