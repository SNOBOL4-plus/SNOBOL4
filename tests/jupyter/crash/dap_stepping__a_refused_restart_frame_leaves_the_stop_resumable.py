#!/usr/bin/env python3
# dap_stepping (DEVELOPER-12, jupyter-crash-dap-stepping): on the file road, a restartFrame the engine refuses (it restarts only the stopped goal, and only at its exit)
# left the adapter believing the program ran: every later continue, next and stepIn was refused "the program is not stopped" for ever, and the program stayed at its stop.
# The adapter must keep the stop after a refused resume and answer the continue. Header and the pipe helpers are dap_standalone's; run: python3 -P THIS_FILE ROOT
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
CUR = [0]
def wait(pred, timeout):
    end = time.time() + timeout
    while True:
        while CUR[0] < len(MSGS):
            m = MSGS[CUR[0]]; CUR[0] += 1
            if pred(m): return m
        if time.time() > end: return None
        pump(0.1)
def response(q, timeout): return wait(lambda m: m.get('type') == 'response' and m.get('request_seq') == q, timeout)
def stopped(timeout): return wait(lambda m: m.get('type') == 'event' and m.get('event') in ('stopped', 'terminated', 'exited'), timeout)
try:
    prog = SCRATCH + '/rf.icn'
    open(prog, 'w').write('procedure f(n)\n  local k;\n  k := n * 2;\n  write(k);\n  return k;\nend\nprocedure main()\n  f(3);\n  write("end");\nend\n')
    response(send('initialize', {'adapterID': 'w'}), 30)
    send('launch', {'program': prog, 'stopOnEntry': True})
    q = send('setBreakpoints', {'source': {'path': prog}, 'breakpoints': [{'line': 3}]}); response(q, 30)
    response(send('configurationDone'), 30)
    first = stopped(30)
    if first is None or first.get('event') != 'stopped': verdict(False, 'no first stop at the entry of the program')
    st = response(send('stackTrace', {'threadId': 1}), 30)
    frames = ((st or {}).get('body') or {}).get('stackFrames') or []
    if not frames: verdict(False, 'no stack at the stop')
    r = response(send('restartFrame', {'frameId': frames[0]['id']}), 30)
    if r is None: verdict(False, 'restartFrame got no reply in 30 s')
    if r.get('success'): verdict(True, 'restartFrame was accepted: nothing to refuse here')
    r = response(send('continue', {'threadId': 1}), 30)
    if r is None: verdict(False, 'continue after a refused restartFrame got no reply in 30 s')
    if not r.get('success'): verdict(False, 'continue after a refused restartFrame is refused "%s": the stop never resumes' % r.get('message'))
    end = stopped(30)
    if end is None: verdict(False, 'the program neither ended nor stopped again after the continue')
    verdict(True, 'a refused restartFrame kept the stop, and the continue that followed ran the program to its end (%s)' % end.get('event'))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
