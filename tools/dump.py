"""램 전체를 out/ram.bin 으로"""
import sys,time,glob,os;H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H];os.chdir(H+'/..')
import pine,emu
def go():
    t0=time.time();pine.P().cmd(bytes([9,5]))
    for _ in range(100):
        time.sleep(.2);c=[f for f in glob.glob('emu/sstates/*.05.p2s') if os.path.getmtime(f)>=t0-.05]
        if c:
            time.sleep(.6)
            try:m=emu.eemem(c[0]);open('out/ram.bin','wb').write(m);os.remove(c[0]);return m
            except Exception:pass
if __name__=='__main__':print(len(go()))
