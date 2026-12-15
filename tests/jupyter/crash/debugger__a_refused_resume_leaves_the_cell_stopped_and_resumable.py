#!/usr/bin/env python3
# debugger: at a stop, a goto to a target that does not exist, then stackTrace, next and continue. The kernel cleared its stopped state and
# sent continued when it forwarded any resume, before the engine answered; the engine refused the goto and stayed stopped, the kernel then
# refused every request with no cell is stopped, and the cell was busy for ever. Green: the refused goto leaves the cell stopped, next
# steps it (a continued before its stopped), continue ends it. Run: python3 -P THIS_FILE ROOT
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
def events(kc, t):
    got, end = [], time.time() + t
    while time.time() < end:
        try: r = kc.iopub_channel.get_msg(timeout=0.3)
        except queue.Empty: continue
        if r['msg_type'] == 'debug_event': got.append(r['content'].get('event'))
    return got
try:
    km, kc = start('scrip-snobol4')
    debug_on(kc)
    code = "        X = 1\n        X = X + 1\n        X = X + 1\n        OUTPUT = X\n"
    mid = stop_at(kc, code, 2)
    r = dap(kc, 30, 'goto', {'threadId': 1, 'targetId': 9223372036854775807})
    if not r: verdict(False, 'a goto to a target that does not exist was not answered')
    if r.get('success'): verdict(False, 'a goto to a target that does not exist was accepted: %r' % r)
    r = dap(kc, 31, 'stackTrace', {'threadId': 1})
    if not r or not r.get('success'): verdict(False, 'after a refused goto the stopped cell answers stackTrace %r' % (r and r.get('message')))
    r = dap(kc, 32, 'next', {'threadId': 1})
    if not r or not r.get('success'): verdict(False, 'after a refused goto the stopped cell answers next %r' % (r and r.get('message')))
    ev = events(kc, 3)
    if 'stopped' not in ev or 'continued' not in ev or ev.index('continued') > ev.index('stopped'): verdict(False, 'a next sent debug events %r, a continued before its stopped owed' % ev)
    r = dap(kc, 33, 'continue', {'threadId': 1})
    if not r or not r.get('success'): verdict(False, 'the stopped cell answers continue %r' % (r and r.get('message')))
    if not reply_to(kc.shell_channel, mid, 30): verdict(False, 'the cell got no execute_reply within 30 s of continue')
    alive(km, kc, 'after a refused goto at a stop')
    verdict(True, 'a goto the engine refuses leaves the cell stopped; next and continue then resume it')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
