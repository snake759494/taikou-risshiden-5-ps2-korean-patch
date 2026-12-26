"""검증용 PCSX2(스크래치패드 휴대용 사본) 조작: 실행, 키 입력, 화면 캡처, 세이브스테이트 메모리 읽기.
사용자 PCSX2 설정은 건드리지 않는다.  키: ○=L ✕=K △=I □=J START=Return, 방향키."""
import ctypes, ctypes.wintypes as W, os, subprocess, time, glob, zipfile, sys
EMU = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'emu%d'%(int(os.environ['TR5B'])+1) if os.environ.get('TR5B') else 'emu')
NAME = 'pcsx2-tr5%s.exe'%'?bcde'[int(os.environ['TR5B'])] if os.environ.get('TR5B') else 'pcsx2-tr5.exe'
EXE = os.path.join(EMU, NAME)
u32 = ctypes.windll.user32; g32 = ctypes.windll.gdi32
VK = {'L': 0x4C, 'K': 0x4B, 'I': 0x49, 'J': 0x4A, 'Q': 0x51, 'E': 0x45, '1': 0x31, '3': 0x33,
      'Return': 0x0D, 'Backspace': 0x08, 'Up': 0x26, 'Down': 0x28, 'Left': 0x25, 'Right': 0x27,
      'Tab': 0x09, 'F1': 0x70, 'F3': 0x72, 'F4': 0x73, 'F12': 0x7B, 'F8': 0x77, 'Escape': 0x1B, 'Space': 0x20}
VK.update({'W':0x57,'A':0x41,'S':0x53,'D':0x44})
ALIAS = {'lr':'D','ll':'A','lu':'W','ld':'S','o': 'L', 'x': 'K', 'tri': 'I', 'sq': 'J', 'start': 'Return', 'sel': 'Backspace',
         'up': 'Up', 'down': 'Down', 'left': 'Left', 'right': 'Right', 'l1': 'Q', 'r1': 'E'}

def start(iso, extra=()):
    stop()
    return subprocess.Popen([EXE, '-fastboot', '-batch', *extra, '--', os.path.abspath(iso)], cwd=EMU, creationflags=0)

def stop():
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import pine;pine.P.reset()
    subprocess.run(['taskkill', '/f', '/im', NAME], capture_output=True)
    for _ in range(40):
        if not _mypids(): break
        time.sleep(0.25)
    time.sleep(0.7)

def _mypids():
    r = subprocess.run(['tasklist', '/fi', 'imagename eq '+NAME, '/fo', 'csv', '/nh'], capture_output=True, text=True, encoding="cp949", errors="replace")
    return {int(l.split('","')[1]) for l in r.stdout.splitlines() if l.startswith('"')}

def _windows():
    res = []; mine = _mypids()
    @ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def cb(h, l):
        pid = W.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if pid.value not in mine: return True
        b = ctypes.create_unicode_buffer(256); u32.InternalGetWindowText(h, b, 256)
        res.append((h, b.value, pid.value, u32.IsWindowVisible(h)))
        return True
    u32.EnumWindows(cb, 0)
    return res

HF=os.path.join(EMU,'hwnd.txt')
def game_hwnd():
    try:
        h=int(open(HF).read())
        if u32.IsWindow(h) and u32.IsWindowVisible(h):
            p=W.DWORD();u32.GetWindowThreadProcessId(h,ctypes.byref(p));c=ctypes.create_unicode_buffer(260);n=W.DWORD(260)
            k=ctypes.windll.kernel32;q=k.OpenProcess(0x1000,0,p.value);k.QueryFullProcessImageNameW(q,0,c,ctypes.byref(n));k.CloseHandle(q)
            if c.value.lower().endswith(NAME):return h
    except Exception:pass
    h=_game_hwnd()
    if h:open(HF,'w').write(str(h))
    return h
def _game_hwnd():
    """게임 화면 창(제목에 FPS/게임명이 붙는 PCSX2 메인창)."""
    mine = _mypids()
    best = None
    for h, t, pid, vis in _windows():
        if vis and pid in mine and t:
            r = W.RECT(); u32.GetClientRect(h, ctypes.byref(r))
            if best is None or r.right * r.bottom > best[1]: best = (h, r.right * r.bottom)
    return best and best[0]
    return None

def _targets(h):
    out = [h]
    @ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)
    def cb(c, l):
        out.append(c); return True
    u32.EnumChildWindows(h, cb, 0)
    return out

