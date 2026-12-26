"""16:9 패치 코드 생성 + 실시간 적용.  TR5B=n python tools/wide.py on|off|gen
한 프레임의 그리기 목록이 다 만들어진 자리(0x478f3c)에 끼어든다. 목록은 장면(배경·지도·말) → 화면 전체 덮개(sprite) →
창·글자·인물 순서다. 덮개 뒤의 도형만 가운데 기준 가로 3/4로 줄이고 가장자리에 붙은 것은 가장자리에 맞춘다.
16:9로 늘이면 배경은 화면을 채우고 창·글자·인물은 원래 비율이 된다."""
import sys,os,struct,re;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
from keystone import Ks,KS_ARCH_MIPS,KS_MODE_MIPS64,KS_MODE_LITTLE_ENDIAN
SITE=0x478f3c;ORG=0x0c043c28;C=0xC0000;RING=0xC0800;X=[]
SRC=f""".set noreorder
.set noat
 lw $t0,-0x5670($gp)
 sll $t1,$t0,2
 addu $t1,$t1,$t0
 sll $t1,$t1,17
 move $at,$0
 lui $t0,0x77
 addiu $t0,$t0,-0xca0
 addu $t0,$t0,$t1
dma: lw $t1,0($t0)
 andi $t2,$t1,0xffff
 srl $t3,$t1,28
 andi $t3,$t3,7
 addiu $a1,$zero,1
 beq $t3,$a1,cnt
 sll $t2,$t2,4
 addiu $a1,$zero,3
 beq $t3,$a1,dma
 addiu $t0,$t0,16
 addiu $a1,$zero,5
 beq $t3,$a1,dma
 addiu $a1,$zero,4
 beq $t3,$a1,refs
 nop
 j 0x10f0a0
 move $a0,$zero
refs: beqz $at,dma
 lw $a2,-12($t0)
 addiu $a1,$zero,32
 bne $t2,$a1,dma
 lw $a3,24($a2)
 addiu $a1,$zero,0x40
 bne $a3,$a1,dma
 lui $a3,{RING>>16}
 lw $t5,{(RING&0xffff)-16}($a3)
 addiu $t5,$t5,32
 andi $t5,$t5,0x7e0
 sw $t5,{(RING&0xffff)-16}($a3)
 ori $a3,$a3,{RING&0xffff}
 addu $a3,$a3,$t5
 ld $t2,0($a2)
 ld $t3,8($a2)
 sd $t2,0($a3)
 sd $t3,8($a3)
 ld $t2,16($a2)
 ld $t3,24($a2)
 sd $t3,24($a3)
 dsll32 $t4,$t2,21
 dsrl32 $t4,$t4,21
 dsll32 $t5,$t2,5
 dsrl32 $t5,$t5,21
 bnez $t4,sc
 addiu $a1,$zero,639
 sltu $a1,$t5,$a1
 beqz $a1,sd
 nop
sc: sll $a1,$t4,1
 addu $t4,$t4,$a1
 addiu $t4,$t4,320
 srl $t4,$t4,2
 sll $a1,$t5,1
 addu $t5,$t5,$a1
 addiu $t5,$t5,322
 srl $t5,$t5,2
 sll $t5,$t5,16
 or $t4,$t4,$t5
 dsrl32 $t2,$t2,0
 dsll32 $t2,$t2,0
 or $t2,$t2,$t4
sd: sd $t2,16($a3)
 b dma
 sw $a3,-12($t0)
# 개인전의 3D 인물: VU 0번지에 올리는 투영 행렬(8쿼드워드)의 화면 가로 배율을 3/4로
vp: beqz $at,dma
 lui $a1,0x44c0
 b dma
 sw $a1,64($a2)
cnt: lw $a3,12($t0)
 addiu $a2,$t0,16
 addu $t0,$a2,$t2
 lui $a1,0x6c08
 beq $a3,$a1,vp
 srl $a3,$a3,24
 addiu $a1,$zero,0x50
 bne $a3,$a1,dma
 nop
gif: sltu $a1,$a2,$t0
 beqz $a1,dma
 lw $t1,0($a2)
 lw $t3,4($a2)
 andi $t1,$t1,0x7fff
 srl $t3,$t3,26
 andi $t3,$t3,3
 bnez $t3,gn
 lw $t4,8($a2)
 addiu $a1,$zero,14
 bne $t4,$a1,dma
 addiu $a2,$a2,16
 sll $t1,$t1,4
 addu $t9,$a2,$t1
grp: sltu $a1,$a2,$t9
 beqz $a1,gif
 move $a0,$a2
 ori $t6,$zero,0xffff
 move $t7,$zero
 b s1
 lbu $t2,8($a0)
s0: beqz $t2,ge
s1: addiu $a1,$zero,4
 beq $t2,$a1,xy
 addiu $a1,$zero,5
 beq $t2,$a1,xy
 addiu $a1,$zero,13
 beq $t2,$a1,xy
 addiu $a1,$zero,12
 bne $t2,$a1,s2
 nop
xy: lhu $t3,0($a0)
 slt $a1,$t3,$t6
 beqz $a1,x1
 slt $a1,$t7,$t3
 move $t6,$t3
x1: beqz $a1,s2
 nop
 move $t7,$t3
s2: addiu $a0,$a0,16
 sltu $a1,$a0,$t9
 bnez $a1,s0
 lbu $t2,8($a0)
ge: ori $a1,$zero,{1728*16+16}
 slt $a1,$a1,$t6
 bnez $a1,ap
 ori $a1,$zero,{2368*16-16}
 slt $a1,$t7,$a1
 beqz $a1,nx
 nop
ap: lbu $t2,8($a2)
 addiu $a1,$zero,4
 beq $t2,$a1,sx
 addiu $a1,$zero,5
 beq $t2,$a1,sx
 addiu $a1,$zero,13
 beq $t2,$a1,sx
 addiu $a1,$zero,12
 bne $t2,$a1,an
 nop
sx: lhu $t3,0($a2)
 sll $a1,$t3,1
 addu $t3,$t3,$a1
 ori $a1,$zero,0x8000
 addu $t3,$t3,$a1
 srl $t3,$t3,2
 sh $t3,0($a2)
an: addiu $a2,$a2,16
 sltu $a1,$a2,$a0
 bnez $a1,ap
 nop
nx: b grp
 move $a2,$a0
gn: addiu $a1,$zero,1
 beq $t3,$a1,rl
 sll $t1,$t1,4
 addiu $a2,$a2,16
 b gif
 addu $a2,$a2,$t1
rl: srl $t1,$t1,4
 lw $v0,4($a2)
 srl $v0,$v0,28
 bnez $v0,r1
 nop
 addiu $v0,$zero,16
r1: ld $v1,8($a2)
 addiu $a2,$a2,16
 mult $t1,$v0
 mflo $a0
 addiu $a0,$a0,1
 srl $a0,$a0,1
 sll $a0,$a0,4
 addu $a0,$a0,$a2
 sltu $a1,$t0,$a0
 bnez $a1,dma
 nop
rg: beqz $t1,re
 addiu $t1,$t1,-1
 ori $t6,$zero,0xffff
 move $t7,$zero
 move $t4,$v1
 move $t5,$v0
 move $t8,$a2
p1: andi $a1,$t4,0xe
 xori $a1,$a1,4
 andi $t2,$t4,0xe
 xori $t2,$t2,12
 beqz $a1,q1
 dsrl $t4,$t4,4
 bnez $t2,q2
 nop
q1: lhu $t3,0($t8)
 slt $a1,$t3,$t6
 beqz $a1,q3
 slt $a1,$t7,$t3
 move $t6,$t3
q3: beqz $a1,q2
 nop
 move $t7,$t3
q2: addiu $t5,$t5,-1
 bnez $t5,p1
 addiu $t8,$t8,8
# t6=왼쪽 t7=오른쪽 v0=레지스터 수 t8=도형 끝.  at: 0=장면 층(그대로 화면 폭에 맞춤) 2=창 층(비율 유지)
 addiu $a1,$zero,12
 move $t4,$zero
 bne $v0,$a1,c0
 lhu $t5,-14($t8)
 lhu $t4,-62($t8)
 subu $t4,$t5,$t4
c0: ori $a1,$zero,0x6c10
 slt $a1,$a1,$t6
 bnez $a1,nf
 ori $a1,$zero,0x93f0
 slt $a1,$t7,$a1
 bnez $a1,nf
 addiu $a1,$zero,4
 bne $v0,$a1,c1
 nop
 b skip
 addiu $at,$zero,2
c1: b skip
 nop
nf: beqz $at,skip
 nop
 b sh
 nop
skip: b rg
 move $a2,$t8
# 미니게임 기록칸(왼쪽 아래 y=366)의 '일이삼사…'와 표시 칸은 배경 틀에 맞춰 그대로
sh: beqz $t4,s3
 subu $t5,$t5,$t4
 ori $a1,$zero,0x88e0
 bne $t5,$a1,s3
 ori $a1,$zero,0x7c00
 slt $a1,$t7,$a1
 bnez $a1,skip
 nop
s3: ori $a3,$zero,0x8000
 ori $t8,$zero,0x9400
 move $t9,$t8
 bne $t7,$t8,e1
 subu $a1,$t7,$t6
 slti $a1,$a1,0x101
 bnez $a1,e0
 slti $a1,$t4,0x3c0
 bnez $a1,p2
 ori $a1,$zero,0x8c00
 beq $t6,$a1,p2
 nop
 b p2
 ori $a3,$zero,0x9400
e0: b p2
 ori $t8,$zero,0xffff
e1: ori $a1,$zero,0x91c0
 bne $t7,$a1,e2
 addiu $a1,$zero,0x240
 bne $t4,$a1,e2
 nop
 ori $t8,$zero,0x91c0
 b p2
 ori $t9,$zero,0x9250
# 달력 부채의 회전판(중심 x=602)과 16x16 시각 표시는 부채와 함께 오른쪽으로
e2: addiu $a1,$zero,12
 bne $v0,$a1,e3
 ori $a1,$zero,0x7700
 slt $a1,$a1,$t5
 bnez $a1,e3
 ori $a1,$zero,0x8f00
 slt $a1,$t6,$a1
 bnez $a1,e3
 addu $t2,$t6,$t7
 lui $a1,1
 ori $a1,$a1,0x2320
 subu $t2,$t2,$a1
 sltiu $a1,$t2,65
 bnez $a1,e4
 subu $t2,$t7,$t6
 addiu $a1,$zero,0x100
 bne $t2,$a1,e3
 nop
 bne $t4,$a1,e3
 nop
e4: b p2
 ori $a3,$zero,0x9400
e3: ori $a1,$zero,0x6c00
 bne $t6,$a1,p2
 slti $a1,$t4,0x780
 bnez $a1,p2
 nop
 ori $a3,$zero,0x6c00
p2: move $t4,$v1
 move $t5,$v0
 addiu $t6,$zero,-1
p3: andi $t2,$t4,15
 dsrl $t4,$t4,4
 addiu $a1,$zero,3
 beq $t2,$a1,uv
 andi $t2,$t2,14
 addiu $a1,$zero,4
 beq $t2,$a1,u1
 addiu $a1,$zero,12
 beq $t2,$a1,u1
 nop
 b u2
 nop
# 확대 해상도에서 옆 그림이 번지지 않게 오른쪽 그림 좌표를 1픽셀 안쪽으로
uv: lhu $t3,0($a2)
 bltz $t6,v1
 addiu $a1,$t6,32
 slt $a1,$a1,$t3
 beqz $a1,u2
 addiu $t3,$t3,-16
 b u2
 sh $t3,0($a2)
v1: b u2
 move $t6,$t3
u1: lhu $t3,0($a2)
 ori $a1,$zero,0x6c00
 beq $t3,$a1,u2
 nop
 beq $t3,$t8,u3
 sll $a1,$t3,1
 addu $t3,$t3,$a1
 addu $t3,$t3,$a3
 srl $t3,$t3,2
 b u2
 sh $t3,0($a2)
u3: sh $t9,0($a2)
u2: addiu $t5,$t5,-1
 bnez $t5,p3
 addiu $a2,$a2,8
 b rg
 nop
re: b gif
 move $a2,$a0
"""
def code():
    R='zero at v0 v1 a0 a1 a2 a3 t0 t1 t2 t3 t4 t5 t6 t7 s0 s1 s2 s3 s4 s5 s6 s7 t8 t9 k0 k1 gp sp fp ra'.split()
    ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS64|KS_MODE_LITTLE_ENDIAN)
    b=bytes(ks.asm(re.sub(r'\$([a-z]\w)',lambda m:'$%d'%R.index(m[1]) if m[1]!='ze' else m[0],re.sub(r'#.*','',SRC).replace('$zero','$0')),C)[0]);assert len(b)<=RING-16-C,len(b);return b
def words():
    b=code();return [(C+i,struct.unpack_from('<I',b,i)[0]) for i in range(0,len(b),4)]+[(a,n) for a,_,n in X]+[(SITE,0x0C000000|C>>2)]
def sw(on,p):
    import time;w=lambda a,v:p.write(a,struct.pack('<I',v));w(SITE,ORG)
    for a,o,_ in X:w(a,o)
    if on:
        time.sleep(.2)
        for a,v in words():w(a,v)
if __name__=='__main__':
    c=sys.argv[1]
    if c=='gen':print(len(code()));sys.exit()
    import pine;sw(c=='on',pine.P());print(c,len(words()))
