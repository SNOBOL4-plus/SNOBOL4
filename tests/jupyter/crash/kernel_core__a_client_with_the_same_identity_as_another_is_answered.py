#!/usr/bin/env python3
# kernel_core: a client with the same ZMQ identity as another is answered. jupyter_client's km.client() shares the manager's session, whose
# id is the identity of its shell, control and stdin sockets, and the Lab reopens its channels with the same identity on a reconnect. The
# kernel's ROUTERs set no ZMQ_ROUTER_HANDOVER, so the newer peer was never answered: (1) a second client beside a live one got no
# kernel_info on shell or control; (2) a client that came after one that left in the middle of a cell could interrupt it on control, but
# shell, and so every later cell, was never answered again. ipykernel sets the option; now the kernel does too.
# A kernel_info reply is told by its msg_type as well as its parent id: every km.client() has the manager's session id and its own counter from 1, so the id of a
# later client's request equals that of an earlier client's, and the interrupted cell's execute_reply (delivered to the newest holder of the identity) answers to it.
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
    m = kc.session.msg('kernel_info_request', {})
    kc.shell_channel.send(m)
    r = None
    end = time.time() + 30
    while time.time() < end and r is None:
        try: g = kc.get_shell_msg(timeout=1)
        except Exception: continue
        if g['parent_header'].get('msg_id') == m['header']['msg_id'] and g['msg_type'] == 'kernel_info_reply': r = g
    if r is None: verdict(False, 'no kernel_info reply in 30 s ' + when)
    if r['content'].get('status') != 'ok': verdict(False, 'kernel_info answered %s %s' % (r['content'].get('status'), when))
    st, out = run(kc, "%%snobol4\n OUTPUT = 'alive'")
    if st != 'ok' or out != 'alive\n': verdict(False, 'a one-line cell %s answered %r %r' % (when, st, out))
def info(kc, chan, t=10):
    m = kc.session.msg('kernel_info_request', {})
    chan.send(m)
    end = time.time() + t
    while time.time() < end:
        try: r = chan.get_msg(timeout=0.5)
        except Exception: continue
        if r['parent_header'].get('msg_id') == m['header']['msg_id'] and r['msg_type'] == 'kernel_info_reply': return True
    return False
def drain(kc):
    while True:
        try: kc.get_iopub_msg(timeout=0.5)
        except Exception: return
def settle(kc):
    while True:
        try: kc.get_shell_msg(timeout=2)
        except Exception: return
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    kc2 = km.client()
    kc2.start_channels()
    if not info(kc2, kc2.control_channel): verdict(False, 'a second client with the same identity got no kernel_info reply on control in 10 s')
    if not info(kc2, kc2.shell_channel): verdict(False, 'a second client with the same identity got no kernel_info reply on shell in 10 s')
    kc.stop_channels()
    kc2.execute('%%icon\nprocedure main(); repeat 1; end')
    time.sleep(1.5)
    kc2.stop_channels()
    time.sleep(0.5)
    kc3 = km.client()
    kc3.start_channels()
    if not info(kc3, kc3.control_channel): verdict(False, 'the client after one that left mid-cell got no kernel_info reply on control in 10 s')
    km.interrupt_kernel()
    if not info(kc3, kc3.shell_channel, 20): verdict(False, 'the client after one that left mid-cell got no kernel_info reply on shell within 20 s of an interrupt')
    drain(kc3)
    settle(kc3)
    alive(km, kc3, 'after a client left mid-cell')
    verdict(True, 'a second client and the client after one that left mid-cell are answered on shell and control')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
