"""오프닝·엔딩 동영상 한글 자막. 바뀌는 GOP만 다시 인코딩하고 나머지는 원본 그대로 → out/OP.PSS, ED.PSS (크기 같음)
python tools/movko.py preview|build OP|ED"""
import sys,os,subprocess,io;H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import numpy as np,av,imageio_ffmpeg,pss,psmux,gopsplice
from PIL import Image,ImageDraw,ImageFont,ImageFilter
W=H+'/..';MOV=W+'/mov';FF=imageio_ffmpeg.get_ffmpeg_exe();HH=448
B,EB='SeoulHangangB','SeoulHangangEB';font=lambda n,s:ImageFont.truetype(f'{W}/../{n}.ttf',s)
def yuvc(c):r,g,b=c;return(16+.257*r+.504*g+.098*b,128-.148*r-.291*g+.439*b,128+.439*r-.368*g-.071*b)
BL,WH=yuvc((0,0,0)),yuvc((255,255,255));LT=yuvc((235,235,235));GD=yuvc((250,226,130))
def layer(items,h=HH,blur=2.2,grow=3,gain=1.0):
    """items=[(글,글꼴,크기,x,y,기준)] -> (글자 알파, 테두리 알파)"""
    K=3;im=Image.new('L',(640*K,h*K),0);d=ImageDraw.Draw(im)
    for t,f,s,x,y,a in items:d.text((x*K,y*K),t,font=font(f,s*K),fill=255,anchor=a)
    im=im.resize((640,h),Image.LANCZOS);A=np.asarray(im,np.float32)/255
    G=np.clip(np.asarray(im.filter(ImageFilter.MaxFilter(grow)).filter(ImageFilter.GaussianBlur(blur)),np.float32)/255*gain,0,1);return A,G
