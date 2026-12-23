import sys, os, subprocess, importlib
from film_a import *
import film_a, film_b, rig
SHOTS.sort(key=lambda x: x[1])
def _one(a):
    nm, fr = a.split(':'); fr = int(fr); N, fn = next((x[2], x[3]) for x in SHOTS if x[0] == nm); f = Frame(); f.begin(fr, N)
    try: fn(f); im = cv2.resize(f.finish(), (960, 540), interpolation=cv2.INTER_AREA)
    except Exception as e: import traceback; tb = traceback.extract_tb(e.__traceback__); print('ERR', a, repr(e)[:160], [(x.name, x.lineno, (x.line or '')[:90]) for x in tb[-3:]], flush=True); im = np.zeros((540, 960, 3), np.uint8)
    cv2.putText(im, a, (12, 28), 0, .8, (0, 255, 255), 2); return im
def stills(items, out, cols=4):
    import multiprocessing as mp
    with mp.get_context('spawn').Pool(4) as p: th = p.map(_one, items, chunksize=max(1, len(items)//8))
    while len(th) % cols: th.append(th[0]*0)
    cv2.imwrite(out, np.vstack([np.hstack(th[i:i+cols]) for i in range(0, len(th), cols)]), [cv2.IMWRITE_JPEG_QUALITY, 88])
def bench(items):
    import time; f = Frame()
    for a in items:
        nm, fr = a.split(':'); fr = int(fr); N, fn = next((x[2], x[3]) for x in SHOTS if x[0] == nm)
        t = [time.time()]
        for n in range(fr-3, fr+1): f.begin(n, N); fn(f); t.append(time.time()); f.finish(); t.append(time.time())
        print(nm, 'draw %.2f post %.2f' % (t[-2]-t[-3], t[-1]-t[-2]))
def jobs(chunk):
    out = []
    for nm, st, N, fn in SHOTS:
        k_ = max(1, round(N/chunk))
        for i in range(k_): out.append((nm, N, i*N//k_, (i+1)*N//k_, st+i*N//k_))
    return out
def work(j, q, out, enc):
    import gc
    f = Frame(); last = None
    while True:
        try: nm, N, a, b, g = q.get(timeout=3)
        except Exception: return
        fp = f'{out}/{g:05d}.mkv'
        if os.path.exists(fp): continue
        if last != nm: rig._tl.clear(); rig._np.clear(); rig._bl.clear(); gc.collect(); last = nm
        fn = next(x[3] for x in SHOTS if x[0] == nm)
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{PW}x{PH}', '-r', '24', '-i', '-', *enc, '-f', 'matroska', fp+'.part'], stdin=subprocess.PIPE)
        for n in range(a, b): f.begin(n, N); fn(f); p.stdin.write(f.finish().tobytes())
        p.stdin.close(); assert p.wait() == 0; os.replace(fp+'.part', fp); print(nm, a, b, flush=True)
def render(out, chunk=60, only=None, enc=None):
    import multiprocessing as mp
    import hashlib; os.makedirs(out, exist_ok=True); sig = hashlib.md5(b''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), x), 'rb').read() for x in ('engine.py', 'rig.py', 'fx.py', 'base.py', 'film_a.py', 'film_b.py'))+f'{PW}'.encode()).hexdigest(); sp = f'{out}/source.md5'      # never mix footage from different code
    if os.path.exists(sp) or os.listdir(out): assert os.path.exists(sp) and open(sp).read() == sig, f'{out} holds footage from other source'
    open(sp, 'w').write(sig); ctx = mp.get_context('spawn'); q = ctx.Queue()
    enc = enc or ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'fast', '-crf', os.environ.get('CRF', '17'), '-tune', 'animation', '-g', '48', '-threads', '1', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv']
    js = [j for j in jobs(chunk) if not only or j[0] in only]
    for j in js: q.put(j)
    ps = [ctx.Process(target=work, args=(i, q, out, enc), daemon=True) for i in range(int(os.environ.get('WORKERS', 4)))]; [p.start() for p in ps]; [p.join() for p in ps]
    segs = [f'{out}/{j[4]:05d}.mkv' for j in js]; miss = [s for s in segs if not os.path.exists(s)]; assert not miss, miss
    open(f'{out}/list.txt', 'w').write(''.join(f"file '{os.path.abspath(s)}'\n" for s in segs))
    subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', f'{out}/list.txt', '-c', 'copy', f'{out}/video.mkv'])
if __name__ == '__main__':
    if sys.argv[1] == 'render': render(sys.argv[2], int(os.environ.get('CHUNK', 60)), sys.argv[3:])
    if sys.argv[1] == 'bench': bench(sys.argv[2:])
    if sys.argv[1] == 'still': stills(sys.argv[3:], sys.argv[2], int(os.environ.get('COLS', 4)))
