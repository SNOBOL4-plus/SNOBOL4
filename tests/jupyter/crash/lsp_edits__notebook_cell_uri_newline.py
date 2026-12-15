#!/usr/bin/env python3
# lsp_edits: a notebook whose cell's document uri holds a newline. The Lab never sends one, but a client may. Before the cure the
# notebook store (lsp_notebook.c nb_store, nb_load) wrote one line a cell and read it back line by line, so the newline split the
# record and the parse ran off the end: scrip --lsp died with SIGSEGV at the first request after the notebook opened. After the cure
# the store writes each uri with its length, and the server answers the hovers. Run: python3 -P THIS_FILE ROOT
import os, sys, time, signal, json, queue, threading, subprocess
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
CELL_URI = 'file:///scratch/cell1\n'
NB_URI = 'file:///scratch/nb_newline.ipynb'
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
def alive(lsp, when):
    if lsp.p.poll() is not None: verdict(False, 'scrip --lsp died %s (rc %s)' % (when, lsp.p.returncode))
    st, _ = lsp.req('textDocument/hover', {'textDocument': {'uri': CELL_URI}, 'position': {'line': 1, 'character': 3}})
    if st != 'OK': verdict(False, 'no hover reply in 30 s %s (%s)' % (when, st))
try:
    if not os.path.exists(ROOT + '/scrip'): verdict(False, 'no scrip under %s' % ROOT)
    lsp = LSP()
    st, _ = lsp.req('initialize', {'capabilities': {}})
    if st != 'OK': verdict(False, 'initialize got no reply (%s)' % st)
    lsp.note('initialized', {})
    lsp.note('notebookDocument/didOpen', {
        'notebookDocument': {'uri': NB_URI, 'notebookType': 'jupyter-notebook', 'version': 1,
                             'cells': [{'kind': 2, 'document': CELL_URI, 'executionSummary': {'executionOrder': 1}}]},
        'cellTextDocuments': [{'uri': CELL_URI, 'languageId': 'icon', 'version': 1, 'text': 'procedure main()\n  write("hi");\nend\n'}]})
    alive(lsp, 'after the notebook with the newline uri opened')
    alive(lsp, 'after a second request')
    verdict(True, 'the notebook opened with a cell uri holding a newline, and the server lived and answered its hovers')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
