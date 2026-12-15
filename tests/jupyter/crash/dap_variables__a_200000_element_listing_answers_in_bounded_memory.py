#!/usr/bin/env python3
# dap_variables: an unpaged variables request of a 200000-element array is answered within 30 s, and the kernel lives on and answers a
# cell after it. Before the cure the kernel's copy of each engine reply grew past 1 GB and the scope killed it. Run: python3 -P THIS_FILE ROOT
import os, sys, time, signal, shutil, subprocess, tempfile
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
SCRATCH = tempfile.mkdtemp(prefix='crash-', dir=os.path.join(ROOT, '.scratch') if os.path.isdir(os.path.join(ROOT, '.scratch')) else None)
PIDS = []
CODE = '\n'.join([
    '%%snobol4',
    ' X = 5',
    ' BIG = ARRAY(200000)',
    ' ROOT = TABLE()',
    ' CUR = ROOT',
    ' I = 0',
    ' CUR["self"] = ROOT',
    ' DEEP = TABLE()',
    ' CUR = DEEP',
    'LOOP CUR["c"] = TABLE()',
    ' CUR = CUR["c"]',
    ' I = I + 1',
    ' LT(I, 10000) :S(LOOP)',
    ' OUTPUT = I',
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
    dbg(kc, 'setBreakpoints', {'source': {'path': path}, 'breakpoints': [{'line': 14}]})
    dbg(kc, 'configurationDone', {})
    kc.execute(CODE)
    if not stopped(kc): verdict(False, 'the cell did not stop at its breakpoint')
    fr = (dbg(kc, 'stackTrace', {'threadId': 1}) or {}).get('body', {}).get('stackFrames', [{'id': 1}])[0]['id']
    sc = (dbg(kc, 'scopes', {'frameId': fr}) or {}).get('body', {}).get('scopes', [])
    gv = ((dbg(kc, 'variables', {'variablesReference': sc[0]['variablesReference']}) or {}).get('body', {}) or {}).get('variables', [])
    big = [x for x in gv if x['name'] == 'BIG']
    if not big: verdict(False, 'BIG is not listed at the breakpoint')
    import threading
    threading.Thread(target=watch, args=(km.provisioner.process.pid, 512 * 1024), daemon=True).start()
    t0 = time.time()
    r = dbg(kc, 'variables', {'variablesReference': big[0]['variablesReference']}, timeout=30)
    el = time.time() - t0
    if r is None: verdict(False, 'no reply to the listing of 200000 entries in 30 s')
    if not r.get('success'): verdict(False, 'the listing answered success false: %s' % r.get('message'))
    n = len(r.get('body', {}).get('variables', []))
    if not km.is_alive(): verdict(False, 'the kernel process died after the listing')
    dbg(kc, 'continue', {'threadId': 1})
    alive(km, kc, 'after the listing and the resume')
    verdict(True, 'the listing of 200000 entries answered %d entries in %.1f s, and the kernel answered kernel_info and a cell after it' % (n, el))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
