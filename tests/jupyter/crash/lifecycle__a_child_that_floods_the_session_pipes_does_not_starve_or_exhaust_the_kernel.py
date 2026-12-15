#!/usr/bin/env python3
# lifecycle: a child that a cell leaves running (`yes &`) writes to the session's pipes as fast as the kernel reads. The kernel's drain of a pipe read
# until it was empty, which never came: it buffered without end (hundreds of MB in seconds, an out-of-memory kill under a 1 GB cap) and served no
# control message or heartbeat meanwhile. The drain is bounded now. Run: python3 -P THIS_FILE ROOT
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

def rss(pid):
    try: return int([l for l in open('/proc/%d/status' % pid) if l.startswith('VmRSS')][0].split()[1]) // 1024
    except (OSError, IndexError): return -1
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    pid = km.provisioner.process.pid
    mid = kc.execute('%%icon\nprocedure main(); system("timeout 9 yes flood &"); system("sleep 10"); write("done"); end')
    t0 = time.time(); peak = 0; beats = 0; polls = 0
    while time.time() - t0 < 12:
        time.sleep(0.5)
        peak = max(peak, rss(pid)); polls += 1; beats += 1 if kc.is_alive() else 0
    if peak > 300: verdict(False, 'the kernel grew to %d MB of memory in 12 s while a child flooded the session pipes' % peak)
    if beats < polls - 1: verdict(False, 'the heartbeat answered %d of %d times while a child flooded the session pipes' % (beats, polls))
    km.interrupt_kernel()
    import queue
    t1 = time.time(); got = False
    while time.time() - t1 < 20 and not got:
        try: m = kc.get_shell_msg(timeout=0.5)
        except queue.Empty: continue
        got = m['parent_header'].get('msg_id') == mid
    if not got: verdict(False, 'the cell was busy 20 s after an interrupt while a child flooded the session pipes')
    alive(km, kc, 'after a child flooded the session pipes')
    verdict(True, 'the kernel stayed at %d MB and answered its heartbeat %d of %d times during a flood from a child the cell left running' % (peak, beats, polls))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
