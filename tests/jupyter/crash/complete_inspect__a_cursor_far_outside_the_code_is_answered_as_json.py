#!/usr/bin/env python3
# complete_inspect: a complete_request whose cursor_pos lies far outside the code (-2^40, 1e11, 10^17) must be answered with valid JSON
# and with cursor_start and cursor_end inside the code, and the kernel must answer kernel_info and a one-line cell after it. The reply put
# two out-of-range numbers into a 96-byte buffer, so a large cursor_pos gave JSON the client could not read.
# Run: python3 -P THIS_FILE ROOT.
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
    km, kc = start('scrip-icon')
    alive(km, kc, 'at the start')
    code = '%%icon\nprocedure main(); wri'
    for pos in (-(2 ** 40), 10 ** 11, 10 ** 17):
        kc.complete(code, pos)
        try: c = kc.get_shell_msg(timeout=30)['content']
        except Exception as e: verdict(False, 'complete at cursor_pos %d: no reply that reads as JSON (%s)' % (pos, type(e).__name__))
        if c.get('status') != 'ok': verdict(False, 'complete at cursor_pos %d answered %r' % (pos, c.get('status')))
        cs, ce = c['cursor_start'], c['cursor_end']
        if not (0 <= cs <= ce <= len(code)): verdict(False, 'complete at cursor_pos %d gave cursor_start %d cursor_end %d, outside the code of %d characters' % (pos, cs, ce, len(code)))
        alive(km, kc, 'after a complete at cursor_pos %d' % pos)
    pid = km.provisioner.process.pid
    km.shutdown_kernel(now=False)
    for _ in range(100):
        if not os.path.exists('/proc/%d' % pid) or open('/proc/%d/stat' % pid).read().split()[2] == 'Z': break
        time.sleep(0.1)
    else: verdict(False, 'the kernel did not end within 10 s of a shutdown_request')
    verdict(True, 'complete answered valid JSON with cursor values inside the code for cursor_pos -2^40, 1e11 and 1e17; the kernel answered after it')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
