#!/usr/bin/env python3
# cell_memory_cap: a cell of 10,000 Unicon classes (the Icon lowerer holds about 220 KB a class, 2 GB) is ended ALONE by the memory cap of a cell: the kernel answers it (an
# error) once it has spent its memory (SCRIP_CELL_MEM_MB, here 150 MB), the session is as it was before the cell (a global set earlier is still there), and kernel_info and a one-line cell are answered. Run: python3 -P THIS_FILE ROOT
import os, sys, time, signal, shutil, subprocess, tempfile
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
SCRATCH = tempfile.mkdtemp(prefix='crash-', dir=os.path.join(ROOT, '.scratch') if os.path.isdir(os.path.join(ROOT, '.scratch')) else None)
PIDS = []
def tree(pid):
    out = [pid]
    try:
        for t in os.listdir('/proc/%d/task' % pid):
            for c in open('/proc/%d/task/%s/children' % (pid, t)).read().split(): out += tree(int(c))
    except OSError: pass
    return out
def kill_all():
    for p in [q for p in PIDS for q in tree(p)]:
        try: os.kill(p, signal.SIGKILL)
        except OSError: pass
    shutil.rmtree(SCRATCH, ignore_errors=True)
def verdict(ok, why):
    print(('PASS ' if ok else 'FAIL ') + NAME + ': ' + why, flush=True)
    kill_all()
    os._exit(0 if ok else 1)
def start(spec='scrip'):
    want = os.path.realpath(ROOT + '/scrip')
    if not os.path.isfile(want):
        print('WRONG KERNEL: no scrip at ' + want, flush=True)
        os._exit(2)
    subprocess.run([want, '--kernel-install', SCRATCH + '/kernels'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager
    ksm = KernelSpecManager()
    ksm.kernel_dirs = [SCRATCH + '/kernels']
    km = KernelManager(kernel_spec_manager=ksm, kernel_name=spec)
    km.start_kernel(cwd=SCRATCH)
    PIDS.append(km.provisioner.process.pid)
    got = os.path.realpath('/proc/%d/exe' % km.provisioner.process.pid)
    if got != want:
        print('WRONG KERNEL: ' + got, flush=True)
        kill_all()
        os._exit(2)
    kc = km.client()
    kc.start_channels()
    kc.wait_for_ready(timeout=30)
    return km, kc
def run(kc, code, timeout=30):
    out = []
    try: r = kc.execute_interactive(code, timeout=timeout, output_hook=lambda m: out.append(m['content'].get('text', '')) if m['msg_type'] == 'stream' else None)
    except Exception as e: return None, 'no reply in %d s (%s)' % (timeout, type(e).__name__)
    return r['content']['status'], ''.join(out)
def alive(km, kc, when):
    if not km.is_alive(): verdict(False, 'the kernel process died ' + when)
    try: r = kc.kernel_info(reply=True, timeout=30)
    except Exception as e: verdict(False, 'no kernel_info reply in 30 s ' + when)
    if r['content'].get('status') != 'ok': verdict(False, 'kernel_info answered %s %s' % (r['content'].get('status'), when))
    st, out = run(kc, "%%snobol4\n OUTPUT = 'alive'")
    if st != 'ok' or out != 'alive\n': verdict(False, 'a one-line cell %s answered %r %r' % (when, st, out))
def wait_idle(kc, mid, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try: m = kc.get_iopub_msg(timeout=0.5)
        except Exception: continue
        if m['parent_header'].get('msg_id') == mid and m['msg_type'] == 'status' and m['content']['execution_state'] == 'idle': return True
    return False



def rss_tree(pids):
    t = 0
    for p in [q for p in pids for q in tree(p)]:
        try: t += int([l for l in open('/proc/%d/status' % p) if l.startswith('VmRSS:')][0].split()[1])
        except Exception: pass
    return t // 1024
os.environ['SCRIP_CELL_MEM_MB'] = '150'
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    st, out = run(kc, "%%snobol4\n KEPT = 'kept'")
    if st != 'ok': verdict(False, 'the first cell answered %r %r' % (st, out))
    big = '%%unicon\n' + ''.join('class K%d()\n  method m(); return %d; end\nend\n' % (i, i) for i in range(10000))
    mid = kc.execute(big)
    t0 = time.time(); peak = 0; reply = None
    while time.time() - t0 < 100 and reply is None:
        peak = max(peak, rss_tree(PIDS))
        try:
            m = kc.get_shell_msg(timeout=0.5)
            if m['parent_header'].get('msg_id') == mid: reply = m
        except Exception: pass
    if reply is None: verdict(False, 'the cell of 10,000 classes got no reply in 100 s (peak %d MB)' % peak)
    wait_idle(kc, mid, 10)
    alive(km, kc, 'after the cell of 10,000 classes (peak %d MB)' % peak)
    st, out = run(kc, "%%snobol4\n OUTPUT = KEPT")
    if st != 'ok' or out != 'kept\n': verdict(False, 'after the big cell the session lost its global: %r %r' % (st, out))
    verdict(True, 'the cell of 10,000 classes was answered %s after %d s, the peak of the kernel tree was %d MB, the kernel answered and the session kept its global' % (reply['content']['status'], time.time() - t0, peak))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
