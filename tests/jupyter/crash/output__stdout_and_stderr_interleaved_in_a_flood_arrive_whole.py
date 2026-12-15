#!/usr/bin/env python3
# output: an Icon cell writes 8,000 lines alternately to standard output and to standard error, four cells in a row; every line of both streams arrives whole and the cell ends idle. Run: python3 -P THIS_FILE ROOT
# Run: python3 -P THIS_FILE ROOT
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
def run_exact(kc, n, timeout=40):
    code = '%%%%icon\nprocedure main(); every i := 1 to %d do { write("out ", i); write(&errout, "err ", i) }; end' % n
    want = {'stdout': ''.join('out %d\n' % i for i in range(1, n + 1)), 'stderr': ''.join('err %d\n' % i for i in range(1, n + 1))}
    got = {'stdout': [], 'stderr': []}
    mid = kc.execute(code, allow_stdin=False); st = None; t0 = time.time()
    while st is None:
        if time.time() - t0 > timeout: return 'no idle in %d s' % timeout
        try: m = kc.get_iopub_msg(timeout=timeout)
        except Exception: return 'no iopub message in %d s' % timeout
        if m['parent_header'].get('msg_id') != mid: continue
        if m['msg_type'] == 'stream': got[m['content']['name']].append(m['content']['text'])
        if m['msg_type'] == 'status' and m['content']['execution_state'] == 'idle': st = 'idle'
    for k in ('stdout', 'stderr'):
        g = ''.join(got[k])
        if g != want[k]: return '%s: %d of %d bytes arrived' % (k, len(g), len(want[k]))
    return None

try:
    km, kc = start()
    alive(km, kc, 'at the start')
    for c in range(1, 5):
        why = run_exact(kc, 8000)
        if why: verdict(False, 'interleaved cell %d of 4: %s' % (c, why))
    alive(km, kc, 'after the four cells')
    pid = km.provisioner.process.pid
    km.shutdown_kernel(now=False)
    for _ in range(100):
        if not os.path.exists('/proc/%d' % pid) or open('/proc/%d/stat' % pid).read().split()[2] == 'Z': break
        time.sleep(0.1)
    else: verdict(False, 'the kernel did not end within 10 s of a shutdown_request')
    verdict(True, 'four cells of 8000 interleaved lines each arrived whole on both streams and the kernel lives')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
