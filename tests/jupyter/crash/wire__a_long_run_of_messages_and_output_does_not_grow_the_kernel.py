#!/usr/bin/env python3
# wire: 10000 kernel_info requests and then one cell printing 7 MB do not make the kernel grow without bound. Every received message and every
# grown byte buffer of the kernel was left in the arena (kernel.c never freed a message, json.c cv_* and k_drain dropped no outgrown block), so a
# long session or a hostile client ran the kernel out of memory: the parent grows by about 120 MB here, 1 GB after ~100000 messages. Run: python3 -P THIS_FILE ROOT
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
def rss(pid): return int([l for l in open('/proc/%d/status' % pid) if l.startswith('VmRSS')][0].split()[1]) // 1024
def pump(kc):
    for ch in (kc.shell_channel, kc.iopub_channel):
        while ch.msg_ready():
            try: ch.get_msg(timeout=0)
            except Exception: break
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    pid = km.provisioner.process.pid
    r0 = rss(pid)
    for i in range(10000):
        kc.shell_channel.send(kc.session.msg('kernel_info_request'))
        if i % 50 == 0: pump(kc)
    t0 = time.time()
    while time.time() - t0 < 8: pump(kc); time.sleep(0.2)
    alive(km, kc, 'after 10000 kernel_info requests')
    r1 = rss(pid)
    code = "%%snobol4\n        I = 0\nL       I = I + 1\n        OUTPUT = 'line number ' I ' of a long run of output lines to stress the kernel'\n        LT(I, 100000) :S(L)\nEND\n"
    st, out = run(kc, code, timeout=90)
    if st != 'ok': verdict(False, 'the cell of 7 MB of output answered %r %r' % (st, out[-80:]))
    pump(kc)
    alive(km, kc, 'after a cell of 7 MB of output')
    r2 = rss(pid)
    if r2 - r0 > 80: verdict(False, 'the kernel grew from %d MB to %d MB (%d MB after the requests) over 10000 requests and 7 MB of output' % (r0, r2, r1))
    verdict(True, 'the kernel stayed at %d MB (from %d MB) over 10000 requests and 7 MB of output' % (r2, r0))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
