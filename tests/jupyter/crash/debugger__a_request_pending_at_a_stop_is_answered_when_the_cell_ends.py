#!/usr/bin/env python3
# debugger: an evaluate that never returns (a function that loops) sent at a stop, then the cell interrupted, then again with its
# session killed. The kernel dropped the requests the engine had not answered, so the evaluate never got a debug_reply. Green: it is
# answered success false, the cell ends, and the kernel answers. Run: python3 -P THIS_FILE ROOT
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
def session_pid(pid):
    for p in tree(pid)[1:]:
        try:
            if '--session' in open('/proc/%d/cmdline' % p).read().split('\0'): return p
        except OSError: pass
    return None
try:
    km, kc = start('scrip-snobol4')
    debug_on(kc)
    for how in ('interrupt', 'kill'):
        mid = stop_at(kc, LOOP, 4)
        em = dap_send(kc, 900, 'evaluate', {'expression': 'F()', 'frameId': 1, 'context': 'repl'})
        time.sleep(2)
        if how == 'interrupt': kc.control_channel.send(kc.session.msg('interrupt_request', {}))
        else: os.kill(session_pid(PIDS[0]), signal.SIGKILL)
        r = reply_to(kc.control_channel, em, 30)
        if not r: verdict(False, 'an evaluate pending at a stop got no debug_reply within 30 s after the cell was ended by %s' % how)
        if r.get('request_seq') != 900 or r.get('success') is not False: verdict(False, 'the pending evaluate was answered %r' % r)
        if not reply_to(kc.shell_channel, mid, 30): verdict(False, 'the stopped cell got no execute_reply within 30 s of %s' % how)
        alive(km, kc, 'after an evaluate pending at a stop and %s' % how)
    verdict(True, 'an evaluate pending at a stop is answered success false when the cell is interrupted or its session killed')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
