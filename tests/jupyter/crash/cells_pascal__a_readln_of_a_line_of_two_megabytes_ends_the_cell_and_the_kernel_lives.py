#!/usr/bin/env python3
# cells_pascal: a Pascal cell reads a line of two megabytes from the kernel's stdin (readln); the client answers the one input request
# with the whole line. Two causes wedged it: the runtime sent an input notice before EVERY read of the stdin, so a line longer than one read
# asked the client again and waited for ever (cured by SCRIP 566ffd4ec); and the kernel wrote the reply into the cell's stdin with one
# blocking write, so a reply bigger than the pipe the cell did not drain blocked the kernel (cured by SCRIP 7ae225807). Green: the cell ends
# with its one line and the kernel answers kernel_info and a one-line cell after it. Run: python3 -P THIS_FILE ROOT. The kernel is started by start() of the template kernel_core (README.md).
# one-line cell after it. Run: python3 -P THIS_FILE ROOT. The kernel is started by start() of the template kernel_core (README.md).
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
def shell_reply(kc, mid, t):
    end = time.time() + t
    while time.time() < end:
        try:
            m = kc.get_shell_msg(timeout=0.5)
            if m['parent_header'].get('msg_id') == mid: return m['content'].get('status')
        except queue.Empty: pass
    return None
def stdin_request(kc, t):
    end = time.time() + t
    while time.time() < end:
        try:
            if kc.get_stdin_msg(timeout=0.5)['msg_type'] == 'input_request': return True
        except queue.Empty: pass
    return False
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    mid = kc.execute("%%Pascal\nprogram rd; var s: string; begin readln(s); writeln('got ', length(s)) end.", allow_stdin=True)
    if not stdin_request(kc, 30): verdict(False, 'the Pascal cell never asked for a line of input')
    kc.input('x' * 2000000)
    st = shell_reply(kc, mid, 30)
    if st is None: verdict(False, 'the cell that reads a line of two megabytes never ended: no execute_reply within 30 s')
    if st != 'ok': verdict(False, 'the cell answered %r' % st)
    alive(km, kc, 'after the two-megabyte line')
    verdict(True, 'a readln of a line of two megabytes ends the cell, and the kernel answers kernel_info and a one-line cell')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
