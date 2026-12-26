"""게임 힙 상태: python tools/heap.py → 전체/사용/가장 큰 빈 자리"""
import sys,os,struct;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import pine
def go(v=0):
    p=pine.P();m=struct.unpack('<8I',p.read(0x653160,32)[:32]);print('관리자',[hex(x) for x in m])
    M=pine.mem();W=lambda a:struct.unpack_from('<4I',M,a-0x100000)
    a=m[4];a0=a;n=0;use=0;big=0;tot=0;lo=hi=a
    while n<20000:
        q=W(a);pr,nx,sz,fr=q;n+=1;lo=min(lo,a);hi=max(hi,a)
        if fr<0x80000000:big=max(big,fr*16);tot+=fr*16
        use+=sz*16
        if v:print(hex(a),hex(nx),hex(sz*16),hex(fr*16))
        a=nx
        if a==a0 or not 0x100000<=a<0x2000000:break
    print('덩어리',n,'사용',hex(use),'빈칸',hex(tot),'최대 빈칸',hex(big),'범위',hex(lo),hex(hi),'끝',hex(a))
if __name__=='__main__':go(len(sys.argv)>1)
