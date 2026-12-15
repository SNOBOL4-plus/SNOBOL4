#!/usr/bin/env python3
# complete_inspect: an execute_request whose cell holds 120000 distinct names must be answered within 30 s, and the kernel must answer
# kernel_info and a one-line cell after it. The kernel keeps every name of its history in one list and deduplicated each name by a linear
# scan, so a cell of N distinct names took time quadratic in N: no execute_reply past 60000 names (30000 took 12 s, 60000 took more than 27 s).
# Run: python3 -P THIS_FILE ROOT. Copy the helpers from kernel_core__a_fresh_kernel_answers_info_and_a_cell.py (README.md).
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
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    code = '%%snobol4\n' + ' '.join('v%d' % i for i in range(120000)) + "\nOUTPUT = 'done'\n"
    kc.execute(code)
    t0 = time.time()
    st = None
    while True:
        try: m = kc.get_shell_msg(timeout=30)
        except Exception as e: verdict(False, 'no execute_reply in 30 s for a cell of 120000 distinct names (%s)' % type(e).__name__)
        if m['msg_type'] == 'execute_reply': st = m['content']['status']; break
    if st not in ('ok', 'error'): verdict(False, 'execute answered %r' % st)
    alive(km, kc, 'after the cell of 120000 names')
    pid = km.provisioner.process.pid
    km.shutdown_kernel(now=False)
    for _ in range(100):
        if not os.path.exists('/proc/%d' % pid) or open('/proc/%d/stat' % pid).read().split()[2] == 'Z': break
        time.sleep(0.1)
    else: verdict(False, 'the kernel did not end within 10 s of a shutdown_request')
    verdict(True, 'a cell of 120000 distinct names answered (%s) in %.1f s, and the kernel answered after it' % (st, time.time() - t0))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