def key(k, hold=0.08, gap=0.25):
    k = ALIAS.get(k, k); vk = VK[k]
    h = game_hwnd()
    sc = u32.MapVirtualKeyW(vk, 0)
    if vk in (0x25, 0x26, 0x27, 0x28): sc |= 0x100   # 확장키
    for t in _targets(h):
        u32.PostMessageW(t, 0x100, vk, 1 | (sc << 16))
    time.sleep(hold)
    for t in _targets(h):
        u32.PostMessageW(t, 0x101, vk, 1 | (sc << 16) | (3 << 30))
    time.sleep(gap)

def keys(seq, gap=0.4):
    for k in seq.split():
        if k.startswith('w'):
            time.sleep(float(k[1:])); continue
        key(k, gap=gap)

def shot(path):
    """창 클라이언트 영역을 PNG로 저장 (PrintWindow)."""
    from PIL import Image
    h = game_hwnd()
    if u32.IsIconic(h): u32.ShowWindow(h, 4); hide(); time.sleep(0.5)
    r = W.RECT(); u32.GetClientRect(h, ctypes.byref(r))
    w, hh = r.right, r.bottom
    hdc = u32.GetDC(h); mdc = g32.CreateCompatibleDC(hdc)
    bmp = g32.CreateCompatibleBitmap(hdc, w, hh); g32.SelectObject(mdc, bmp)
    u32.PrintWindow(h, mdc, 3)
    class BIH(ctypes.Structure):
        _fields_ = [('biSize', W.DWORD), ('biWidth', W.LONG), ('biHeight', W.LONG), ('biPlanes', W.WORD),
                    ('biBitCount', W.WORD), ('biCompression', W.DWORD), ('biSizeImage', W.DWORD),
                    ('a', W.LONG), ('b', W.LONG), ('c', W.DWORD), ('d', W.DWORD)]
    bi = BIH(); bi.biSize = ctypes.sizeof(BIH); bi.biWidth = w; bi.biHeight = -hh; bi.biPlanes = 1; bi.biBitCount = 32
    buf = ctypes.create_string_buffer(w * hh * 4)
    g32.GetDIBits(mdc, bmp, 0, hh, buf, ctypes.byref(bi), 0)
    img = Image.frombuffer('RGBA', (w, hh), buf, 'raw', 'BGRA', 0, 1).convert('RGB')
    img.save(path)
    g32.DeleteObject(bmp); g32.DeleteDC(mdc); u32.ReleaseDC(h, hdc)
    return img

def savestate(wait=4.0):
    """F1(슬롯 저장) 후 가장 새 p2s 경로."""
    t0 = time.time(); key('F1'); time.sleep(wait)
    fs = sorted(glob.glob(os.path.join(EMU, 'sstates', '*.p2s')), key=os.path.getmtime)
    return fs[-1] if fs and os.path.getmtime(fs[-1]) >= t0 - 1 else None

def member(p2s, name='eeMemory.bin'):
    import zstandard
    z = zipfile.ZipFile(p2s); i = z.getinfo(name)
    with open(p2s, 'rb') as f:
        f.seek(i.header_offset + 26); nl, el = __import__('struct').unpack('<HH', f.read(4))
        f.seek(i.header_offset + 30 + nl + el); comp = f.read(i.compress_size)
    if i.compress_type == 93:
        return zstandard.ZstdDecompressor().decompress(comp, max_output_size=i.file_size)
    return z.read(name)

def eemem(p2s):
    return member(p2s, 'eeMemory.bin')

if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'start': start(sys.argv[2])
    elif cmd == 'stop': stop()
    elif cmd == 'keys': keys(' '.join(sys.argv[2:]))
    elif cmd == 'shot': shot(sys.argv[2])
    elif cmd == 'wins':
        for w in _windows():
            if w[3] and w[1]: print(w)

def write_state(src, dst, patches):
    """src p2s 의 eeMemory.bin 에 patches[(주소, bytes)] 를 적용해 dst 로 저장(무압축 멤버)."""
    z = zipfile.ZipFile(src)
    out = zipfile.ZipFile(dst + '.tmp', 'w', zipfile.ZIP_STORED)
    for info in z.infolist():
        data = member(src, info.filename)
        if info.filename == 'eeMemory.bin':
            b = bytearray(data)
            for a, p in patches: b[a:a + len(p)] = p
            data = bytes(b)
        out.writestr(info.filename, data)
    out.close()
    os.replace(dst + '.tmp', dst)

def loadstate(wait=3.0):
    key('F3'); time.sleep(wait)

def hide():
    """게임 창을 화면 밖으로 옮겨 사용자 조작을 방해하지 않게 함 (활성화하지 않음)."""
    mine = _mypids()
    for h, t, pid, vis in _windows():
        if pid in mine and vis:
            u32.SetWindowPos(h, 1, -4000, 100, 0, 0, 0x0001 | 0x0010)  # NOSIZE|NOACTIVATE, HWND_BOTTOM
