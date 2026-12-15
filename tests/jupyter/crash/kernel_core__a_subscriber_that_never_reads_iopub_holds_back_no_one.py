#!/usr/bin/env python3
# kernel_core: a subscriber that never reads iopub holds back no one. A client may subscribe to iopub and then stop reading: a Lab tab gone,
# a socket left open. While a cell prints about 50 MB, stdout and stderr in turn (many small messages), that subscriber's queue fills. The kernel must answer an interrupt_request at the
# height of the flood on control within 2 s and end the cell, then kernel_info and shutdown_request within 10 s, and the client that does read must still get a one-line cell, while the
# dead subscriber stays connected. (ipykernel never blocks on iopub: a subscriber past its high-water mark loses its own messages, no
# one else's.) The flood's tail past the end-of-cell drain may show in the first cell after it: a wrong answer, not checked here. Run: python3 -P THIS_FILE ROOT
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
def control(kc, what, t=10):
    m = kc.session.msg(what + '_request', {})
    kc.control_channel.send(m)
    end = time.time() + t
    while time.time() < end:
        try: r = kc.control_channel.get_msg(timeout=0.5)
        except Exception: continue
        if r['parent_header'].get('msg_id') == m['header']['msg_id']: return True
    return False
try:
    import zmq
    km, kc = start()
    alive(km, kc, 'at the start')
    ci = km.get_connection_info()
    ctx = zmq.Context()
    dead = ctx.socket(zmq.SUB)
    dead.setsockopt(zmq.SUBSCRIBE, b'')
    dead.setsockopt(zmq.LINGER, 0)
    dead.connect('%s://%s:%d' % (ci['transport'], ci['ip'], ci['iopub_port']))
    time.sleep(1)
    mid = kc.execute('%%icon\nprocedure main(); s := repl("x", 99); every 1 to 250000 do { write(s); write(&errout, s); }; end')
    time.sleep(2)
    t0 = time.time()
    if not control(kc, 'interrupt', 2): verdict(False, 'no interrupt_request reply on control in 2 s at the height of a flood, while a subscriber that never reads iopub is connected')
    t1, r = time.time(), None
    while time.time() - t1 < 30 and not r:
        try: x = kc.get_shell_msg(timeout=1)
        except Exception: continue
        if x['parent_header'].get('msg_id') == mid: r = x
    if not r: verdict(False, 'the flooding cell did not end within 30 s of an interrupt answered in %.2f s, while a subscriber never reads iopub' % (t1 - t0))
    if not control(kc, 'kernel_info'): verdict(False, 'no kernel_info reply on control in 10 s while a subscriber that never reads iopub is connected')
    while True:
        try: kc.get_iopub_msg(timeout=1)
        except Exception: break
    st, out = run(kc, "%%snobol4\n OUTPUT = 'first'")
    if st != 'ok' or not out.endswith('first\n'): verdict(False, 'the first cell after the flood answered %r %r' % (st, out[-200:]))
    alive(km, kc, 'with a subscriber that never reads iopub still connected')
    if not control(kc, 'shutdown'): verdict(False, 'no shutdown reply on control in 10 s while a subscriber never reads iopub')
    dead.close()
    ctx.term()
    verdict(True, 'with a subscriber that never reads iopub: control answers, the interrupt ends the cell, a cell runs, and a shutdown is answered')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
