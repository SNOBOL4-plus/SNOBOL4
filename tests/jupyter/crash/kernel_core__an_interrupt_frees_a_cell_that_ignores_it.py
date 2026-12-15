#!/usr/bin/env python3
# kernel_core: an interrupt frees a cell that does not hear it. The Icon cell waits in system() (which ignores SIGINT) on a sleep that left
# the session's process group (setsid), so the interrupt's SIGINT reaches nothing that ends the cell. Before the cure the cell was busy for
# ever, and kernel_info on shell waited behind it. Now the kernel ends the session 5 s after the interrupt, replies KeyboardInterrupt, and
# the next cell starts a fresh session. Run: python3 -P THIS_FILE ROOT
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
    pf = SCRATCH + '/sleep.pid'
    mid = kc.execute('%%icon\nprocedure main(); system("setsid sh -c \'echo $$ > ' + pf + '; exec sleep 100\'"); write("back"); end')
    for _ in range(200):
        if os.path.exists(pf) and open(pf).read().strip(): break
        time.sleep(0.1)
    else: verdict(False, 'the cell never started its sleep')
    PIDS.append(int(open(pf).read()))
    time.sleep(0.5)
    km.interrupt_kernel()
    t0, r = time.time(), None
    while time.time() - t0 < 30:
        try: m = kc.get_shell_msg(timeout=1)
        except Exception: continue
        if m['parent_header'].get('msg_id') == mid: r = m; break
    if not r: verdict(False, 'no reply to the cell within 30 s of an interrupt: the cell is busy for ever')
    if r['content'].get('status') != 'error': verdict(False, 'the interrupted cell answered %s' % r['content'].get('status'))
    alive(km, kc, 'after the interrupt')
    verdict(True, 'the cell answered %s %.1f s after the interrupt, and the kernel answers' % (r['content'].get('ename'), time.time() - t0))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
