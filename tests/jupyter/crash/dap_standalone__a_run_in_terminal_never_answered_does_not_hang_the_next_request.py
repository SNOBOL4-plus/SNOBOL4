#!/usr/bin/env python3
# dap_standalone: a launch in the client's terminal whose runInTerminal the client never answers used to leave every later engine request unanswered for ever.
# The adapter must answer the next request (threads) within 30 s.
# Run: python3 -P THIS_FILE ROOT
import json, os, select, shutil, signal, subprocess, sys, tempfile, time
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
SCRATCH = tempfile.mkdtemp(prefix='crash-', dir=os.path.join(ROOT, '.scratch') if os.path.isdir(os.path.join(ROOT, '.scratch')) else None)
P = subprocess.Popen([ROOT + '/scrip', '--dap'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True, cwd=SCRATCH)
BUF, MSGS, SEQ = [b''], [], [0]
def verdict(ok, why):
    print(('PASS ' if ok else 'FAIL ') + NAME + ': ' + why, flush=True)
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
    prog = SCRATCH + '/ok.sno'
    open(prog, 'w').write("  OUTPUT = 'x'\nEND\n")
    response(send('initialize', {'adapterID': 'w', 'supportsRunInTerminalRequest': True}), 30)
    send('launch', {'program': prog, 'console': 'integratedTerminal'})
    asked = wait(lambda m: m.get('type') == 'request' and m.get('command') == 'runInTerminal', 10)
    if asked is None: verdict(False, 'the adapter never asked for runInTerminal')
    q = send('threads')
    r = response(q, 30)
    if r is None: verdict(False, 'no reply to threads within 30 s when runInTerminal was never answered')
    if P.poll() is not None: verdict(False, 'the adapter died')
    q = send('threads')
    if response(q, 30) is None: verdict(False, 'no reply to a second threads')
    verdict(True, 'threads answered although runInTerminal never was: ' + str(r.get('success')))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
