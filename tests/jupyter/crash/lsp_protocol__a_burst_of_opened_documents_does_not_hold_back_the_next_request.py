#!/usr/bin/env python3
# lsp_protocol: a client that opens thousands of documents in one burst and then asks for something: the server ran the diagnostics check of every opened document
# (about 50 ms each) before it answered the request, so the request got no reply within 30 s. The flush before a request is bounded (5 s) and the rest stay pending.
# Run: python3 -P THIS_FILE ROOT
import json, os, select, shutil, signal, subprocess, sys, tempfile, time
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
SCRATCH = tempfile.mkdtemp(prefix='crash-', dir=os.path.join(ROOT, '.scratch') if os.path.isdir(os.path.join(ROOT, '.scratch')) else None)
P = subprocess.Popen([ROOT + '/scrip', '--lsp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, start_new_session=True, cwd=SCRATCH)
BUF, MSGS = [b''], []
def verdict(ok, why):
    print(('PASS ' if ok else 'FAIL ') + NAME + ': ' + why, flush=True)
    try: os.killpg(P.pid, signal.SIGKILL)
    except OSError: pass
    try: P.kill()
    except OSError: pass
    shutil.rmtree(SCRATCH, ignore_errors=True)
    os._exit(0 if ok else 1)
def send(m):
    b = json.dumps(m).encode()
    try: P.stdin.write(b'Content-Length: %d\r\n\r\n' % len(b) + b); P.stdin.flush()
    except OSError: pass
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
def reply(i, timeout):
    end = time.time() + timeout
    while time.time() < end:
        for m in MSGS:
            if m.get('id') == i and ('result' in m or 'error' in m): return m
        pump(0.1)
    for m in MSGS:
        if m.get('id') == i and ('result' in m or 'error' in m): return m
def ask(i, method, params, timeout=30):
    send({'jsonrpc': '2.0', 'id': i, 'method': method, 'params': params})
    return reply(i, timeout)
def opendoc(uri, lang, text):
    send({'jsonrpc': '2.0', 'method': 'textDocument/didOpen', 'params': {'textDocument': {'uri': uri, 'languageId': lang, 'version': 1, 'text': text}}})

try:
    ask(1, 'initialize', {'processId': None, 'capabilities': {}}, 30)
    send({'jsonrpc': '2.0', 'method': 'initialized', 'params': {}})
    for i in range(6000):
        opendoc('file://%s/d%d.icn' % (SCRATCH, i), 'icon', 'procedure main()\n  write(%d)\nend\n' % i)
    uri = 'file://' + SCRATCH + '/probe.icn'
    opendoc(uri, 'icon', 'procedure main()\nwrite(1)\nend\n')
    t = time.time()
    r = ask(2, 'textDocument/documentSymbol', {'textDocument': {'uri': uri}}, 30)
    if r is None: verdict(False, 'no reply to documentSymbol within 30 s after a burst of 6000 opened documents')
    if P.poll() is not None: verdict(False, 'the server died')
    d = time.time() - t
    r = ask(3, 'textDocument/documentSymbol', {'textDocument': {'uri': uri}}, 30)
    if r is None: verdict(False, 'no reply to the second request')
    verdict(True, 'the request after a burst of 6000 opened documents was answered in %.1f s' % d)
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
