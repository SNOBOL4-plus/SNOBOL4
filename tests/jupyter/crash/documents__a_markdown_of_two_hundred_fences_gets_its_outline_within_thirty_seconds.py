#!/usr/bin/env python3
# documents: a SCRIPtix document of two hundred fences. The language server checks the whole document once for its diagnostics and
# every kind of the check looked up the fence of each line by a scan of the whole text, so the outline (documentSymbol) of two hundred
# fences came after more than a minute. Run: python3 -P THIS_FILE ROOT (see README.md).
import os, sys, time, signal, shutil, subprocess, tempfile, json, select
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
def start():
    want = os.path.realpath(ROOT + '/scrip')
    if not os.path.isfile(want):
        print('WRONG KERNEL: no scrip at ' + want, flush=True)
        os._exit(2)
    p = subprocess.Popen([want, '--lsp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    PIDS.append(p.pid)
    got = os.path.realpath('/proc/%d/exe' % p.pid)
    if got != want:
        print('WRONG KERNEL: ' + got, flush=True)
        kill_all()
        os._exit(2)
    return p
def send(p, obj):
    b = json.dumps(obj).encode()
    p.stdin.write(b'Content-Length: %d\r\n\r\n' % len(b) + b)
    p.stdin.flush()
def recv(p, timeout):
    fd = p.stdout.fileno()
    deadline = time.time() + timeout
    buf = b''
    while True:
        h = buf.find(b'\r\n\r\n')
        if h >= 0:
            head = buf[:h].decode('ascii', 'replace').split('\r\n')
            n = int([l.split(':', 1)[1] for l in head if l.lower().startswith('content-length')][0])
            if len(buf) >= h + 4 + n: return json.loads(buf[h + 4:h + 4 + n])
        left = deadline - time.time()
        if left <= 0: return None
        r, _, _ = select.select([fd], [], [], min(left, 0.5))
        if r:
            ch = os.read(fd, 65536)
            if not ch: return 'EOF'
            buf += ch
try:
    p = start()
    send(p, {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'processId': None, 'rootUri': None, 'capabilities': {}}})
    if recv(p, 30) is None: verdict(False, 'no initialize reply in 30 s')
    send(p, {'jsonrpc': '2.0', 'method': 'initialized', 'params': {}})
    uri = 'file://' + os.path.join(SCRATCH, 'doc.md')
    text = ''.join('```icon\nprocedure main();\nend\n```\n' for _ in range(200))
    send(p, {'jsonrpc': '2.0', 'method': 'textDocument/didOpen', 'params': {'textDocument': {'uri': uri, 'languageId': 'markdown', 'version': 1, 'text': text}}})
    send(p, {'jsonrpc': '2.0', 'id': 2, 'method': 'textDocument/documentSymbol', 'params': {'textDocument': {'uri': uri}}})
    t0 = time.time()
    while True:
        m = recv(p, max(0.1, 30 - (time.time() - t0)))
        if m is None: verdict(False, 'no outline in 30 s for a document of 200 fences (the server is busy)')
        if m == 'EOF': verdict(False, 'the server ended before it answered the outline')
        if m.get('id') == 2: break
    if p.poll() is not None: verdict(False, 'the server ended after the outline')
    verdict(True, 'the outline of a document of 200 fences came in %.1f s and the server lives' % (time.time() - t0))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
