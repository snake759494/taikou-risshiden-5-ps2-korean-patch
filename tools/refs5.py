"""ELF 문자열 참조: ptr={주소:[포인터 위치]}, code={주소:[(lui,addiu)]}, uses={lui:[쓰는 명령]}"""
import struct,os,pickle,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
import da
B=0x100000;T0=0x537000;LO=0x543000;HI=0x652280
def get():
    p=H+'/../ref/refs5.pkl'
    if os.path.exists(p):return pickle.load(open(p,'rb'))
    I=[int(x) for x in da.WD];ptr={};code={};uses={};N=len(I);C=(T0-B)//4
    for i in range((0x518000-B)//4,N):
        v=I[i]
        if LO<=v<HI:ptr.setdefault(v,[]).append(B+4*i)
    for i in range(C):
        w=I[i]
        if w>>26!=15 or not 0x54<=(w&0xffff)<=0x66:continue
        rt=w>>16&31;hi=(w&0xffff)<<16
        for j in range(i+1,min(i+80,C)):
            x=I[j];op=x>>26;rs=x>>21&31;r2=x>>16&31;rd=x>>11&31
            if rs==rt and op in(9,25,0x1e,0x1f,0x20,0x21,0x23,0x24,0x25,0x27,0x28,0x29,0x2b,0x37,0x3f,0x31,0x39):
                im=x&0xffff;im-=0x10000 if im&0x8000 else 0;uses.setdefault(B+4*i,[]).append(B+4*j)
                if op in(9,25):code.setdefault(hi+im,[]).append((B+4*i,B+4*j))
            if (op in(8,9,10,11,12,13,14,15,24,25,0x1e,0x20,0x21,0x23,0x24,0x25,0x27,0x37) and r2==rt) or (op==0 and rd==rt and x&0x3f!=8):break
    r=(ptr,code,uses);pickle.dump(r,open(p,'wb'));return r
