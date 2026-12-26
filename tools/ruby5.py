"""ELF 고정 표의 읽는 법(반각 가나) 칸 찾기: rows()=[(읽기 주소, 칸 크기, 이름 주소)]"""
import re,os,sys,bisect
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H]
import elfstr
from collections import defaultdict
D=elfstr.D;B=0x100000
SKIP=[(0x5864c0,0x587a48),(0x5bb350,0x5bbb98),(0x5a0a00,0x5a0c00)]
def rows():
    R={r[0]:r for r in elfstr.rows()};K=sorted(R);G=defaultdict(list)
    for m in re.finditer(rb'(?<![\x80-\xff])[\xa6-\xdf][\xa1-\xdf \x2d]*(?=\0)',D[0x556000-B:0x59e000-B]):
        a=m.start()+0x556000
        if any(x<=a<y for x,y in SKIP) or len(m[0])<1:continue
        e=a+len(m[0]);q=e
        while D[q-B]==0:q+=1
        i=bisect.bisect_right(K,a)-1;c=[]
        if i>=0 and a-K[i]<=17:c.append(K[i])
        elif i+1<len(K) and K[i+1]-a<=14:c.append(K[i+1])
        if not c:continue
        n=c[0];st='P' if 0x55ccd0<=a<0x55ccd0+860*0xb0 else a>>12 if 0x581000<=a<0x586000 else a>>11
        G[a-n,st].append((a,q-a,n,len(m[0])))
    out=[]
    for k,v in sorted(G.items(),key=lambda x:x[1][0][0]):
        s=min(x[1] for x in v);L=max(x[3] for x in v);out.append((k,len(v),s,L,hex(v[0][0]),hex(v[-1][0]),[(x[0],min(s,17),x[2]) for x in v]))
    return out
if __name__=='__main__':
    for k,n,s,L,a,b,v in rows():print(k,n,'칸',s,'최장',L,a,b)
