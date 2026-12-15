#!/usr/bin/env python3
# lsp_protocol: a document that includes an endless file (/dev/zero) made the check child read for ever; the single-threaded server waited on it and
# answered nothing for 30 s CPU, so no request got a reply. The include reader now takes regular files only, and the server bounds a whole message's checks.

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
    t0 = time.time()
    ask(1, 'initialize', {'processId': None, 'capabilities': {}}, 30)
    send({'jsonrpc': '2.0', 'method': 'initialized', 'params': {}})
    docs = [('file://' + SCRATCH + '/e.sno', 'snobol4', "-INCLUDE '/dev/zero'\n  X = 1\nEND\n"), ('file://' + SCRATCH + '/e.icn', 'icon', '$include "/dev/zero"\nprocedure main();\nend\n')]
    n = 1
    for uri, lang, text in docs:
        opendoc(uri, lang, text)
        n += 1
        t1 = time.time()
        r = ask(n, 'textDocument/documentSymbol', {'textDocument': {'uri': uri}}, 30)
        if r is None: verdict(False, 'no reply to documentSymbol within 30 s on a ' + lang + ' document that includes /dev/zero')
        if P.poll() is not None: verdict(False, 'the server died')
    uri = 'file://' + SCRATCH + '/ok.icn'
    opendoc(uri, 'icon', 'procedure main();\nwrite(1);\nend\n')
    r = ask(n + 1, 'textDocument/documentSymbol', {'textDocument': {'uri': uri}}, 30)
    if r is None: verdict(False, 'no reply to the next request')
    verdict(True, 'both documents answered and the next request answered in %.1f s in all' % (time.time() - t0))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
