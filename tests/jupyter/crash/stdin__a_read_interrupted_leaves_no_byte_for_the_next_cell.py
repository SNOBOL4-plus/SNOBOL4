#!/usr/bin/env python3
# stdin: a read that is interrupted leaves no byte in the session for the next cell to read. An Icon cell waits in read(), the kernel is
# interrupted, and the next cell reads a line answered with hello. Before the cure the kernel wrote one 0xFF byte into the session input as the
# abandoned request's end marker, and the next read got it as data (the line read was the three characters FF, h, e, l, l, o: got [\xffhello]6).
# Green: the next cell gets exactly hello. Run: python3 -P THIS_FILE ROOT.
import os, sys, time, queue, signal, shutil, subprocess, tempfile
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


def collect(kc, mid, secs):
    t0 = time.time(); out = []; st = None
    while time.time() - t0 < secs and st is None:
        try:
            m = kc.get_iopub_msg(timeout=0.2)
            if m['parent_header'].get('msg_id') == mid and m['msg_type'] == 'stream': out.append(m['content']['text'])
        except queue.Empty: pass
        try:
            r = kc.get_shell_msg(timeout=0.1)
            if r['parent_header'].get('msg_id') == mid: st = r['content']['status']
        except queue.Empty: pass
    t1 = time.time()
    while time.time() - t1 < 2:
        try:
            m = kc.get_iopub_msg(timeout=0.2)
            if m['parent_header'].get('msg_id') == mid and m['msg_type'] == 'stream': out.append(m['content']['text'])
        except queue.Empty: pass
    return st, ''.join(out)
try:
    km, kc = start('scrip-icon')
    alive(km, kc, 'at the start')
    mid = kc.execute("%%icon\nprocedure main(); x := read(); write(\"got \", x); end", allow_stdin=True)
    asked = 0
    end = time.time() + 30
    while time.time() < end and not asked:
        try:
            if kc.get_stdin_msg(timeout=0.5)['msg_type'] == 'input_request': asked = 1
        except queue.Empty: pass
    if not asked: verdict(False, 'the Icon cell never asked for a line of input')
    km.interrupt_kernel()
    st, out = collect(kc, mid, 20)
    if st != 'error': verdict(False, 'the interrupted cell answered %r, not error' % st)
    mid2 = kc.execute("%%icon\nprocedure main(); x := read(); write(\"got [\", x, \"]\", *x); end", allow_stdin=True)
    asked = 0
    end = time.time() + 30
    while time.time() < end and not asked:
        try:
            if kc.get_stdin_msg(timeout=0.5)['msg_type'] == 'input_request': asked = 1
        except queue.Empty: pass
    if not asked: verdict(False, 'the next cell never asked for a line of input')
    kc.input('hello')
    st, out = collect(kc, mid2, 30)
    if st != 'ok' or out != 'got [hello]5\n': verdict(False, 'the next cell answered %r %r: it read a byte that was not its line' % (st, out))
    alive(km, kc, 'after the interrupted read')
    verdict(True, 'an interrupted read leaves no byte behind: the next cell reads exactly its line')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
