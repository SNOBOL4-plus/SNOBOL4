#!/usr/bin/env python3
# caps: a kernel pushed into its memory cap (Lon 2026-12-15; the PRESIDENT's containment check). The kernel runs in its own systemd scope of 200 MB (the client stays outside it), one cell of 9000 statements fills the session, then the next cell must get a reply and run in a fresh session (its variable v0, set by the big cell, is gone). Exit 2 when the cap was never approached (the witness then proves nothing). Run: python3 -P THIS_FILE ROOT. Exit 0 when the kernel lived and the next cell ran fresh, 1 when it died, hung, answered an error, or ran in the old session.
import os, sys, json, shutil, signal, subprocess, tempfile
ROOT = os.path.abspath(sys.argv[1])
os.environ['SCRIP_CELL_MEM_MB'] = '0'  # the per-cell cap is off here: this witness drives the kernel's own three-quarters rule (cell_memory_cap__ witnesses the cap)
NAME = os.path.basename(__file__)[:-3]
CAP = 200 * 1024 * 1024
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
def verdict(ok, why, code=None):
    print(('PASS ' if ok else 'FAIL ') + NAME + ': ' + why, flush=True)
    kill_all()
    os._exit(code if code is not None else (0 if ok else 1))
def cgroup_file(pid, name):
    line = [l for l in open('/proc/%d/cgroup' % pid).read().split('\n') if l.startswith('0::')][0][3:]
    return '/sys/fs/cgroup' + line + '/' + name
def start(spec='scrip'):
    want = os.path.realpath(ROOT + '/scrip')
    if not os.path.isfile(want):
        print('WRONG KERNEL: no scrip at ' + want, flush=True)
        os._exit(2)
    subprocess.run([want, '--kernel-install', SCRATCH + '/kernels'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    path = SCRATCH + '/kernels/' + spec + '/kernel.json'
    j = json.load(open(path))
    j['argv'] = ['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=200M', '-p', 'MemorySwapMax=0', '-p', 'OOMPolicy=continue', want, '--kernel', '{connection_file}']
    json.dump(j, open(path, 'w'))
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager
    ksm = KernelSpecManager()
    ksm.kernel_dirs = [SCRATCH + '/kernels']
    km = KernelManager(kernel_spec_manager=ksm, kernel_name=spec)
    km.start_kernel(cwd=SCRATCH)
    PIDS.append(km.provisioner.process.pid)
    import time
    t0 = time.time()
    got = os.path.realpath('/proc/%d/exe' % km.provisioner.process.pid)
    while got != want and time.time() - t0 < 10:
        time.sleep(0.1)
        got = os.path.realpath('/proc/%d/exe' % km.provisioner.process.pid)
    if got != want:
        print('WRONG KERNEL: ' + got, flush=True)
        kill_all()
        os._exit(2)
    kc = km.client()
    kc.start_channels()
    kc.wait_for_ready(timeout=60)
    return km, kc
def run(kc, code, timeout=30):
    out = []
    try: r = kc.execute_interactive(code, timeout=timeout, output_hook=lambda m: out.append(m['content'].get('text', '')) if m['msg_type'] == 'stream' else None)
    except Exception as e: return None, 'no reply in %d s (%s)' % (timeout, type(e).__name__)
    return r['content']['status'], ''.join(out)
def alive(km, kc, when):
    if not km.is_alive(): verdict(False, 'the kernel process died ' + when)
    try: r = kc.kernel_info(reply=True, timeout=30)
    except Exception: verdict(False, 'no kernel_info reply in 30 s ' + when)
    if r['content'].get('status') != 'ok': verdict(False, 'kernel_info answered %s %s' % (r['content'].get('status'), when))

try:
    km, kc = start()
    alive(km, kc, 'at the start')
    kpid = km.provisioner.process.pid
    body = ''.join('v%d = %d;\n' % (k, k) for k in range(9000))
    st, out = run(kc, '%%snocone\n' + body + 'OUTPUT = v0;\n', 60)
    if st is None: verdict(False, 'the cell of 9000 statements got no reply in 60 s: ' + out)
    used = int(open(cgroup_file(kpid, 'memory.peak')).read())
    if used < CAP * 3 // 4: verdict(False, 'the cap was never approached (kernel memory %d MB of %d MB): the witness proves nothing' % (used // 1048576, CAP // 1048576), 2)
    st, out = run(kc, '%%snocone\nOUTPUT = v0;\n', 60)
    if st is None: verdict(False, 'the cell after the cap got no reply in 60 s (silence): ' + out)
    if st != 'ok': verdict(False, 'the cell after the cap answered %s: %s' % (st, out[-160:].replace('\n', ' ')))
    kept = any(l.strip() == '0' for l in out.splitlines())
    if kept: verdict(False, 'the cell after the cap ran in the old session (v0 still 0): the session was never replaced')
    alive(km, kc, 'after the fresh session')
    verdict(True, 'the kernel reached its %d MB cap, the cell after the big one got a reply and ran in a fresh session, and the kernel answered kernel_info and a cell' % (CAP // 1048576))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
