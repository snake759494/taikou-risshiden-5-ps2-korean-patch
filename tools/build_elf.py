"""실행 파일: 고정 표, 문자열, 훅, 추가 구역 -> out/SLPM_662.67"""
import struct,os,sys,re
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];W=H+'/..'
import quiz,elfstr,font,ktext,hook,refs5,ruby5,fs,names as NM
from ktext import enc
SEG=0x8b7700;SEGMAX=0x8000;MAINBUF=0xe700+hook.SLOT
SKIP=[(0x5bb350,0x5bb9f0),(0x5bba20,0x5bba90),(0x5bbb78,0x5bbba0)]
KEEP=set()
import json
PJ=W+'/trans/pool.json';POOL=json.load(open(PJ)) if os.path.exists(PJ) else {}
T5X=dict(l.rstrip('\n').split('=') for l in list(open(W+'/trans/tab5.txt',encoding='utf8'))[-6:])
def look(t):
    if t in T5X:return T5X[t]
    if t in quiz.T:return quiz.T[t]
    k=t.replace('\n','\\n')
    if k in NM.UI:return NM.UI[k]
    if k.startswith('\\n') and k[2:] in NM.UI:return NM.UI[k[2:]]
    m=re.fullmatch('(.+)〈원문〉',t)
    if m and look(m[1]):return look(m[1])+' 도장'
    if t[:1]==' ' and look(t.strip()):return ' '+look(t.strip())
    m=re.fullmatch('〈원문〉([0-9]+)',t)
    if m:return '없음'+m[1]
    r=NM.FULL.get(t) or NM.FH.get(t) or NM.SUR.get(t) or NM.GIV.get(t)
    if not r and ' ' in t:r=NM.FULL.get(t.replace(' ',''))
    return r