def comp(p,A,G,ct,cg):
    """p=(y,u,v) float, A/G 640x448"""
    h2=lambda a:a.reshape(HH//2,2,320,2).mean((1,3))
    for k,(a,g) in enumerate(((A,G),(h2(A),h2(G)),(h2(A),h2(G)))):q=p[k];q[:]=q*(1-g)+cg[k]*g;q[:]=q*(1-a)+ct[k]*a
Sp=.838001
Y=[(a+b)/2 for a,b in[(400,416),(423,442),(504,520),(527,547),(609,625),(632,651),(713,729),(736,756),(817,833),(840,860),(922,937),(945,964),(1026,1042),(1049,1069),(1075,1095),(1101,1121),(1127,1147),(1153,1173),(1179,1199),(1260,1276),(1284,1304),(1310,1330),(1336,1356),(1362,1382),(1388,1408),(1470,1485),(1492,1512),(1574,1589),(1597,1617),(1678,1694),(1701,1721),(1727,1747),(1809,1824),(1832,1851),(1858,1877),(1884,1904),(1910,1929),(1936,1956),(1962,1982),(1988,2008),(2070,2085),(2092,2112),(2119,2138),(2145,2164),(2226,2242),(2249,2269),(2330,2346),(2353,2373),(2435,2451),(2458,2477),(2484,2503),(2565,2581),(2588,2608),(2614,2634),(2696,2711),(2719,2738),(2800,2816),(2823,2843),(2849,2869),(2930,2947),(2953,2973),(2979,2999),(3007,3024)]]
N='''#제너럴 프로듀서|후쿠자와 에이지|#프로듀서|세리자와 히로시|#디렉터|야규 세키류사이|#CG 디렉터|야마모토 다케시|#사운드 디렉터|요시다 마사토시|#게임 디자인|오코치 다지마노카미
#프로그래머|마쓰바라 다카오|스가 히데유키|다케자와 마코토|가나리 나오키|니시모리 이사무|세리자와 히로시|#플래너|오코치 다지마노카미|야규 세키류사이|니무라 가즈아키|오하시 다카유키|이지마 게이
#CG 슈퍼바이저|가이 데쓰야|#CG 스케줄 관리|요시카와 하루히코|#캐릭터 CG|오모리 마유코|센도다 아야|#2D CG|단노 준코|무네치카 아쓰키치|시라이 가오리|고다마 메구미|히로타 마사코|에노키 히사코|와카기 무네히코
#3D CG|가토 데쓰오|오시마 히로시|기무라 마키|#이펙트|다나카 미호|#이벤트 스틸|요시다 가즈히로|#무비 편집|야마다 고지|아이자와 가쓰미|#사운드 담당|요시다 마사토시|고이케 마사토|#소프트웨어 매뉴얼|하야시 료헤이|#홍보|마쓰시타 도모미|나카무라 신이치|#협력|후지타 겐사쿠|와타누키 도루|'''.replace('\n','|').split('|')
assert len(N)==len(Y),(len(N),len(Y))
def roll():
    it=[(t.strip('#'),EB,15 if t[0]=='#' else 18,288,y,'lm') for t,y in zip(N,Y) if t];return layer(it,3500,2.6,5,1.1)
def cues(n):
    """[(시작, 끝, 함수(i)->(A,G,글자색,테두리색))]"""
    def still(s,e,L,fi,fo,ct,cg):return(s,e,lambda i:(L[0]*(k:=min(1,(i-s+1)/fi,(e-i)/fo)),L[1]*k,ct,cg))
    if n=='OP':
        d=lambda *a:layer([a],blur=1.6)
        return[still(91,164,d('리코에이션 게임',EB,24,320,256,'mm'),13,10,LT,BL),still(258,311,d('후쿠자와 에이지 프로덕션',EB,20,320,240,'mm'),1,9,LT,BL),
               still(1827,2056,layer([('태합입지전 V',EB,26,320,310,'mm')],blur=2.4,grow=7,gain=1.2),16,38,yuvc((150,28,30)),WH)]
    if n=='GP':
        W=lambda s,e,t,x,y,z=24,a='mm',fi=8,fo=8:still(s,e,layer([(t,EB,z,x,y,a)],blur=1.6),fi,fo,WH,BL);J='노부나가의 야망 천하창세'
        return[still(0,212,layer([('진 삼국무쌍 3 Empires  절찬 발매 중  4,280엔(세금 포함 4,494엔)',EB,16,320,216,'mm'),(J+'  절찬 발매 중  9,800엔(세금 포함 10,290엔)',EB,16,320,318,'mm'),
                 ('START 버튼으로 취소할 수 있습니다. 최신 정보는 게임시티에서 확인하세요.',EB,15,320,418,'mm')],blur=1.4),1,10,WH,BL),
          W(226,360,'진 삼국무쌍 3 엠파이어스',592,124,18,'rm'),W(990,1150,'전투',430,240,30),W(1050,1150,'정략',215,212,30),W(1232,1312,'경투 모드',320,264),W(1346,1410,'비주얼 데이터베이스',320,268),W(1444,1552,'캐릭터 에디트',320,268),
          W(1996,2208,'진 삼국무쌍 3 엠파이어스',320,424),W(2240,2380,J,592,124,18,'rm'),W(2866,2922,J,320,364),W(3190,3250,'뜻대로 성하 마을을 일구어라!',320,250),W(3626,3728,'적의 요새를 빼앗아라, 야전!',320,250),
          W(3788,3872,'성하 마을을 지켜 내라, 농성전!',320,250),W(4306,4534,J,320,338,24,'mm',10,18)]
    A,G=roll()
    def f(i):
        o=Sp*(i-60);k=int(np.floor(o));t=o-k
        def g(a):
            b=np.zeros((HH+1,640),np.float32);s0,s1=max(0,k),min(len(a),k+HH+1)
            if s1>s0:b[s0-k:s1-k]=a[s0:s1]
            return b[:-1]*(1-t)+b[1:]*t
        return g(A),g(G),yuvc((58,32,24)),yuvc((248,243,238))
    return[(20,3680,f)]
SRC=lambda n:open(f'{W}/iso/TAIKO5{n}.PSS','rb').read()
def es_of(d):return b''.join(d[x[7]:x[7]+x[8]] for x in pss.parse(d) if x[0]=='pes' and x[2]==0xe0)
def frames(es,Q,want=None):
    c=av.open(io.BytesIO(es),format='mpegvideo');c.streams.video[0].thread_type='AUTO'
    for i,f in enumerate(c.decode(video=0)):
        if want is not None and not want(i):continue
        a=f.to_ndarray(format='yuv420p')
        act=[q for q in Q if q[0]<=i<q[1]]
        if act:
            fl=a.astype(np.float32).ravel();M=640*HH;p=(fl[:M].reshape(HH,640),fl[M:M*5//4].reshape(HH//2,320),fl[M*5//4:].reshape(HH//2,320))
            for s,e,L in act:comp(p,*L(i))
            a=fl.clip(0,255).round().astype(np.uint8).reshape(a.shape)
        yield i,a
QS=(1.6,2,2.4,3,3.8,5,6.5,9,13)
class V:pass
def build(n):
    o=SRC(n);es=es_of(o);Q=cues(n)
    st=[];i=es.find(b'\0\0\1\xb8')                       # GOP 조각 (이 게임은 시퀀스 머리가 맨 앞에 하나뿐)
    while i>=0:st.append(i);i=es.find(b'\0\0\1\xb8',i+4)
    assert es.count(b'\0\0\1\xb3')==1;HD=es[:es.find(b'\0\0\1\xb2')];st[0]=0;ng=len(st);print(n,'GOP',ng);FR='30000/1001' if n=='GP' else '30';psmux.TICK=3003 if n=='GP' else 3000
    ch=[es[a:b] for a,b in zip(st,st[1:]+[len(es)])];np_=[len(psmux.pictures(c)) for c in ch];base=np.cumsum([0]+np_)
    need=[any(base[g]<e and base[g+1]>s for s,e,_ in Q) for g in range(ng)];runs=[]
    ch=[HD+c if g and need[g-1] and not need[g] else c for g,c in enumerate(ch)]      # 원본으로 돌아올 때 원본 머리를 다시 넣음
    for g in range(ng):
        if need[g]:
            if runs and runs[-1][1]==g:runs[-1][1]=g+1
            else:runs.append([g,g+1])
    # 엔딩처럼 긴 구간은 나눠서 병렬로
    R=[]
    for a,b in runs:
        while b-a>70:R.append((a,a+50));a+=50
        R.append((a,b))
    fs={};own={}
    for r,(a,b) in enumerate(R):
        fs[r]=open(f'{MOV}/{n}{r}.yuv','wb')
        for i in range(base[a],base[b]):own[i]=r
    for i,a in frames(es,Q,lambda i:i in own):fs[own[i]].write(a.tobytes())
    for f in fs.values():f.close()
    print('다시 인코딩할 GOP',sum(need),'구간',len(R),flush=True)
    new={q:list(ch) for q in QS};from concurrent.futures import ThreadPoolExecutor
    def job(a):
        r,q=a;ga,gb=R[r];keys=','.join('%.5f'%max(0,(base[g]-base[ga])/(30/1.001 if n=='GP' else 30)-.01) for g in range(ga,gb));p=f'{MOV}/{n}{r}_{q}.m2v'
        subprocess.run([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','yuv420p','-s',f'640x{HH}','-r',FR,'-i',f'{MOV}/{n}{r}.yuv','-c:v','mpeg2video','-threads','1','-q:v',str(q),'-g','1000','-force_key_frames',keys,'-bf','2','-sc_threshold','1000000000','-flags','+cgop','-non_linear_quant','1','-qmax','28','-intra_vlc','1','-mbd','rd','-trellis','1','-cmp','2','-subcmp','2','-f','mpeg2video',p],check=True)
        e=open(p,'rb').read();os.remove(p);s=[];i=e.find(b'\0\0\1\xb3')
        while i>=0:s.append(i);i=e.find(b'\0\0\1\xb3',i+4)
        c=[e[x:y] for x,y in zip(s,s[1:]+[len(e)])];c[-1]=c[-1].replace(b'\0\0\1\xb7',b'')
        assert [len(psmux.pictures(x)) for x in c]==np_[ga:gb],(n,r,q,[len(psmux.pictures(x)) for x in c][:9],np_[ga:gb][:9])
        if gb==ng and es.rstrip(b'\0').endswith(b'\0\0\1\xb7'):c[-1]+=b'\0\0\1\xb7'
        new[q][ga:gb]=c
    with ThreadPoolExecutor(4) as X:list(X.map(job,[(r,q) for r in range(len(R)) for q in QS]))
    for r in range(len(R)):os.remove(f'{MOV}/{n}{r}.yuv')
    Vs={}
    for q in QS:v=V();v.chunks=new[q];v.pic_offs=[[p[0] for p in psmux.pictures(c)] for c in new[q]];Vs[q]=v
    c,w,fo=gopsplice.choose(gopsplice.Schedule(o),Vs,list(QS));k=int.from_bytes(es[4:12],'big')
    out=b''.join(gopsplice.patch_seq_headers(Vs[q].chunks[g],(k>>14)&0x3ffff,(k>>3)&0x3ff) if need[g] else ch[g] for g,q in enumerate(c))
    z=psmux.remux(o,out);psmux.verify(o,z,out);assert len(z)==len(o);open(f'{W}/out/TAIKO5{n}.PSS','wb').write(z)
    from collections import Counter;print(n,Counter(q for g,q in enumerate(c) if need[g]),'지연',w,'강제',fo,'완료')
def preview(n,*L):
    L=[int(x) for x in L] or {'OP':(130,290,1860,1950,2000,2030),'ED':(300,700,1100,1400,1950,2400,2840,3240,3400),'GP':(100,300,1010,1100,1280,1380,1500,2100,2300,2900,3220,3680,3820,4400)}[n];o=Image.new('RGB',(1920,448*((len(L)+2)//3)))
    for i,a in frames(es_of(SRC(n)),cues(n),lambda i:i in L):k=L.index(i);o.paste(av.VideoFrame.from_ndarray(a,format='yuv420p').to_image(),(k%3*640,k//3*448))
    o.save(f'{MOV}/p_{n}.png')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
