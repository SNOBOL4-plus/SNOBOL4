#!/usr/bin/env python3
# lsp_edits: a Rebus document of one megabyte. The Rebus lexer's next_is_continuation rescans the whole buffer from its first byte at every newline
# that ends a statement, so the cost grows as lines times bytes: a 1 MB document takes minutes to check, and a hover on it got no reply in 110 s
# (64 KB 5.7 s, 128 KB 16.6 s, 256 KB 32 s on the same tree). A hover must be answered in 30 s whatever the document. Run: python3 -P THIS_FILE ROOT
import os, sys, time, signal, json, queue, threading, subprocess
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
URI = 'file:///scratch/big_rebus.reb'
DOC = 'function main()\n' + 'OUTPUT := 1 + 2\n' * 90000 + 'end\n'
PROC = []
def tree(pid):
    out = [pid]
    try:
        for t in os.listdir('/proc/%d/task' % pid):
            for c in open('/proc/%d/task/%s/children' % (pid, t)).read().split(): out += tree(int(c))
    except OSError: pass
    return out
def kill_all():
    for p in [q for p in PROC for q in tree(p.pid)]:
        try: os.kill(p, signal.SIGKILL)
        except OSError: pass
def verdict(ok, why):
    print(('PASS ' if ok else 'FAIL ') + NAME + ': ' + why, flush=True)
    kill_all()
    os._exit(0 if ok else 1)
class LSP:
    def __init__(self):
        self.p = subprocess.Popen([ROOT + '/scrip', '--lsp', '--stdio'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=ROOT)
        PROC.append(self.p)
        self.q = queue.Queue()
        self.nid = 0
        threading.Thread(target=self._rd, daemon=True).start()
    def _rd(self):
        f = self.p.stdout
        while True:
            h = b''
            while not h.endswith(b'\r\n\r\n'):
                c = f.read(1)
                if not c:
                    self.q.put(None); return
                h += c
            n = int([l for l in h.split(b'\r\n') if l.lower().startswith(b'content-length')][0].split(b':')[1])
            body = f.read(n)
            if len(body) < n:
                self.q.put(None); return
            self.q.put(json.loads(body))
    def send(self, obj):
        b = json.dumps(obj).encode()
        try: self.p.stdin.write(b'Content-Length: %d\r\n\r\n' % len(b) + b); self.p.stdin.flush()
        except (BrokenPipeError, OSError): pass
    def note(self, method, params): self.send({'jsonrpc': '2.0', 'method': method, 'params': params})
    def req(self, method, params, timeout=30):
        self.nid += 1
        i = self.nid
        self.send({'jsonrpc': '2.0', 'id': i, 'method': method, 'params': params})
        end = time.time() + timeout
        while True:
            left = end - time.time()
            if left <= 0: return 'TIMEOUT', None
            try: m = self.q.get(timeout=left)
            except queue.Empty: return 'TIMEOUT', None
            if m is None: return 'EOF', None
            if m.get('id') == i and ('result' in m or 'error' in m): return 'OK', m
try:
    if not os.path.exists(ROOT + '/scrip'): verdict(False, 'no scrip under %s' % ROOT)
    lsp = LSP()
    st, _ = lsp.req('initialize', {'capabilities': {}})
    if st != 'OK': verdict(False, 'initialize got no reply (%s)' % st)
    lsp.note('initialized', {})
    lsp.note('textDocument/didOpen', {'textDocument': {'uri': URI, 'languageId': 'rebus', 'version': 1, 'text': DOC}})
    t0 = time.time()
    st, _ = lsp.req('textDocument/hover', {'textDocument': {'uri': URI}, 'position': {'line': 5, 'character': 2}}, timeout=30)
    if st != 'OK': verdict(False, 'no hover reply in 30 s on a 1 MB Rebus document (%s, %.0f s)' % (st, time.time() - t0))
    if lsp.p.poll() is not None: verdict(False, 'scrip --lsp died after the hover (rc %s)' % lsp.p.returncode)
    verdict(True, 'the hover on a 1 MB Rebus document was answered in %.1f s' % (time.time() - t0))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