def slot(k,size):
    """size바이트(널 포함) 칸에: 그대로 → 띄어쓰기 뺌 → 좁힘"""
    b=enc(k)
    if len(b)<size:return b
    for t in('노카미','노스케'):              # 관직: 뒤쪽 세 글자는 두 칸짜리 표식 하나로
        if k.endswith(t) and len(k)>5:
            x=(('C',t,2),)*2;b=enc(k[:-3])+ktext.pcode(*x)
            if len(b)<size:return b
    b=enc(k.replace(' ',''))
    if len(b)<size:return b
    if ' ' in k:                             # 성명: 네 자 넘는 쪽만 네 칸으로 좁힘
        b=b''.join(font.cond(x,4) if len(x)>4 else enc(x) for x in k.split(' '))
        if len(b)<size:return b
    slot.n.append((k,(size-1)//2));return font.cond(k,(size-1)//2)
slot.n=[]
def build(log=print,extra=()):
    d=bytearray(fs.E);B=0x100000;f=lambda a:a-B+0x80
    r=lambda a:struct.unpack_from('<I',d,f(a))[0];w=lambda a,v:struct.pack_into('<I',d,f(a),v&0xffffffff)
    jal=lambda t:0x0c000000|t>>2;J=lambda t:0x08000000|t>>2
    def patch(a,old,new):assert r(a)==old,(hex(a),hex(r(a)),hex(old));w(a,new)
    ptr,code,uses=refs5.get();RT=elfstr.rows();rd={}
    for k,n,s,L,a0,a1,v in ruby5.rows():
        if L>=4 and k[0]>0:
            for a,sz,nm in v:rd[a]=(min(sz,L+3),nm)
    seg=bytearray();pool={};inp=mv=0;bad=[];left=[];nameof={r[0]:r[3] for r in RT}
    for va,n,cap,t in RT:
        if va==0x59e080:continue               # 메모리 카드 아이콘 제목: PS2 본체 글꼴로 나오므로 원문 그대로
        if any(a<=va<b for a,b in SKIP) or va in rd:continue
        k=look(t)
        if k is None:
            if re.search('[ぁ-んァ-ヶ一-龠]',t):left.append((hex(va),t))
            continue
        if k in('@','-'):continue
        if 0x55ccd0<=va<0x55ccd0+860*0xb0:cap=16
        b=ktext.body({'tag':{},'jp':t,'id':'ELF:'+t[:20]},k,{});o=f(va);P=ptr.get(va,[]);C=code.get(va,[])
        if len(b)<=cap:d[o:o+max(cap,n)]=b.ljust(max(cap,n),b'\0');inp+=1;continue
        if (P or C) and va not in(0x55ccd0,0x590370,0x591e50):   # 셋은 표의 첫 항목(코드가 여기서 간격을 더해 씀)
            if any(len(uses[a])>1 for a,_ in C):
                bad.append((hex(va),t,k,'lui 공유'))
            else:
                # 저장 파일이 글 주소를 그대로 담으므로 한 번 준 자리는 바꾸지 않는다(trans/pool.json)
                key='%x'%va;o,z=POOL.get(key,(0,0))
                if len(b)>=z:
                    o,z=max([a+n for a,n in POOL.values()]+[0]),(len(b)+8)//8*8;POOL[key]=[o,z]
                assert o+z<=SEGMAX,'문자열 구역 부족'
                if len(seg)<o+z:seg+=bytes(o+z-len(seg))
                seg[o:o+z]=b.ljust(z,b'\0');mv+=1;q=SEG+o
                for a in P:w(a,q)
                for a,c in C:w(a,r(a)&0xffff0000|(q+0x8000)>>16);w(c,r(c)&0xffff0000|q&0xffff)
                continue
        if '%' in t or '\\n' in k:bad.append((hex(va),t,k,'넣지 못함'));continue
        b=slot(k,cap+1);d[o:o+max(cap,n)]=b.ljust(max(cap,n),b'\0');inp+=1
    T5=[l.rstrip('\n').split('=') for l in open(W+'/trans/tab5.txt',encoding='utf8')];A5=elfstr.tab5()
    for (a,t),(j,k) in zip(A5,T5):
        assert t==j,(hex(a),t,j);o=f(a);d[o:o+9]=slot(k,9).ljust(9,b'\0');d[o+9:o+19]=enc(k.replace(' ','')[:4]).ljust(10,b'\0')
    for a,(sz,nm) in rd.items():              # 읽는 법 칸: 한글 이름(가나다 정렬용)
        k=(look(nameof[nm]) or '').replace(' ','').replace('\\n','');b=enc(k[:(sz-1)//2]);d[f(a):f(a)+sz]=b.ljust(sz,b'\0')
    log('문자열 제자리 %d, 옮김 %d(%d B), 확인 %d, 미번역 %d'%(inp,mv,len(seg),len(bad),len(left)))
    json.dump(POOL,open(PJ,'w'),indent=0);build.bad=bad;build.left=left
    assert len(seg)<=SEGMAX,'문자열 구역 부족';seg=seg.ljust(SEGMAX,b'\0')
    cb=SEG+SEGMAX;c,l=hook.build(enc,ktext.PAIRS,cb,ktext.NNAME);seg+=c;seg+=bytes(-len(seg)%16)
    patch(0x2fc170,J(0x34d7b0),J(l['h_msg']))
    patch(0x232328,jal(0x3432f0),jal(l['h_ev']))
    assert r(0x232ef8)>>16==0x1040;w(0x232ef8,0x10000000|r(0x232ef8)&0xffff)      # 반각을 전각으로 바꾸지 않음
    for a in(0x345f9c,0x34dbf4,0x472ed4,0x472fdc,0x473114):patch(a,jal(0x345f20),jal(l['h_pf']))
    w(0x3057b0,J(l['h_nm']));w(0x3057b4,0)
    for a in(0x2324c0,0x232958,0x232a9c,0x2fcfe0,0x2fd414):patch(a,jal(0x3057b0),jal(l['h_full']))
    w(0x472d00,J(l['h_draw']));w(0x472d04,0)
    # 읽는 법: 한글이면 화면에는 비우고 정렬에만 씀(글자 순서 비교도 큰 끝 순서로)
    w(0x34dd70,J(l['h_ruby']));w(0x34dd74,0)
    for a in(0x2a9864,0x2a9870):patch(a,jal(0x34dd70),jal(l['h_srb']))
    for a in(0x2a9ddc,0x2a9de8):patch(a,jal(0x27ee20),jal(l['h_sct']))
    patch(0x2a9798,0x00031a00,0x00021200)
    patch(0x2d6200,0x0000502d,0x240a0001)     # 주인공 선택: 이름을 20화소 글꼴로
    # 이름 입력창: 왼쪽 칸 46개를 초성×중성 묶음으로, 오른쪽은 완성형 글자(한자 색인표를 그대로 씀)
    G=[]
    for i,c in enumerate('ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'):
        for x,y in ((0,8),(8,13),(13,21)) if c in 'ㄱㄴㄷㄹㅂㅅㅇㅎ' else ((0,8),(8,21)):
            L=[k for k,h in enumerate(font.HANGUL) if (ord(h)-0xac00)//588==i and x<=(ord(h)-0xac00)//28%21<y];G.append(L)
            assert L and L[-1]-L[0]==len(L)-1
    assert len(G)==46 and sum(map(len,G))==2350
    for k,L in enumerate(G):struct.pack_into('<H',d,f(0x5363c0)+2*k,L[-1]+1)
    q=0x5bba20;n=0
    for k in range(50):
        if d[f(q)+2*k:f(q)+2*k+2]!=b'\x81\x40':d[f(q)+2*k:f(q)+2*k+2]=enc(font.HANGUL[G[n][0]]);n+=1
    assert n==46,n
    for k in range(46):d[f(struct.unpack_from('<I',d,f(0x652180)+4*k)[0])]=0
    q=0x532390+2*(font.NC-font.NK)                # 한자 표는 읽기 문제 한자만 보임
    for a in(0x4fd9d0,0x4fe4a8):v=r(a);assert v&0xffff==0x2390,hex(v);w(a,v&0xffff0000|q&0xffff)
    patch(0x500d80,0x27bdff60,J(l['h_run']));w(0x500d84,0)
    patch(0x4fff40,0x27bdfd60,J(l['h_fld']));w(0x4fff44,0)      # 읽는 법 칸은 없앰
    for a,t in((0x5471f8,'신'),(0x547200,'무장')):d[f(a):f(a)+8]=ktext.enc(t).ljust(8,b'\0')    # 새 무장 기본 읽기: 정렬용 한글
    assert r(0x4b25d8)==0x24050034;w(0x4b25d8,0x24050040)   # 확인 창 '예'(1자)를 가운데로
    # 평정까지 '남은 n일': 원문보다 한 자 길어 시작점을 8픽셀 왼쪽으로
    for a in (0x4d6f38,0x4d7114,0x4d7228,0x4d7398,0x4d75a8):
        assert r(a)&0xfc1fffff==0x24050008;w(a,r(a)-8)
    assert r(0x4e9f80)==0x00002825 or r(0x4e9f80)==0x0000282d,hex(r(0x4e9f80));w(0x4e9f80,0x2405fffe);assert r(0x4e9f88)==0x24060004;w(0x4e9f88,0x24060002)   # 열전: 글자 사이 -2, 줄 사이 2 -> 13줄
    for a in(0x543c30,0x5443d0,0x5443e0,0x5443f0,0x544400,0x544410,0x544420):   # 읽는 법 줄(%s〈원문〉, %s〈원문〉 따위): 비움
        assert d[f(a):f(a)+2]==b'%s';d[f(a):f(a)+2]=b'\0\0'
    # 화자 이름표: 글자 칸 8개에 2바이트씩 나누던 것을 한 번에(길면 좁혀서) 그림
    assert r(0x2fce14)==jal(0x3432f0)
    R=dict(zero=0,at=1,v0=2,v1=3,a0=4,a1=5,a2=6,a3=7,s3=19,s5=21,s6=22,sp=29,ra=31)
    I=lambda op,rs,rt,im:op<<26|R[rs]<<21|R[rt]<<16|im&0xffff
    mv=lambda d_,s_:R[s_]<<21|R[d_]<<11|0x25
    L=[jal(0x3432f0),mv('a0','s5'),0x10400000|R['v0']<<21,0,jal(l['h_lab']),0,I(15,'zero','v0',0x59),I(35,'v0','a1',0x18d0),I(35,'v0','a2',0x18d4),jal(0x4735e0),I(35,'s6','a0',0x208),
       I(37,'s6','a1',0x232),jal(0x473770),I(35,'s6','a0',0x208),I(35,'s6','a0',0x208),mv('a1','zero'),jal(l['h_draw']),mv('a2','s5')]
    a=0x2fce14
    for i,x in enumerate(L):
        if x==0x10400000|R['v0']<<21:x=0x10400000|(0x2fceec-(a+4*i)-4)>>2
        w(a+4*i,x)
    a+=4*len(L)
    while a<0x2fcef0:w(a,0);a+=4
    w(0x2fceec,0xdfbf0080)                    # ld ra,0x80(sp)
    # 대사 묶음 칸 넓히기
    # 주인공 선택 단추: 두 줄이 붙지 않게
    for x,o,n in((0x2d5650,8,6),(0x2d56c4,8,6),(0x2d5734,0x1c,0x20),(0x2d57f8,0x1c,0x20)):patch(x,0x24460000|o,0x24460000|n)
    for x,o,n in((0x2d5900,8,6),(0x2d5920,8,6),(0x2d5910,0x1c,0x20),(0x2d5930,0x1c,0x20)):patch(x,0x26260000|o,0x26260000|n)
    # 금액 표식(%m)이 직접 쓰는 단위 글자
    for x,j,k in((0x651f38,'〈원문〉','관'),(0x651f3c,'〈원문〉','문'),(0x651f40,'〈원문〉','억'),(0x651f44,'〈원문〉','만'),(0x651f48,'〈원문〉','만')):
        patch(x,int.from_bytes(j.encode('cp932'),'big'),int.from_bytes(enc(k),'big'))
    # 이름표 폭: 반 칸 단위로(원래는 길이를 2로 나눠 홀수 칸이 잘림)
    patch(0x4f4b30,0x00021842,0x00401825);patch(0x4f4b34,0x2c610007,0x2c61000d);patch(0x4f4b40,0x24030006,0x2403000c);patch(0x4f4b50,0x000210c0,0x00021080)
    patch(0x4fc62c,0x00021842,0x00401825);patch(0x4fc638,0x00021080,0x00021040)
    patch(0x471c24,jal(0x470bd0),jal(l['h_hw']))      # 크게 그린 반각 글자 옆의 점선 없앰
    patch(0x34c0a8,jal(0x12a7f0),jal(l['h_cpy']));patch(0x34d97c,jal(0x100940),jal(l['h_alc']))
    bss=(len(seg)+63)&~63;main=SEG+bss
    patch(0x318590,jal(0x343e40),jal(0x343e40));w(0x31858c,0x3c060000|MAINBUF>>16);w(0x318584,0x34c60000|MAINBUF&0xffff)
    # a2 = MAINBUF 는 ori 앞에 lui 가 와야 하므로 순서를 바꿔 쓴다
    w(0x318574,0x3c060000|MAINBUF>>16);w(0x318578,0x34c60000|MAINBUF&0xffff)
    w(0x318580,0x3c050000|main>>16);w(0x318584,0x34a50000|main&0xffff);w(0x31858c,0);w(0x318594,0)
    # 글꼴 코드표(1수준 한자 자리는 그대로 연속), 반각 코드표
    F,P=font.files()
    for a,v in P:struct.pack_into('<H',d,f(a),v)
    for a,v in extra:struct.pack_into('<I',d,f(a),v)
    end=main+MAINBUF;heap=(end+0xfff)&~0xfff;hi=(heap+0x8000)>>16;lo=heap&0xffff
    for a,b in((0x100120,0x100128),(0x1001d0,0x1001d8),(0x1005d4-4,0x1005d4),(0x100618,0x10062c)):
        while r(a)>>26!=15 or r(a)&0xffff!=0x8b:a-=4
        assert r(b)&0xffff==0x7700,hex(r(b))
        if a==0x100120:continue                 # BSS 지우기 끝은 그대로
        w(a,r(a)&0xffff0000|hi);w(b,r(b)&0xffff0000|lo)
    patch(0x51d034,SEG,heap)                  # sbrk 시작값
    off=len(d);off=(off+127)&~127
    d+=bytes(off-len(d))+seg
    ph=struct.unpack_from('<I',d,0x1c)[0];n=struct.unpack_from('<H',d,0x2c)[0]
    log('프로그램 머리',n,'추가 구역 %x~%x, 힙 %x'%(SEG,SEG+len(seg),heap))
    for i in range(n):
        t,o,va,_,fz,mz,fl,al=struct.unpack_from('<8I',d,ph+32*i)
        if t==1 and fz==0:struct.pack_into('<8I',d,ph+32*i,1,off,SEG,SEG,len(seg),heap-SEG,7,0x80);break
    else:raise SystemExit('쓸 프로그램 머리 없음')
    build.sym=l;return d,F
if __name__=='__main__':
    import build_msg,build_ev
    if 'all' in sys.argv:build_msg.build();build_ev.build()
    d,F=build();print('좁힌 글자',len(font.CUS),'태그 오류',ktext.ERR[:5],'2350 밖',ktext.BAD,'없는 글자',font.MISS)
    for x in build.bad:print(*x,end=' ; ')
    print()
    for x in build.left:print(*x,end=' ; ')
