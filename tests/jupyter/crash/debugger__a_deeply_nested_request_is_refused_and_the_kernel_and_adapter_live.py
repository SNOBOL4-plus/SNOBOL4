#!/usr/bin/env python3
# debugger: one debug_request whose content nests a million arrays on the control channel, then the same frame to scrip --dap. jn_parse
# recursed once a level and each process died of a stack overflow (exit 1, "error 246: stack overflow"). Run: python3 -P THIS_FILE ROOT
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
    DEEP = 1000000
    km, kc = start('scrip-snobol4')
    s = kc.session
    m = s.msg('debug_request', {})
    content = b'{"seq":1,"type":"request","command":"initialize","arguments":' + b'[' * DEEP + b']' * DEEP + b'}'
    parts = [s.pack(m['header']), s.pack({}), s.pack({}), content]
    kc.control_channel.socket.send_multipart([b'<IDS|MSG>', s.sign(parts)] + parts)
    time.sleep(2)
    alive(km, kc, 'after a debug_request nested %d deep' % DEEP)
    def frame(b): return b'Content-Length: %d\r\n\r\n' % len(b) + b
    p = subprocess.Popen([ROOT + '/scrip', '--dap'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    PIDS.append(p.pid)
    try: out, err = p.communicate(frame(content) + frame(b'{"seq":2,"type":"request","command":"threads"}'), timeout=30)
    except subprocess.TimeoutExpired: verdict(False, 'scrip --dap did not end within 30 s of its input closing')
    if b'"request_seq":2' not in out: verdict(False, 'scrip --dap did not answer the request after the deep one (rc %s, %s)' % (p.returncode, err.decode(errors='replace').strip()[:80]))
    verdict(True, 'a request nested %d deep is refused; scrip --kernel and scrip --dap live and answer' % DEEP)
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
