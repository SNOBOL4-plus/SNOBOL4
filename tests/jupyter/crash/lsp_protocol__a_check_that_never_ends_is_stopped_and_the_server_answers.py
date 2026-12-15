#!/usr/bin/env python3
# lsp_protocol: a document whose check never ends in reasonable time ($define chains that double at each step, 2^25 words) kept the single-threaded server
# inside the check for its 30 s CPU limit and then again for the next check of the same message: no reply within 30 s. A message's checks are bounded as a whole
# (15 s) and the stopped check is answered as a refusal, cached so that the next request of the document does not run it again.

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
    uri = 'file://' + SCRATCH + '/g.icn'
    text = "$define A B B\n$define B C C\n$define C D D\n$define D E E\n$define E F F\n$define F G G\n$define G H H\n$define H I I\n$define I J J\n$define J K K\n$define K L L\n$define L M M\n$define M N N\n$define N O O\n$define O P P\n$define P Q Q\n$define Q R R\n$define R S S\n$define S T T\n$define T U U\n$define U V V\n$define V W W\n$define W X X\n$define X Y Y\n$define Y Z Z\n" + 'procedure main(); A end\n'
    opendoc(uri, 'icon', text)
    t1 = time.time()
    r = ask(2, 'textDocument/documentSymbol', {'textDocument': {'uri': uri}}, 30)
    if r is None: verdict(False, 'no reply to documentSymbol within 30 s while a check never ends')
    d1 = time.time() - t1
    t2 = time.time()
    r = ask(3, 'textDocument/hover', {'textDocument': {'uri': uri}, 'position': {'line': 0, 'character': 9}}, 30)
    if r is None: verdict(False, 'no reply to hover within 30 s after the first request was answered (%.1f s)' % d1)
    if P.poll() is not None: verdict(False, 'the server died')
    uri2 = 'file://' + SCRATCH + '/ok.icn'
    opendoc(uri2, 'icon', 'procedure main();\nwrite(1);\nend\n')
    r = ask(4, 'textDocument/documentSymbol', {'textDocument': {'uri': uri2}}, 30)
    if r is None: verdict(False, 'no reply to the next request on another document')
    verdict(True, 'first request %.1f s, second %.1f s, a request on another document answered' % (d1, time.time() - t2))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
