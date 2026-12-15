#!/usr/bin/env python3
# lsp_content: documentLink of a SNOBOL4 text of 20,000 -INCLUDE lines. Each link converted its place with lsp_pos_to_off and lsp_off_to_pos, which
# read the text from its first byte, so the answer cost the links times the text and got no reply in 100 s. The links now convert through a cursor
# that goes on from the last place (lsp_pos_to_off_cur, lsp_off_to_pos_cur). Run: python3 -P THIS_FILE ROOT
import os, sys, time, signal, json, select, shutil, subprocess, tempfile
ROOT = os.path.abspath(sys.argv[1])
NAME = os.path.basename(__file__)[:-3]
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
def verdict(ok, why):
    print(('PASS ' if ok else 'FAIL ') + NAME + ': ' + why, flush=True)
    kill_all()
    os._exit(0 if ok else 1)
class Hung(Exception): pass
class Lsp:
    def __init__(self):
        want = os.path.realpath(ROOT + '/scrip')
        if not os.path.isfile(want):
            print('WRONG SERVER: no scrip at ' + want, flush=True); os._exit(2)
        self.p = subprocess.Popen([want, '--lsp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, cwd=ROOT)
        PIDS.append(self.p.pid)
        if os.path.realpath('/proc/%d/exe' % self.p.pid) != want:
            print('WRONG SERVER', flush=True); kill_all(); os._exit(2)
        self.buf = b''; self.id = 0
        self.req('initialize', {'processId': os.getpid(), 'rootUri': None, 'capabilities': {}})
        self.msg({'jsonrpc': '2.0', 'method': 'initialized', 'params': {}})
    def msg(self, o):
        b = json.dumps(o).encode()
        self.p.stdin.write(b'Content-Length: %d\r\n\r\n' % len(b) + b); self.p.stdin.flush()
    def read(self, end):
        while True:
            i = self.buf.find(b'\r\n\r\n')
            if i >= 0:
                n = int([l for l in self.buf[:i].decode('latin1').split('\r\n') if l.lower().startswith('content-length')][0].split(':')[1])
                if len(self.buf) >= i + 4 + n:
                    body = self.buf[i + 4:i + 4 + n]; self.buf = self.buf[i + 4 + n:]
                    return json.loads(body.decode('utf-8', 'replace'))
            r = end - time.time()
            if r <= 0 or not select.select([self.p.stdout], [], [], r)[0]: raise Hung()
            d = os.read(self.p.stdout.fileno(), 1 << 20)
            if not d: raise EOFError('the server closed its output, rc %s' % self.p.wait())
            self.buf += d
    def req(self, m, p, to=30):
        self.id += 1
        mine = self.id
        self.msg({'jsonrpc': '2.0', 'id': mine, 'method': m, 'params': p})
        end = time.time() + to
        while True:
            r = self.read(end)
            if r.get('id') == mine and 'method' not in r: return r


try:
    scratch = tempfile.mkdtemp(prefix='crash-links-', dir=os.path.join(ROOT, '.scratch') if os.path.isdir(os.path.join(ROOT, '.scratch')) else None)
    open(scratch + '/a.inc', 'w').write('X = 1\n')
    s = Lsp()
    uri = 'file://' + scratch + '/many.sno'
    n = 20000
    text = "-INCLUDE 'a.inc'\n" * n + '  OUTPUT = X\nEND\n'
    open(scratch + '/many.sno', 'w').write(text)
    s.msg({'jsonrpc': '2.0', 'method': 'textDocument/didOpen', 'params': {'textDocument': {'uri': uri, 'languageId': 'snobol4', 'version': 1, 'text': text}}})
    t0 = time.time()
    try: r = s.req('textDocument/documentLink', {'textDocument': {'uri': uri}}, 60)
    except Hung: verdict(False, 'documentLink of %d includes got no reply in 60 s' % n)
    except EOFError as e: verdict(False, 'documentLink: %s' % e)
    got = len(r.get('result') or [])
    s.msg({'jsonrpc': '2.0', 'method': 'textDocument/didOpen', 'params': {'textDocument': {'uri': 'file:///scratch/ok.icn', 'languageId': 'icon', 'version': 1, 'text': 'procedure main();\n  write(1);\nend\n'}}})
    r = s.req('textDocument/documentSymbol', {'textDocument': {'uri': 'file:///scratch/ok.icn'}})
    if 'main' not in [x.get('name') for x in (r.get('result') or [])]: verdict(False, 'after the attack a small document was not served')
    shutil.rmtree(scratch, ignore_errors=True)
    verdict(True, 'documentLink of %d includes answered %d links in %.0f s and the next document was served' % (n, got, time.time() - t0))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
