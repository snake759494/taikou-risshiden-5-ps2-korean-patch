"""여러 파일의 서로 다른 그림을 이어 목록으로: imgs2.py 출력%d 칸폭 열수 장당개수 파일[:a-b] ..."""
import sys;sys.path[:0]=['tools']
from imgs import *
I=index();L=[];S=set();out,tw,co,n=sys.argv[1],*map(int,sys.argv[2:5])
for a in sys.argv[5:]:
    f,_,r=a.partition(':');f=int(f);R=I[f];lo,hi=(map(int,r.split('-')) if r else (0,len(R)-1))
    for k in range(lo,min(hi+1,len(R))):
        if R[k][5] in S:continue
        S.add(R[k][5]);L.append((f,k))
for i in range(0,len(L),n):print(i//n,sheet([('%d:%d'%x,pic(x[0],I[x[0]][x[1]])) for x in L[i:i+n]],out%(i//n),tw,co))
