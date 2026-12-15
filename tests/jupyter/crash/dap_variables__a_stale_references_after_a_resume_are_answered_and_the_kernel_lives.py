#!/usr/bin/env python3
# dap_variables: a variablesReference and a frameId taken at a stop are used again after the resume and after the cell has ended. Each
# request is answered (success true or false) within 30 s, and the kernel lives on and answers kernel_info and a cell after them. Run: python3 -P THIS_FILE ROOT
import os, sys, time, signal, shutil, subprocess, tempfile
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
SCRATCH = tempfile.mkdtemp(prefix='crash-', dir=os.path.join(ROOT, '.scratch') if os.path.isdir(os.path.join(ROOT, '.scratch')) else None)
PIDS = []
CODE = '\n'.join([
    '%%snobol4',
    ' T = TABLE()',
    " T['a'] = 'one'",
    ' X = 5',
    ' OUTPUT = X',
    'END'])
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
    except Exception: verdict(False, 'no kernel_info reply in 30 s ' + when)
    if r['content'].get('status') != 'ok': verdict(False, 'kernel_info answered %s %s' % (r['content'].get('status'), when))
    st, out = run(kc, "%%snobol4\n OUTPUT = 'alive'")
    if st != 'ok' or out != 'alive\n': verdict(False, 'a one-line cell %s answered %r %r' % (when, st, out))
def watch(pid, limit_kb):
    while True:
        time.sleep(0.2)
        try: rss = int([l.split()[1] for l in open('/proc/%d/status' % pid) if l.startswith('VmRSS')][0])
        except Exception: return
        if rss > limit_kb: verdict(False, 'the kernel held %d MB on one listing of 200000 entries (the scope kills it at 1 GB)' % (rss // 1024))
def dbg(kc, cmd, args=None, timeout=30):
    seq = dbg.seq = getattr(dbg, 'seq', 0) + 1
    kc.session.send(kc.control_channel.socket, 'debug_request', {'type': 'request', 'command': cmd, 'seq': seq, 'arguments': args or {}})
    end = time.time() + timeout
    while time.time() < end:
        try: m = kc.control_channel.get_msg(timeout=1)
        except Exception: continue
        if m['msg_type'] == 'debug_reply' and m['content'].get('request_seq') == seq: return m['content']
    return None
def stopped(kc, timeout=30):
    end = time.time() + timeout
    while time.time() < end:
        try: m = kc.get_iopub_msg(timeout=1)
        except Exception: continue
        if m['msg_type'] == 'debug_event' and m['content'].get('event') == 'stopped': return True
    return False
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    for cmd, args in [('initialize', {'adapterID': 'x'}), ('attach', {})]: dbg(kc, cmd, args)
    path = (dbg(kc, 'dumpCell', {'code': CODE}) or {}).get('body', {}).get('sourcePath')
    if not path: verdict(False, 'the notebook debugger did not dump the cell')
    dbg(kc, 'setBreakpoints', {'source': {'path': path}, 'breakpoints': [{'line': 4}]})
    dbg(kc, 'configurationDone', {})
    kc.execute(CODE)
    if not stopped(kc): verdict(False, 'the cell did not stop at its breakpoint')
    fr = (dbg(kc, 'stackTrace', {'threadId': 1}) or {}).get('body', {}).get('stackFrames', [{'id': 1}])[0]['id']
    sc = (dbg(kc, 'scopes', {'frameId': fr}) or {}).get('body', {}).get('scopes', [])
    gv = ((dbg(kc, 'variables', {'variablesReference': sc[0]['variablesReference']}) or {}).get('body', {}) or {}).get('variables', [])
    t = [x for x in gv if x['name'] == 'T']
    if not t: verdict(False, 'T is not listed at the breakpoint')
    old_t, old_scope = t[0]['variablesReference'], sc[0]['variablesReference']
    dbg(kc, 'continue', {'threadId': 1})
    alive(km, kc, 'after the resume, before the stale requests')
    for label, cmd, args in [('a child of T', 'variables', {'variablesReference': old_t}), ('the scope', 'variables', {'variablesReference': old_scope}), ('the frame', 'evaluate', {'expression': 'T', 'frameId': fr, 'context': 'watch'})]:
        r = dbg(kc, cmd, args, timeout=30)
        if r is None: verdict(False, 'a stale %s got no answer in 30 s after the cell ended' % label)
        if not km.is_alive(): verdict(False, 'the kernel died answering a stale %s' % label)
    alive(km, kc, 'after the stale requests on an ended cell')
    st, out = run(kc, "%%snobol4\n OUTPUT = 'again'")
    if st != 'ok' or out != 'again\n': verdict(False, 'a new cell answered %r %r' % (st, out))
    verdict(True, 'stale references from a stop are answered after the resume and the end of the cell, and the kernel answers kernel_info and cells after them')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
