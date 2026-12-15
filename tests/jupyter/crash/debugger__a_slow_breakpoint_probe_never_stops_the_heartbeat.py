#!/usr/bin/env python3
# debugger: two dumped cells of 2000 lines (each takes the probe over 30 s to compile under --debug), each given a setBreakpoints, then a
# heartbeat ping, a kernel_info on control and a one-line cell. The kernel waited for its probe inside the setBreakpoints handler, so the
# heartbeat and every request stopped for 30 s a probe. Green: each answers within 10 s, and each setBreakpoints is answered. Run: python3 -P THIS_FILE ROOT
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
import queue
def reply_to(chan, mid, t):
    end = time.time() + t
    while time.time() < end:
        try: r = chan.get_msg(timeout=0.5)
        except queue.Empty: continue
        if r['parent_header'].get('msg_id') == mid: return r['content']
    return None
def dap_send(kc, seq, command, arguments):
    m = kc.session.msg('debug_request', {'seq': seq, 'type': 'request', 'command': command, 'arguments': arguments})
    kc.control_channel.send(m)
    return m['header']['msg_id']
def dap(kc, seq, command, arguments, t=30): return reply_to(kc.control_channel, dap_send(kc, seq, command, arguments), t)
def debug_on(kc):
    dap(kc, 1, 'initialize', {'clientID': 'jupyterlab', 'adapterID': '', 'pathFormat': 'path', 'linesStartAt1': True, 'columnsStartAt1': True})
    dap(kc, 2, 'attach', {})
    dap(kc, 3, 'configurationDone', {})
def wait_event(kc, name, t=30):
    end = time.time() + t
    while time.time() < end:
        try: r = kc.iopub_channel.get_msg(timeout=0.5)
        except queue.Empty: continue
        if r['msg_type'] == 'debug_event' and r['content'].get('event') == name: return r['content']
    return None
def stop_at(kc, code, line):
    r = dap(kc, 4, 'dumpCell', {'code': code})
    if not r or not r.get('success'): verdict(False, 'dumpCell was not answered')
    dap(kc, 5, 'setBreakpoints', {'source': {'path': r['body']['sourcePath']}, 'breakpoints': [{'line': line}], 'sourceModified': False})
    mid = kc.execute(code)
    if not wait_event(kc, 'stopped', 30): verdict(False, 'the cell did not stop at its breakpoint')
    return mid
LOOP = "        DEFINE('F()') :(FE)\nF       :(F)\nFE      X = 1\n        X = X + 1\n        OUTPUT = X\n"
try:
    import zmq, threading
    km, kc = start('scrip-snobol4')
    debug_on(kc)
    sent = []
    for i in range(2):
        code = '        Y%d = 0\n' % i + '\n'.join('        X%d = %d + X%d' % (j, j, j - 1) for j in range(1, 2001)) + '\n'
        r = dap(kc, 10 + i, 'dumpCell', {'code': code})
        if not r or not r.get('success'): verdict(False, 'dumpCell was not answered')
        sent.append(dap_send(kc, 20 + i, 'setBreakpoints', {'source': {'path': r['body']['sourcePath']}, 'breakpoints': [{'line': 3}]}))
    time.sleep(2)
    hb = zmq.Context.instance().socket(zmq.REQ)
    hb.connect('%s://%s:%d' % (km.transport, km.ip, km.hb_port))
    t0 = time.time()
    hb.send(b'ping')
    ok = hb.poll(10000)
    hb.close(linger=0)
    if not ok: verdict(False, 'the heartbeat was not answered within 10 s while the kernel probed the breakpoints of two large cells')
    m = kc.session.msg('kernel_info_request', {})
    kc.control_channel.send(m)
    if not reply_to(kc.control_channel, m['header']['msg_id'], 10): verdict(False, 'a kernel_info on control was not answered within 10 s while the kernel probed')
    st, out = run(kc, "        OUTPUT = 'BUSY'\n", 10)
    if st != 'ok' or out != 'BUSY\n': verdict(False, 'a one-line cell while the kernel probed answered %r %r' % (st, out))
    for mid in sent:
        if not reply_to(kc.control_channel, mid, 90): verdict(False, 'a setBreakpoints was never answered')
    alive(km, kc, 'after two slow breakpoint probes')
    verdict(True, 'the heartbeat, control and a cell answer while the kernel probes the breakpoints of two large cells, and each setBreakpoints is answered')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
