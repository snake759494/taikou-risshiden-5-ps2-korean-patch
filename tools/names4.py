"""인명·지명·용어 표"""
import json,os,re
H=os.path.dirname(os.path.abspath(__file__));T=H+'/../trans/tr4/'
FIXG={'〈원문〉':'고토','〈원문〉':'프로이스','〈원문〉':'알메이다','〈원문〉':'천황','〈원문〉':'승려','〈원문〉':'상인','〈원문〉':'닌자','〈원문〉':'반토','〈원문〉':'쓰키야마','〈원문〉':'쓰우'}
FIXS={'〈원문〉':'나오에','〈원문〉':'나베시마','〈원문〉':'야마우치','〈원문〉':'구로하바키'}
EXTRA={655:('','프로이스'),656:('','알메이다'),671:('','미란다'),672:('','엔리코'),708:('성','문지기'),709:('쌀가게','주인'),710:('마구간','주인'),711:('주점','여주인'),712:('여관','여주인'),713:('농민','남자'),714:('농민','여자'),715:('주민','남자'),716:('주민','여자'),717:('','상인'),718:('','승려'),719:('도장','사범'),720:('','공가'),721:('','닌자'),722:('','아시가루'),723:('','나그네'),724:('취한','사내'),725:('취한','여자'),726:('수상한','처녀'),727:('','여닌자'),728:('','행상인'),729:('','시동'),730:('','호위꾼'),731:('','도적'),732:('','상닌'),733:('부대','대장'),734:('조합','주인')}
SUR={};GIV={};FULL={};REC={}
for l in open(T+'_names_raw.txt',encoding='utf8'):
    p=l.rstrip('\n').split('|')
    if len(p)!=7 or not p[0].isdigit():continue
    i,s,g,sy,gy,ks,kg=p;ks=FIXS.get(s,ks);kg=FIXG.get(g,kg)
    if g=='〈원문〉':kg='상닌'
    if ks=='-':ks=''
    if kg=='-':kg=''
    if int(i) in EXTRA:ks,kg=EXTRA[int(i)]
    REC.setdefault(int(i),[]).append((s,g,sy,gy,ks,kg))
    if ks:SUR[s]=ks
    if kg:GIV[g]=kg
    if kg:FULL[s+g]=(ks+' '+kg).strip()
FH={}
for t,k,y,ko in json.load(open(T+'_fh.json',encoding='utf8')):FH[k]={'〈원문〉':'오사카','〈원문〉':'교토'}.get(k,ko)
UI={}
for f in('ui1','ui2','ui3','ui4'):
    if os.path.exists(T+f+'.txt'):
        for l in open(T+f+'.txt',encoding='utf8'):
            l=l.rstrip('\n')
            if '=' in l:a,b=l.split('=',1);UI[a]=b
# 주인공 말투 구분이 필요 없는 낱말
G={k:v for k,v in SUR.items() if len(k)>1}
G.update({k:v for k,v in FULL.items() if len(k)>1});G.update({k:v for k,v in FH.items() if len(k)>1})
BAD=set('〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉 〈원문〉'.split())
G.update({k:v for k,v in UI.items() if len(k)>1 and k not in BAD and re.search('[〈원문〉-鿿ァ-ヶ]',k) and not re.search(r'[%\\？。、（）()：:]',k) and len(k)<9})
G={k:v for k,v in G.items() if not re.fullmatch('[ぁ-ゖー]+',k)}
GV={k:v for k,v in GIV.items() if len(k)>1 and not re.fullmatch('[ぁ-ゖー]+',k)}
if __name__=='__main__':print(len(REC),len(SUR),len(GIV),len(FH),len(UI),len(G))
