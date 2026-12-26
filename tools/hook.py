# 추가 구역에 들어가는 코드·표: 조사/존대 처리기와 훅 (노부나가 람세기PK에서 쓴 것을 옮김)
import struct,os,sys
from keystone import *
# 표식: F2 40 존대, F2 41 평대, F2 50+2k 조사, F3.. 쌍
PART=[('은','는'),('이','가'),('을','를'),('과','와'),('으로','로'),('이나','나'),('이라','라'),('아','야'),('이여','여'),('',''),('이',''),('주군',' 님')]   # 마지막: 이름이 비어 있으면 주군
PKEY={'은':0,'이':1,'을':2,'와':3,'로':4,'이나':5,'이라':6,'아':7,'이여':8,'빈':9,'이다':10,'님':11}   # 빈: 성 뒤의 빈칸만 지운다
ASM='''
resolve:
    addiu $sp,$sp,-0x860
    sd $ra,0x810($sp)
    sd $s0,0x818($sp)
    sd $s1,0x820($sp)
    sd $s2,0x828($sp)
    sd $s3,0x830($sp)
    sd $s4,0x838($sp)
    sd $s5,0x840($sp)
    sd $s6,0x848($sp)
    sd $s7,0x850($sp)
    beqz $a0,done
    nop
    move $s0,$a0
scan:
    lbu $t0,0($s0)
    addiu $s0,$s0,1
    beqz $t0,done
    sltiu $t1,$t0,0x81
    bnez $t1,scan
    addiu $t1,$t0,-0xf2
    sltiu $t1,$t1,10
    bnez $t1,work
    sltiu $t1,$t0,0xa0
    bnez $t1,sk2
    sltiu $t1,$t0,0xe0
    bnez $t1,work
    nop
sk2:
    lbu $t1,0($s0)
    beqz $t1,done
    nop
    addiu $s0,$s0,1
    b scan
    nop
work:
    move $s0,$a0
    move $a2,$zero
    move $a3,$zero
    move $s1,$sp
    addiu $s2,$sp,0x7f0
    move $s3,$zero
    move $s4,$zero
    move $s5,$a0
    move $s6,$zero
    move $s7,$zero
loop:
    sltu $t1,$s1,$s2
    beqz $t1,finish
    nop
    lbu $t0,0($s0)
    beqz $t0,pop
    addiu $s0,$s0,1
    addiu $t1,$zero,0x1b
    beq $t0,$t1,esc
    addiu $t1,$zero,0x25
    beq $t0,$t1,pct
    sltiu $t1,$t0,0x80
    bnez $t1,ascii
    sltiu $t1,$t0,0xa0
    bnez $t1,two
    sltiu $t1,$t0,0xe0
    bnez $t1,pack
    addiu $t1,$t0,-0xf2
    beqz $t1,mark
    sltiu $t2,$t1,10
    bnez $t2,pair
    nop
pop:
    beqz $s7,finish
    nop
    move $s0,$s7
    b loop
    move $s7,$zero
two:
    lbu $t3,0($s0)
    beqz $t3,finish
    nop
    addiu $s0,$s0,1
    move $a1,$s1
    sb $t0,0($s1)
    sb $t3,1($s1)
    addiu $s1,$s1,2
    sll $t0,$t0,8
    or $t0,$t0,$t3
twoc:
    move $a2,$a3
    move $a3,$zero
    li $t1,0x889f
    subu $t2,$t0,$t1
    bltz $t2,loop
    nop
    addiu $a3,$zero,1
    move $s6,$t0
    srl $t1,$t0,8
    addiu $t1,$t1,-0x88
    sll $t2,$t1,7
    sll $t4,$t1,6
    addu $t2,$t2,$t4
    sll $t4,$t1,2
    subu $t2,$t2,$t4
    addu $t2,$t2,$t3
    addiu $t2,$t2,-0x9e
    sltiu $t1,$t3,0x80
    bnez $t1,nolow
    nop
    addiu $t2,$t2,-1
nolow:
    sltiu $t1,$t2,NJONG
    beqz $t1,loop
    move $s4,$zero
    la $t1,jong
    addu $t1,$t1,$t2
    lbu $s4,0($t1)
    b loop
    nop
one:
    sb $t0,0($s1)
    addiu $s1,$s1,1
    move $s4,$zero
    move $s6,$zero
    b loop
    move $a3,$zero
esc:
    sb $t0,0($s1)
    addiu $s1,$s1,1
    lbu $t0,0($s0)
    addiu $t1,$zero,0x43
    bne $t0,$t1,loop
    lbu $t1,1($s0)
    beqz $t1,finish
    lbu $t2,2($s0)
    beqz $t2,finish
    sb $t0,0($s1)
    sb $t1,1($s1)
    sb $t2,2($s1)
    addiu $s0,$s0,3
    b loop
    addiu $s1,$s1,3
pct:
    sb $t0,0($s1)
    addiu $s1,$s1,1
pctl:
    lbu $t0,0($s0)
    beqz $t0,finish
    sltiu $t1,$t0,0x80
    beqz $t1,loop
    nop
    addiu $s0,$s0,1
    sb $t0,0($s1)
    addiu $s1,$s1,1
    addiu $t1,$zero,0x6c
    beq $t0,$t1,pctl
    addiu $t1,$t0,-0x2d
    sltiu $t1,$t1,13
    bnez $t1,pctl
    ori $t1,$t0,0x20
    addiu $t1,$t1,-0x61
    sltiu $t1,$t1,26
    bnez $t1,pcts
    nop
    b loop
    nop
pcts:
    b loop
    addiu $s4,$zero,9
ascii:
asc0:
    move $a3,$zero
    sb $t0,0($s1)
    addiu $s1,$s1,1
    addiu $t1,$t0,-0x30
    sltiu $t2,$t1,10
    beqz $t2,asc2
    nop
    la $t2,digit
    addu $t2,$t2,$t1
    lbu $s4,0($t2)
    b loop
    move $s6,$zero
asc2:
    ori $t1,$t0,0x20
    addiu $t1,$t1,-0x61
    sltiu $t1,$t1,26
    beqz $t1,loop
    nop
    move $s4,$zero
    b loop
    move $s6,$zero
mark:
    lbu $t3,0($s0)
    beqz $t3,finish
    addiu $t3,$t3,-0x40
    addiu $s0,$s0,1
    sltiu $t1,$t3,2
    beqz $t1,part
    nop
    b loop
    move $s3,$t3
part:
    addiu $t3,$t3,-0x10
    sltiu $t1,$t3,12
    beqz $t1,loop
    addiu $t1,$zero,11
    beq $t3,$t1,pnim
    addiu $t1,$zero,9
    bne $s4,$t1,pnow
    nop
    sb $t0,0($s1)
    addiu $t3,$t3,0x50
    sb $t3,1($s1)
    b loop
    addiu $s1,$s1,2
pnim:
    move $t1,$sp
    beq $s1,$t1,pni2
    addiu $t2,$zero,1
    lbu $t0,-1($s1)
    addiu $t1,$zero,10
    beq $t0,$t1,pni2
    addiu $t1,$zero,0x20
    beq $t0,$t1,pni2
    nop
    move $t2,$zero
pni2:
    la $t4,ptab
    addiu $t4,$t4,176
    sll $t2,$t2,3
    move $s7,$s0
    b loop
    addu $s0,$t4,$t2
pnow:
pnow2:
    addiu $t1,$zero,1
    bne $t3,$t1,pgen
    nop
    li $t1,NA
    beq $s6,$t1,pna
    li $t1,JEO
    beq $s6,$t1,pjeo
    li $t1,NEO
    beq $s6,$t1,pneo
    nop
pgen:
    sltu $t1,$zero,$s4
    addiu $t2,$zero,4
    bne $t3,$t2,pg2
    nop
    addiu $t2,$zero,1
    bne $s4,$t2,pg2
    nop
    move $t1,$zero
pg2:
    sll $t2,$t3,4
    sll $t1,$t1,3
    addu $t2,$t2,$t1
    la $t1,ptab
    addu $t4,$t1,$t2
copy:
    lbu $t0,0($t4)
    beqz $t0,loop
    addiu $t4,$t4,1
    sb $t0,0($s1)
    addiu $s1,$s1,1
    sltu $t1,$s1,$s2
    bnez $t1,copy
    nop
    b loop
    nop
pna:
    li $t5,NAE
    b prep
    nop
pjeo:
    li $t5,JE
    b prep
    nop
pneo:
    li $t5,NE
prep:
    bnez $a2,pgen
    nop
    srl $t1,$t5,8
    sb $t1,0($a1)
    sb $t5,1($a1)
    b pgen
    addiu $s1,$a1,2
pair:
    lbu $t3,0($s0)
    beqz $t3,finish
    nop
    addiu $s0,$s0,1
    addiu $t1,$t0,-0xf3
    sll $t2,$t1,7
    sll $t4,$t1,6
    addu $t2,$t2,$t4
    sll $t4,$t1,2
    subu $t2,$t2,$t4
    addu $t2,$t2,$t3
    addiu $t2,$t2,-0x41
    sltiu $t4,$t3,0x80
    addu $t2,$t2,$t4
    sll $t2,$t2,1
    addu $t2,$t2,$s3
    sll $t2,$t2,1
    la $t1,pairs
    addu $t1,$t1,$t2
    lhu $t2,0($t1)
    la $t1,pairs
    move $s7,$s0
    b loop
    addu $s0,$t1,$t2
pack:
    move $t4,$zero
pk1:
    addu $t1,$s0,$t4
    lbu $t2,0($t1)
    addu $t1,$sp,$t4
    beqz $t2,one
    addiu $t2,$t2,-1
    sb $t2,0x801($t1)
    addiu $t4,$t4,1
    sltiu $t1,$t4,5
    bnez $t1,pk1
    nop
    addiu $t2,$t0,-0xa1
    sb $t2,0x800($sp)
    addiu $s0,$s0,5
    move $s7,$s0
    la $t8,packb
    sb $zero,8($t8)
    addiu $t9,$zero,6
pk2:
    move $t3,$zero
    move $t4,$zero
pk3:
    sll $t1,$t3,8
    subu $t1,$t1,$t3
    addu $t5,$sp,$t4
    lbu $t2,0x800($t5)
    addu $t1,$t1,$t2
    addiu $t2,$zero,2350
    divu $zero,$t1,$t2
    nop
    nop
    mflo $t2
    mfhi $t3
    sb $t2,0x800($t5)
    addiu $t4,$t4,1
    sltiu $t1,$t4,6
    bnez $t1,pk3
    nop
    addiu $t1,$t3,94
    addiu $t2,$zero,188
    divu $zero,$t1,$t2
    nop
    nop
    mflo $t2
    mfhi $t3
    addiu $t2,$t2,0x88
    addu $t5,$t8,$t9
    sb $t2,0($t5)
    sltiu $t1,$t3,0x3f
    xori $t1,$t1,1
    addu $t3,$t3,$t1
    addiu $t3,$t3,0x40
    sb $t3,1($t5)
    addiu $t9,$t9,-2
    bgez $t9,pk2
    nop
    b loop
    move $s0,$t8
finish:
    sb $zero,0($s1)
    move $t4,$sp
back:
    lbu $t0,0($t4)
    addiu $t4,$t4,1
    sb $t0,0($s5)
    addiu $s5,$s5,1
    nop
    nop
    bnez $t0,back
    nop
    b fin
    addiu $v0,$zero,1
done:
    move $v0,$zero
fin:
    ld $ra,0x810($sp)
    ld $s0,0x818($sp)
    ld $s1,0x820($sp)
    ld $s2,0x828($sp)
    ld $s3,0x830($sp)
    ld $s4,0x838($sp)
    ld $s5,0x840($sp)
    ld $s6,0x848($sp)
    ld $s7,0x850($sp)
    jr $ra
    addiu $sp,$sp,0x860
h_msg:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    jal 0x34d7b0
    nop
    sw $v0,0x4($sp)
    jal dig
    move $a0,$v0
    jal resolve
    lw $a0,0x4($sp)
    lw $v0,0x4($sp)
    ld $ra,0x10($sp)
    jr $ra
    addiu $sp,$sp,0x20
dig:
    move $t0,$a0
    beqz $a0,dg9
    move $t1,$a0
dg1:
    lbu $t2,0($t0)
    sb $t2,0($t1)
    beqz $t2,dg9
    addiu $t0,$t0,1
    addiu $t1,$t1,1
    addiu $t3,$zero,0x1b
    beq $t2,$t3,dge
    sltiu $t3,$t2,0x81
    bnez $t3,dg1
    addiu $t3,$t2,-0xa1
    sltiu $t3,$t3,0x3f
    bnez $t3,dgp
    nop
    lbu $t3,0($t0)
    sb $t3,0($t1)
    beqz $t3,dg9
    addiu $t0,$t0,1
    addiu $t1,$t1,1
    sll $t4,$t2,8
    or $t4,$t4,$t3
    ori $t5,$zero,0x8141
    bne $t4,$t5,dgn
    addiu $t5,$zero,0x2c
    sb $t5,-2($t1)
    addiu $t5,$zero,0x20
    b dg1
    sb $t5,-1($t1)
dgn:
    addiu $t4,$zero,0x82
    bne $t2,$t4,dg1
    nop
    addiu $t3,$t3,-0x4f
    sltiu $t4,$t3,10
    beqz $t4,dg1
    addiu $t3,$t3,0x30
    sb $t3,-2($t1)
    b dg1
    addiu $t1,$t1,-1
dge:
    addiu $t4,$zero,3
    b dgc
    nop
dgp:
    addiu $t4,$zero,5
dgc:
    lbu $t2,0($t0)
    sb $t2,0($t1)
    beqz $t2,dg9
    addiu $t0,$t0,1
    addiu $t4,$t4,-1
    bnez $t4,dgc
    addiu $t1,$t1,1
    b dg1
    nop
dg9:
    jr $ra
    nop
h_ev:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    jal dig
    sw $a0,0x4($sp)
    jal resolve
    lw $a0,0x4($sp)
    lw $a0,0x4($sp)
    jal 0x3432f0
    nop
    ld $ra,0x10($sp)
    jr $ra
    addiu $sp,$sp,0x20
h_pf:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    jal 0x345f20
    sw $a0,0x4($sp)
    sw $v0,0x8($sp)
    jal resolve
    lw $a0,0x4($sp)
    lw $v0,0x8($sp)
    ld $ra,0x10($sp)
    jr $ra
    addiu $sp,$sp,0x20
h_nm:
    addiu $sp,$sp,-0x30
    sd $ra,0x20($sp)
    sd $s0,0x18($sp)
    lw $t0,4($a0)
    sw $t0,0x4($sp)
    li $a0,0x7540d0
    jal 0x34db50
    nop
    move $s0,$v0
    lw $t0,0x4($sp)
    addiu $t3,$t0,9
    move $t1,$s0
    lbu $t2,0($t0)
    beqz $t2,nm2
    nop
nm1:
    sb $t2,0($t1)
    addiu $t1,$t1,1
    addiu $t0,$t0,1
    lbu $t2,0($t0)
    nop
    nop
    bnez $t2,nm1
    nop
    lbu $t2,0($t3)
    beqz $t2,nm3
    addiu $t2,$zero,0x20
    sb $t2,0($t1)
    addiu $t1,$t1,1
nm2:
    lbu $t2,0($t3)
    beqz $t2,nm3
    addiu $t3,$t3,1
    sb $t2,0($t1)
    addiu $t1,$t1,1
    b nm2
    nop
nm3:
    sb $zero,0($t1)
    la $t0,fullf
    lw $t1,0($t0)
    nop
    bnez $t1,nm8
    move $t2,$s0
nm4:
    lbu $t0,0($t2)
    beqz $t0,nm8
    addiu $t3,$t0,-0xf3
    bnez $t3,nm6
    nop
    lbu $t1,1($t2)
    addiu $t3,$t1,-0x40
    sltiu $t3,$t3,LONGN
    beqz $t3,nm6
    sltiu $t3,$t1,0x7f
    bnez $t3,nm5
    ori $t0,$t1,1
    addiu $t0,$t1,1
    ori $t3,$zero,1
    and $t3,$t3,$t1
    bnez $t3,nm5
    nop
    move $t0,$t1
nm5:
    sb $t0,1($t2)
    b nm4
    addiu $t2,$t2,2
nm6:
    addiu $t3,$t0,-0xa1
    sltiu $t3,$t3,0x3f
    beqz $t3,nm7
    nop
    b nm4
    addiu $t2,$t2,6
nm7:
    sltiu $t3,$t0,0x81
    bnez $t3,nm4
    addiu $t2,$t2,1
    b nm4
    addiu $t2,$t2,1
nm8:
    jal resolve
    move $a0,$s0
    la $t0,fullf
    lw $t1,0($t0)
    nop
    bnez $t1,nm12
    nop
    jal 0x3432f0
    move $a0,$s0
    sltiu $t1,$v0,17
    bnez $t1,nm12
    move $t2,$s0
nm9:
    lbu $t0,0($t2)
    beqz $t0,nm12
    addiu $t1,$zero,0x20
    bne $t0,$t1,nm9
    addiu $t2,$t2,1
nm10:
    lbu $t0,0($t2)
    nop
    sb $t0,-1($t2)
    nop
    bnez $t0,nm10
    addiu $t2,$t2,1
nm12:
    move $v0,$s0
    ld $s0,0x18($sp)
    ld $ra,0x20($sp)
    jr $ra
    addiu $sp,$sp,0x30
h_full:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    la $t0,fullf
    addiu $t1,$zero,1
    jal h_nm
    sw $t1,0($t0)
    la $t0,fullf
    ld $ra,0x10($sp)
    sw $zero,0($t0)
    jr $ra
    addiu $sp,$sp,0x20
h_ruby:
    lbu $t0,0($a0)
    beqz $t0,rb1
    addiu $t1,$t0,-0xa1
    sltiu $t1,$t1,0x3f
    bnez $t1,rb1
    sltiu $t1,$t0,0x81
    bnez $t1,rb1
    nop
    la $t1,fullf
    lw $t2,4($t1)
    bnez $t2,rb2
    move $v0,$a0
    addiu $v0,$t1,12
rb2:
    jr $ra
    nop
rb1:
    addiu $sp,$sp,-0x40
    sd $ra,0x30($sp)
    j 0x34dd78
    nop
h_srb:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    la $t0,fullf
    addiu $t1,$zero,1
    jal h_ruby
    sw $t1,4($t0)
    la $t0,fullf
    ld $ra,0x10($sp)
    sw $zero,4($t0)
    jr $ra
    addiu $sp,$sp,0x20
h_sct:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    la $t0,fullf
    addiu $t1,$zero,1
    jal 0x27ee20
    sw $t1,4($t0)
    la $t0,fullf
    ld $ra,0x10($sp)
    sw $zero,4($t0)
    jr $ra
    addiu $sp,$sp,0x20
h_fld:
    addiu $t4,$zero,4
    la $t8,fldp
    sw $zero,0($t8)
    sw $zero,8($t8)
    move $t5,$t1
fl1:
    lw $t7,0($t5)
    beqz $t7,fl2
    nop
    lw $t9,0($a3)
    sw $t9,4($t8)
    lw $t9,-4($a3)
    sw $t9,0($t8)
    addiu $t8,$t8,8
    sw $zero,0($a3)
    sw $zero,0($t0)
    sw $zero,0($t2)
    sw $zero,0($t3)
fl2:
    addiu $t4,$t4,-1
    addiu $t5,$t5,4
    addiu $a3,$a3,4
    addiu $t0,$t0,4
    addiu $t2,$t2,4
    bnez $t4,fl1
    addiu $t3,$t3,4
    addiu $a3,$a3,-16
    addiu $t0,$t0,-16
    addiu $t2,$t2,-16
    addiu $t3,$t3,-16
    addiu $sp,$sp,-0x2a0
    j 0x4fff48
    sd $ra,0x90($sp)
h_run:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    jal hrun0
    nop
    la $t8,fldp
    addiu $t4,$zero,2
hr1:
    lw $t5,0($t8)
    beqz $t5,hr9
    lw $t6,4($t8)
    beqz $t6,hr9
    addiu $t7,$zero,8
hr2:
    lb $t9,0($t5)
    sb $t9,0($t6)
    beqz $t9,hr3
    addiu $t5,$t5,1
    addiu $t7,$t7,-1
    bnez $t7,hr2
    addiu $t6,$t6,1
    sb $zero,0($t6)
hr3:
    addiu $t4,$t4,-1
    bnez $t4,hr1
    addiu $t8,$t8,8
hr9:
    ld $ra,0x10($sp)
    jr $ra
    addiu $sp,$sp,0x20
hrun0:
    addiu $sp,$sp,-0xa0
    j 0x500d88
    sd $ra,0x40($sp)
h_hw:
    bnez $a0,hw1
    sltiu $v1,$s1,17
    beqz $v1,hw3
    addiu $v0,$zero,0xb
    jr $ra
    addiu $v0,$zero,0xc
hw1:
    addiu $v1,$zero,1
    beq $a0,$v1,hw3
    addiu $v0,$zero,0xa
    addiu $v0,$zero,0x8
hw3:
    jr $ra
    nop
h_draw:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    sw $a0,0x0($sp)
    sw $a1,0x4($sp)
    sw $a2,0x8($sp)
    beqz $a2,dr3
    move $t0,$a2
    la $t1,dbuf
    addiu $t3,$t1,0x7f0
dr1:
    lbu $t2,0($t0)
    addiu $t0,$t0,1
    sb $t2,0($t1)
    addiu $t1,$t1,1
    beq $t1,$t3,dr3
    nop
    bnez $t2,dr1
    nop
    la $a0,dbuf
    jal resolve
    nop
    beqz $v0,dr3
    nop
    la $t0,dbuf
    sw $t0,0x8($sp)
dr3:
    lw $a0,0x0($sp)
    lw $a1,0x4($sp)
    lw $a2,0x8($sp)
    ld $ra,0x10($sp)
    sd $ra,0x8($sp)
    lhu $t0,0x1c($a0)
    beqz $t0,drq
    andi $t1,$a1,0x200
    bnez $t1,drz
    lw $t1,0x20($a0)
    bnez $t1,drq
drz:
    sltiu $t1,$t0,201
    beqz $t1,drq
    lhu $t1,0x1e($a0)
    beqz $t1,drh
    lbu $t2,0x26($a0)
    sll $t2,$t2,1
    sltu $t2,$t1,$t2
    beqz $t2,drq
    nop
drh:
    beqz $a2,drq
    move $t1,$a2
    move $t5,$zero
    move $t6,$zero
dw1:
    lbu $t2,0($t1)
    beqz $t2,dw9
    addiu $t1,$t1,1
    addiu $t3,$zero,10
    beq $t2,$t3,drq
    addiu $t3,$zero,0x1b
    beq $t2,$t3,dwe
    sltiu $t3,$t2,0x81
    bnez $t3,dwh
    addiu $t3,$t2,-0xa0
    sltiu $t3,$t3,0x40
    bnez $t3,dwh
    nop
    lbu $t2,0($t1)
    beqz $t2,dw9
    addiu $t1,$t1,1
    b dw1
    addiu $t5,$t5,1
dwh:
    b dw1
    addiu $t6,$t6,1
dwe:
    lbu $t2,0($t1)
    beqz $t2,dw9
    addiu $t3,$zero,0x43
    bne $t2,$t3,dw1
    nop
    b dw1
    addiu $t1,$t1,2
dw9:
    lbu $t7,0x24($a0)
    lbu $t8,0x25($a0)
    lh $t9,0x28($a0)
    sw $t7,0x14($sp)
    sw $t8,0x18($sp)
    addu $t2,$t5,$t6
    addiu $t2,$t2,-1
    mult $t2,$t9
    nop
    mflo $t2
    subu $t0,$t0,$t2
dwl:
    mult $t5,$t7
    nop
    mflo $t2
    mult $t6,$t8
    nop
    mflo $t3
    addu $t2,$t2,$t3
    slt $t3,$t0,$t2
    beqz $t3,dwf
    sltiu $t3,$t7,13
    bnez $t3,drq
    addiu $t7,$t7,-1
    andi $t3,$t7,1
    beqz $t3,dwl
    nop
    b dwl
    addiu $t8,$t8,-1
dwf:
    lw $t2,0x14($sp)
    beq $t2,$t7,drq
    sw $a0,0x0($sp)
    sb $t7,0x24($a0)
    jal drgo
    sb $t8,0x25($a0)
    lw $a0,0x0($sp)
    lw $t7,0x14($sp)
    lw $t8,0x18($sp)
    sb $t7,0x24($a0)
    sb $t8,0x25($a0)
    ld $ra,0x8($sp)
    jr $ra
    addiu $sp,$sp,0x20
drq:
    ld $ra,0x8($sp)
    addiu $sp,$sp,0x20
drgo:
    addiu $sp,$sp,-0xb0
    j 0x472d08
    sd $ra,0x90($sp)
h_lab:
    addiu $t0,$zero,288
    divu $zero,$t0,$v0
    nop
    nop
    mflo $t0
    srl $t0,$t0,1
    sll $t0,$t0,1
    sltiu $t1,$t0,23
    bnez $t1,la1
    nop
    addiu $t0,$zero,22
la1:
    lw $t2,0x208($s6)
    addiu $t1,$t0,2
    sb $t1,0x24($t2)
    srl $t1,$t0,1
    addiu $t1,$t1,2
    sb $t1,0x25($t2)
    addiu $t1,$zero,-2
    sh $t1,0x28($t2)
    sh $zero,0x2a($t2)
    jr $ra
    sh $zero,0x1c($t2)
h_cpy:
    li $a2,SLOT
    j 0x12a7f0
    nop
h_alc:
    li $a0,SLOT
    j 0x100940
    nop
h_dec:
    addiu $sp,$sp,-0x20
    sd $ra,0x10($sp)
    sw $a0,0x4($sp)
    jal 0x343340
    nop
    jal resolve
    lw $a0,0x4($sp)
    ld $ra,0x10($sp)
    jr $ra
    addiu $sp,$sp,0x20
h_enc:
    addiu $sp,$sp,-0x20
    move $t0,$zero
en1:
    addu $t1,$a1,$t0
    lbu $t2,0($t1)
    nop
    addiu $t0,$t0,1
    bnez $t2,en1
    nop
    addiu $t0,$t0,-1
    sltu $t1,$t0,$a2
    beqz $t1,en4
    nop
en2:
    move $t3,$zero
en3:
    addu $t1,$a1,$t3
    lbu $t2,0($t1)
    addu $t4,$a0,$t3
    sltu $t1,$t3,$t0
    bnez $t1,en3b
    nop
    move $t2,$zero
en3b:
    sb $t2,0($t4)
    addiu $t3,$t3,1
    sltu $t1,$t3,$a2
    bnez $t1,en3
    nop
    jr $ra
    addiu $sp,$sp,0x20
en4:
    move $t9,$zero
    la $t8,pairs
en5:
    sll $t1,$t9,2
    addu $t1,$t1,$t8
    lhu $t2,0($t1)
    addu $t2,$t2,$t8
    move $t3,$a1
en6:
    lbu $t4,0($t2)
    lbu $t5,0($t3)
    addiu $t2,$t2,1
    bne $t4,$t5,en7
    addiu $t3,$t3,1
    bnez $t4,en6
    nop
    addiu $t1,$zero,188
    divu $zero,$t9,$t1
    nop
    nop
    mflo $t2
    mfhi $t3
    addiu $t2,$t2,0xf3
    sltiu $t1,$t3,0x3f
    xori $t1,$t1,1
    addu $t3,$t3,$t1
    addiu $t3,$t3,0x40
    sb $t2,0($sp)
    sb $t3,1($sp)
    move $a1,$sp
    b en2
    addiu $t0,$zero,2
en7:
    addiu $t9,$t9,1
    li $t1,NNAME
    bne $t9,$t1,en5
    nop
    addiu $t1,$zero,8
    bne $t0,$t1,en9
    addiu $t1,$zero,7
    bne $a2,$t1,en9
    nop
    move $t9,$zero
en8:
    addu $t1,$a1,$t9
    lbu $t2,0($t1)
    lbu $t3,1($t1)
    addiu $t2,$t2,-0x88
    addiu $t4,$zero,188
    mult $t2,$t4
    nop
    nop
    mflo $t2
    addu $t2,$t2,$t3
    addiu $t2,$t2,-0x9e
    sltiu $t1,$t3,0x80
    bnez $t1,en8b
    nop
    addiu $t2,$t2,-1
en8b:
    sltiu $t1,$t2,2350
    beqz $t1,en9
    addu $t1,$sp,$t9
    sh $t2,0($t1)
    addiu $t9,$t9,2
    sltiu $t1,$t9,8
    bnez $t1,en8
    nop
    addiu $t9,$zero,5
ena:
    move $t3,$zero
    move $t4,$zero
enb:
    addiu $t1,$zero,2350
    mult $t3,$t1
    nop
    nop
    mflo $t1
    addu $t5,$sp,$t4
    lhu $t2,0($t5)
    addu $t1,$t1,$t2
    addiu $t2,$zero,255
    divu $zero,$t1,$t2
    nop
    nop
    mflo $t2
    mfhi $t3
    sh $t2,0($t5)
    addiu $t4,$t4,2
    sltiu $t1,$t4,8
    bnez $t1,enb
    nop
    addiu $t3,$t3,1
    addu $t1,$sp,$t9
    sb $t3,8($t1)
    addiu $t9,$t9,-1
    bgez $t9,ena
    nop
    addiu $t3,$t3,0xa0
    sb $t3,8($sp)
    addiu $a1,$sp,8
    b en2
    addiu $t0,$zero,6
en9:
    addiu $t0,$a2,-1
    b en2
    nop
'''
SLOT=0x16000      # 대사 묶음 하나의 메모리 칸
LONGN=0x7f         # 긴 이름 표식의 둘째 바이트 범위(0x40+)
def build(enc,pairs,base,nname=0):
    BASE=base
    """enc(str)->bytes ; pairs=[(존대,평대)] -> (바이트, {심볼:주소})"""
    from font import HANGUL,CJONG
    jong=bytes(0 if (j:=(ord(c)-0xac00)%28)==0 else 1 if j==8 else 2 for c in HANGUL)+bytes(CJONG)
    digit=bytes([2,1,0,2,0,0,2,1,1,0])
    pt=b''
    for b,v in PART: pt+=enc(v).ljust(8,b'\0')+enc(b).ljust(8,b'\0')
    n=len(pairs); pos=n*4; tab=b''; pool=b''; seen={}
    for a,b in pairs:
        for s in (a,b):
            e=enc(s)+b'\0'
            if e not in seen: seen[e]=pos+len(pool); pool+=e
            tab+=struct.pack('<H',seen[e])
    assert pos+len(pool)<65536
    hc=lambda c:int.from_bytes(enc(c),'big')
    ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32+KS_MODE_LITTLE_ENDIAN)
    import re
    # 명령 크기는 고정(la/li=8바이트)이므로 손수 전개해 2회 조립
    def expand(sym):
        out=[]
        for l in ASM.strip().split('\n'):
            l=l.strip(); m=re.match(r'(la|li) (\$\w+),(\w+)$',l)
            if m:
                v=m.group(3); v=sym.get(v,0) if not re.match(r'0x|\d',v) else int(v,0)
                out+= ['lui %s,0x%x'%(m.group(2),v>>16),'ori %s,%s,0x%x'%(m.group(2),m.group(2),v&0xffff)]
            else: out.append(l)
        return out
    import font
    cs={'NA':hc('나'),'JEO':hc('저'),'NEO':hc('너'),'NAE':hc('내'),'JE':hc('제'),'NE':hc('네'),'NNAME':nname,'SLOT':SLOT}
    src=lambda L:[l.replace('NJONG',str(len(jong))).replace('LONGN',str(LONGN)) for l in L]
    L=src(expand(cs)); lab={}; a=BASE
    for l in L:
        if l.endswith(':'): lab[l[:-1]]=a
        else: a+=4
    code=a; a=(a+15)&~15
    sym=dict(cs); sym['jong']=a; sym['digit']=a+len(jong); p=(a+len(jong)+10+7)&~7; sym['ptab']=p; q=(p+len(pt)+3)&~3; sym['pairs']=q;sym['fullf']=(q+len(tab)+len(pool)+7)&~7;sym['packb']=sym['fullf']+16;sym['dbuf']=sym['fullf']+32;sym['fldp']=sym['fullf']+32+0x800
    L=src(expand(sym)); out=b''; a=BASE
    br=re.compile(r'^(b|beq|bne|beqz|bnez|bltz|bgez|jal|j)\b(.*?)(\w+)$')
    for l in L:
        if l.endswith(':'): continue
        m=br.match(l);q=re.match(r'(sd|ld) \$(\w+),(0x[0-9a-f]+)\(\$sp\)$',l)
        if m:
            t=m.group(3); t=lab[t] if t in lab else int(t,0)
            l=m.group(1)+m.group(2)+('0x%x'%t if m.group(1) in('jal','j') else '0x%x'%(t-a&0xffffffff) )
            if m.group(1)=='b': l='beq $zero,$zero,'+l.split()[-1]
        if q: e=struct.pack('<I',((0x3f if q[1]=='sd' else 0x37)<<26)|29<<21|{'ra':31,**{'s%d'%i:16+i for i in range(8)}}[q[2]]<<16|int(q[3],16))
        elif l=='nop': e=b'\0\0\0\0'
        elif m and m.group(1) in('jal','j'): e=struct.pack('<I',(0x0c000000 if m.group(1)=='jal' else 0x08000000)|t>>2)
        elif m:
            off=((t-a-4)>>2)&0xffff; R={'zero':0,'t8':24,'t9':25,'a1':5,'a2':6,'a3':7,'v1':3,'gp':28,**{'t%d'%i:8+i for i in range(8)},**{'s%d'%i:16+i for i in range(8)},'a0':4,'v0':2}
            rs=[R[x] for x in re.findall(r'\$(\w+)',m.group(2))]; k=m.group(1)
            if k=='b': w=0x10000000
            elif k in('beq','bne'): w=(4 if k=='beq' else 5)<<26|rs[0]<<21|rs[1]<<16
            elif k in('beqz','bnez'): w=(4 if k=='beqz' else 5)<<26|rs[0]<<21
            else: w=1<<26|rs[0]<<21|(k=='bgez')<<16
            e=struct.pack('<I',w|off)
        else:
            e=bytes(ks.asm(l.replace('move ','or ')+(',$zero' if l.startswith('move') else ''),a)[0])[:4]
        assert len(e)==4,l
        out+=e; a+=4
    def put(addr,b):
        nonlocal out; out=out.ljust(addr-BASE,b'\0')+b
    put(sym['jong'],jong+digit); put(sym['ptab'],pt); put(sym['pairs'],tab+pool);put(sym['fullf'],bytes(32+0x810))
    lab.update(sym); return out,lab
