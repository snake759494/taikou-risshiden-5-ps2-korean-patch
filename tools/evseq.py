"""구간을 차례로 재생하고 마지막은 한 쪽씩: python tools/evseq.py 상태칸 이름 블록:구간 ..."""
import sys;sys.path[:0]=['tools'];import ev5
ev5.load(sys.argv[1]);D=int(__import__('os').environ.get('DUEL','0'))
if D:ev5.duel(D)
L=[x.split(':') for x in sys.argv[3:]]
for k,j in L[:-1]:print(k,j,ev5.play(int(k,16),int(j),60))
print(ev5.steps(int(L[-1][0],16),int(L[-1][1]),6,sys.argv[2]))
