#!/usr/bin/env python3
# dap_standalone: a stop inside an evaluate (a failing goal evaluated at a Prolog stop with the omega exception filter set) left the evaluate request pending, and the adapter's 25 s
# deadline for an unanswered engine request ended the session of a client that merely stayed in that stop. A stop is no wedge: the session must outlive 28 s of it.
# Run: python3 -P THIS_FILE ROOT
import json, os, select, shutil, signal, subprocess, sys, tempfile, time
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
SCRATCH = tempfile.mkdtemp(prefix='crash-', dir=os.path.join(ROOT, '.scratch') if os.path.isdir(os.path.join(ROOT, '.scratch')) else None)
P = subprocess.Popen([ROOT + '/scrip', '--dap'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True, cwd=SCRATCH)
BUF, MSGS, SEQ = [b''], [], [0]
def verdict(ok, why):
    print(('PASS ' if ok else 'FAIL ') + NAME + ': ' + why)
    try: os.killpg(P.pid, signal.SIGKILL)
    except OSError: pass
    try: P.kill()
    except OSError: pass
    shutil.rmtree(SCRATCH, ignore_errors=True)
    sys.stdout.flush()
    os._exit(0 if ok else 1)
def send(cmd, args=None):
    SEQ[0] += 1
    m = {'seq': SEQ[0], 'type': 'request', 'command': cmd}
    if args is not None: m['arguments'] = args
    b = json.dumps(m).encode()
    try: P.stdin.write(b'Content-Length: %d\r\n\r\n' % len(b) + b); P.stdin.flush()
    except OSError: pass
    return SEQ[0]
def pump(t):
    r, _, _ = select.select([P.stdout], [], [], t)
    if not r: return
    d = os.read(P.stdout.fileno(), 65536)
    if not d: time.sleep(t); return
    BUF[0] += d
    while True:
        i = BUF[0].find(b'\r\n\r\n')
        if i < 0: return
        n = int(BUF[0][:i].split(b':')[1])
        if len(BUF[0]) < i + 4 + n: return
        MSGS.append(json.loads(BUF[0][i + 4:i + 4 + n]))
        BUF[0] = BUF[0][i + 4 + n:]
def wait(pred, timeout):
    end = time.time() + timeout
    while time.time() < end:
        for m in MSGS:
            if pred(m): return m
        pump(0.1)
    for m in MSGS:
        if pred(m): return m
def response(q, timeout): return wait(lambda m: m.get('type') == 'response' and m.get('request_seq') == q, timeout)
try:
    prog = SCRATCH + '/ok.pl'
    open(prog, 'w').write(':- initialization(main).\nmain :- X = f(1), write(X), nl.\n')
    response(send('initialize', {'adapterID': 'w'}), 30)
    wait(lambda m: m.get('event') == 'initialized', 10)
    send('launch', {'program': prog, 'stopOnEntry': True})
    send('configurationDone')
    if wait(lambda m: m.get('event') == 'stopped', 90) is None: verdict(False, 'the program did not stop at its entry (the witness cannot attack)')
    response(send('setExceptionBreakpoints', {'filters': ['omega']}), 30)
    q = send('evaluate', {'expression': 'foo(1)', 'frameId': 1, 'context': 'repl'})
    if wait(lambda m: m.get('event') == 'stopped' and m.get('seq', 0) > 0 and m.get('body', {}).get('reason') == 'fail', 30) is None: verdict(False, 'no stop on the failure inside the evaluate (the witness cannot attack)')
    wait(lambda m: False, 28)
    pump(0.1)
    r = response(q, 0.1)
    if r is not None and not r.get('success') and 'did not answer' in str(r.get('message')): verdict(False, 'the adapter ended the session of a client that stayed 28 s in a stop inside an evaluate: %s' % str(r)[:120])
    q = send('stackTrace', {'threadId': 1})
    s = response(q, 30)
    if s is None or not s.get('success'): verdict(False, 'no stack at the nested stop after 28 s: %s' % str(s)[:100])
    if P.poll() is not None: verdict(False, 'the adapter died')
    verdict(True, 'the session outlived 28 s inside a stop within an evaluate')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
