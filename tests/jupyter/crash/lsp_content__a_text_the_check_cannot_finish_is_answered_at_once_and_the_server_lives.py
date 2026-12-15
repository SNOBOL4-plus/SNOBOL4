#!/usr/bin/env python3
# lsp_content: scrip --lsp is single threaded and every request of a document waits for the document's check. A text the check cannot finish
# (here an Icon source of 200,000 commas in one call, which the front end takes past its CPU bound) was never cached: documentSymbol, hover and
# completion each ran the whole bounded check again, 30 s of CPU each, so the server answered nothing for minutes. The check that does not finish
# is now cached as a refusal of that text: the first request waits the bound, the later ones answer at once. Run: python3 -P THIS_FILE ROOT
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
    s = Lsp()
    uri = 'file:///scratch/commas.icn'
    text = 'procedure main();\n  f(' + ','.join(['1'] * 200000) + ');\nend;\n'
    s.msg({'jsonrpc': '2.0', 'method': 'textDocument/didOpen', 'params': {'textDocument': {'uri': uri, 'languageId': 'icon', 'version': 1, 'text': text}}})
    td = {'uri': uri}
    t0 = time.time()
    for m, p in (('documentSymbol', {}), ('hover', {'position': {'line': 1, 'character': 3}}), ('completion', {'position': {'line': 1, 'character': 3}}), ('semanticTokens/full', {})):
        t1 = time.time()
        try: s.req('textDocument/' + m, dict(p, textDocument=td), 35)
        except Hung: verdict(False, '%s got no reply in 35 s (%.0f s in)' % (m, time.time() - t0))
        except EOFError as e: verdict(False, '%s: %s' % (m, e))
        if time.time() - t0 > 60: verdict(False, 'the requests took %.0f s together: a text the check cannot finish is checked again for each' % (time.time() - t0))
    s.msg({'jsonrpc': '2.0', 'method': 'textDocument/didOpen', 'params': {'textDocument': {'uri': 'file:///scratch/ok.icn', 'languageId': 'icon', 'version': 1, 'text': 'procedure main();\n  write(1);\nend\n'}}})
    r = s.req('textDocument/documentSymbol', {'textDocument': {'uri': 'file:///scratch/ok.icn'}})
    names = [x.get('name') for x in (r.get('result') or [])]
    if 'main' not in names: verdict(False, 'after the attack a small document answered %r' % names)
    verdict(True, 'four requests of an unfinishable text answered in %.0f s and the next document was served' % (time.time() - t0))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
