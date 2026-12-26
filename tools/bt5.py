"""호출 자취: 훅(0x234d2c) 위쪽으로 쌓인 되돌이 주소"""
import sys,struct;sys.path[:0]=['tools'];import pine,fs
E=fs.E;p=pine.P();W=lambda a:struct.unpack_from('<I',E,a-0x100000+0x80)[0]
lo,hi=0x1e00000,0x2000000
m=b''.join(p.read(a,0x8000)[:0x8000] for a in range(lo,hi,0x8000))
i=-1;c=[]
while 1:
    i=m.find(struct.pack('<I',0x234d2c),i+1)
    if i<0:break
    if i%4==0:c.append(i)
print([hex(lo+x) for x in c])
def isra(v):
    if not(0x100008<=v<0x510000 and v%4==0):return 0
    w=W(v-8);return w>>26==3 or(w>>26==0 and w&0x3f==9)
if c:
    b=c[-1]
    for o in range(b,max(0,b-0x1800),-4):
        v,=struct.unpack_from('<I',m,o)
        if isra(v):print(hex(lo+o),hex(v),'<-',hex((W(v-8)&0x3ffffff)<<2) if W(v-8)>>26==3 else 'jalr')
