"""시험용: 주 메뉴 항목 전부 열기(램만 고침)"""
import sys,os,struct;sys.path[:0]=[os.path.dirname(os.path.abspath(__file__))]
import pine
def w(a,v):pine.P().write(a,struct.pack('<I',v))
def go():
    p=pine.P();assert p.read(0x2c860c,4)[:4]!=b'\0'*4
    w(0x2c860c,0x241003e7);w(0x2c8614,0x24030001)
if __name__=='__main__':go();print('열림')
