"""전체 빌드: python tools/build.py -> ../Taikou Risshiden V (Korean) (Koei the Best).iso"""
import os,sys,struct,shutil,time
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];W=os.path.abspath(H+'/..')
import iso,fs,font,ktext,build_msg,build_ev,build_scen,build_elf
SRC=os.path.abspath(iso.SRC);DST=SRC.replace('(Japan)','(Korean)')
FREE=344775;FEND=FREE+849117313//2048          # DUMMY.TR5 자리(빈 자료)를 확장 공간으로
def main(only=()):
    t0=time.time();T=lambda s:print('[%s %.0f초]'%(s,time.time()-t0),flush=True)
    F={}
    build_msg.build();T('대사');F.update(build_ev.build());T('이벤트');F.update(build_scen.build())
    if os.path.exists(H+'/build_img.py'):
        import build_img,pickle
        P=W+'/out/img.pkl'                      # 그림은 도구가 바뀐 때만 다시
        if os.path.exists(P) and os.path.getmtime(P)>os.path.getmtime(H+'/build_img.py'):q,build_img.PATCH[:]=pickle.load(open(P,'rb'))
        else:q=build_img.build();pickle.dump((q,build_img.PATCH),open(P,'wb'))
        F.update(q);T('그림')
    q0=set(q);e,ft=build_elf.build();F.update(ft);T('실행 파일')
    if os.path.exists(H+'/build_img.py'):
        sk=eval(os.environ.get('SKIP','[]'),{'I':sorted(q0)});build_img.PATCH[:]=[p for p in build_img.PATCH if p[4] not in {fs.T[i][1] for i in sk}];build_img.patch(e)
    L={n:(l,s) for n,l,s in iso.ls()};DL=L['TAI5DATA.DAT'][0];SKIP=eval(os.environ.get('SKIP','[]'),{'I':sorted(q0)});print('뺌',len(SKIP)) if SKIP else 0;F={k:v for k,v in F.items() if k not in SKIP};put=[];free=FREE
    def alloc(n):
        nonlocal free;a=free;free+=(n+2047)//2048;assert free<=FEND,'빈 자리 부족';return a
    f=lambda a:a-0x100000+0x80;mv=0
    for i,d in sorted(F.items()):
        s,n,fl=fs.T[i]
        if (len(d)+2047)//2048<=(n+2047)//2048:put.append((DL+s,d.ljust(n,b'\0')))
        else:l=alloc(len(d));put.append((l,d));struct.pack_into('<I',e,f(fs.TAB+12*i),l-DL);mv+=1
        if len(d)!=n:struct.pack_into('<I',e,f(fs.TAB+12*i+4),len(d))
    for i in SKIP:
        s,n,fl=fs.T[i];put.append((DL+s,fs.get(i)));struct.pack_into('<2I',e,f(fs.TAB+12*i),s,n)
    rec={}
    for n,p in(('TAI5MSG.DAT',W+'/out/TAI5MSG.DAT'),):
        d=open(p,'rb').read();l,s=L[n]
        if len(d)>s:l=alloc(len(d))
        put.append((l,d));rec[n]=(l,len(d))
    l=alloc(len(e));put.append((l,bytes(e)));rec['SLPM_662.67']=(l,len(e))
    for n in('TAIKO5OP','TAIKO5ED','TAIKO5GP'):
        p=W+'/out/%s.PSS'%n
        if os.path.exists(p):
            d=open(p,'rb').read();l,s=L['MOVIE/%s.PSS'%n];assert len(d)<=s;put.append((l,d.ljust(s,b'\0')))
    if not os.path.exists(DST) or os.path.getsize(DST)!=os.path.getsize(SRC):shutil.copyfile(SRC,DST);T('원본 복사')
    with open(DST,'r+b') as g:
        c=0
        for l,d in put:
            d=d.ljust((len(d)+2047)//2048*2048,b'\0');g.seek(l*2048)
            if g.read(len(d))!=d:g.seek(l*2048);g.write(d);c+=len(d)
        g.seek(16*2048);v=g.read(2048);rl,rs=struct.unpack_from('<I',v,158)[0],struct.unpack_from('<I',v,166)[0]
        g.seek(rl*2048);d=bytearray(g.read(rs))
        for n,(l,s) in rec.items():
            i=d.find(n.encode()+b';1');assert i>0,n;i-=33
            struct.pack_into('<I',d,i+2,l);struct.pack_into('>I',d,i+6,l);struct.pack_into('<I',d,i+10,s);struct.pack_into('>I',d,i+14,s)
        g.seek(rl*2048);g.write(d)
    print('쌍',len(ktext.PAIRS),'좁힌 글자',len(font.CUS),'태그 오류',ktext.ERR[:8],'2350 밖',ktext.BAD,'없는 글자',font.MISS)
    T('이미지 (옮긴 파일 %d, 쓴 양 %d, 확장 %d 섹터)'%(mv,c,free-FREE))
if __name__=='__main__':main()