def boot(iso, wait=25):
    start(iso)
    for _ in range(40):
        time.sleep(0.5)
        if game_hwnd(): break
    hide(); time.sleep(wait); hide()
if __name__ == '__main__' and sys.argv[1] == 'boot':
    boot(sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 25)

def snap(path,scale=None):
    """PCSX2 내장 스크린샷(F8)"""
    from PIL import Image
    d=os.path.join(EMU,'snaps');t0=time.time()
    key('F8',gap=0.1)
    for _ in range(250):
        fs=[os.path.join(d,f) for f in os.listdir(d)]
        fs=[f for f in fs if os.path.getmtime(f)>=t0-0.5]
        if fs:
            time.sleep(0.3);f=max(fs,key=os.path.getmtime)
            try: im=Image.open(f).convert('RGB');im.load()
            except Exception: time.sleep(0.2);continue
            os.remove(f)
            if scale: im=im.resize(scale)
            im.save(path);return im
        time.sleep(0.1)
    raise RuntimeError('snap fail')
if __name__=='__main__' and sys.argv[1]=='run':
    keys(sys.argv[2]); snap(sys.argv[3])

def pshot(path, slot=9):
    if u32.GetForegroundWindow()==0:                    # PC가 잠겨 있으면 창 캡처가 검게 나옴
        snap(path,(640,480));return path
    if os.environ.get('WIN'):   # 창 캡처는 화면 배율이 바뀌면 어긋나므로 기본은 상태 저장
        im=shot(path);w,h=im.size;k=u32.GetDpiForWindow(game_hwnd())/96;a,b=round(20*k),round(26*k);H=h-a-b;x=max(0,(w-round(H*4/3))//2);im=im.crop((x,a,w-x,h-b)).resize((640,480),1);im.save(path)
        if im.crop((8,8,632,472)).convert('L').getextrema()[1]>8:return path   # 온통 검으면 창 캡처가 막힌 것일 수 있어 상태 저장으로
    return sshot(path,slot)
def sshot(path, slot=9):
    """PINE 으로 세이브스테이트를 만들고 그 안의 Screenshot.png 를 저장 (창 캡처가 안 될 때)."""
    import pine as _p
    fs = os.path.join(EMU, 'sstates')
    t0 = time.time(); _p.P().cmd(bytes([0x09, slot]))
    for _ in range(150):
        time.sleep(0.12)
        c = [f for f in glob.glob(os.path.join(fs, '*.%02d.p2s' % slot)) if os.path.getmtime(f) >= t0 - 0.05]
        if c:
            try:
                open(path, 'wb').write(member(c[0], 'Screenshot.png')); return c[0]
            except Exception: pass
    return None

def boot2(iso, wait=20):
    """실행 → 창 숨김 → PINE 연결되면 패드 훅 설치."""
    import pad
    start(iso)
    for _ in range(60):
        time.sleep(0.5); hide()
        try: __import__('pine').P(); break
        except Exception: pass
    for _ in range(int(wait)): time.sleep(1); hide()
    import pine as _p
    for _ in range(30):   # ELF 로드 뒤 scePadRead 코드가 보이면 훅 설치
        try:
            if _p.P().read(0x124cbc,4)[:4]==bytes.fromhex('4000bfdf'): pad.install(); break
        except Exception: pass
        time.sleep(1)

if __name__=='__main__' and sys.argv[1]=='boot2': boot2(sys.argv[2],float(sys.argv[3]))
if __name__=='__main__' and sys.argv[1]=='go':
    import pad,pine
    if pine.P().read(0xF0000,4)[:4]!=bytes.fromhex('4000bfdf'): pad.install()
    for i,x in enumerate(' '.join(sys.argv[3:]).split('#')):      # '#' 마다 화면 저장
        if i: pshot(sys.argv[2]%i)
        if x.strip(): pad.seq(x)

def quick(iso, limit=30):
    """실행 후 게임 코드가 메모리에 보이는 즉시 패드 훅을 걸고 돌아온다."""
    import pad, pine as _p
    start(iso); t=time.time()
    while time.time()-t<limit:
        time.sleep(0.4); hide()
        try:
            if _p.P().read(0x124cbc,4)[:4]==bytes.fromhex('4000bfdf'):
                time.sleep(0.5); pad.install(); hide(); print('준비 %.1f초'%(time.time()-t)); return True
        except Exception: pass
    print('시작 실패'); return False
if __name__=='__main__' and sys.argv[1]=='quick': quick(sys.argv[2])
