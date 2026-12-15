import json, os, queue, subprocess, sys, threading, time
ROOT = os.path.abspath(sys.argv[1])
NAME = 'ide__a_program_of_500_procedures_is_answered_within_30_s_a_request'
N, URI = 500, 'file:///crash/many.icn'
TEXT = ''.join('procedure p%d(a, b); local c; c := a + b; return p%d(c, a); end\n' % (i, (i + 1) % N) for i in range(N)) + 'procedure main(); write(p0(1, 2)); end\n'
def frame(o): b = json.dumps(o).encode(); return b'Content-Length: %d\r\n\r\n' % len(b) + b
p = subprocess.Popen(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=1G', '-p', 'MemorySwapMax=0', ROOT + '/scrip', '--lsp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
q = queue.Queue()
def reader():
    f = p.stdout
    while True:
        h = {}
        while True:
            l = f.readline()
            if not l: q.put(None); return
            if not l.strip(): break
            k, _, v = l.decode().partition(':'); h[k.strip().lower()] = v.strip()
        q.put(json.loads(f.read(int(h['content-length']))))
threading.Thread(target=reader, daemon=True).start()
def verdict(ok, why):
    try: p.kill(); p.wait(5)
    except Exception: pass
    print(('PASS ' if ok else 'FAIL ') + NAME + ': ' + why); sys.exit(0 if ok else 1)
def ask(i, method, params):
    t0 = time.time()
    p.stdin.write(frame({'jsonrpc': '2.0', 'id': i, 'method': method, 'params': params})); p.stdin.flush()
    while True:
        try: r = q.get(timeout=max(0.1, 30 - (time.time() - t0)))
        except queue.Empty: verdict(False, '%s got no reply within 30 s' % method)
        if r is None: verdict(False, 'scrip --lsp died during %s' % method)
        if r.get('id') == i: return time.time() - t0
ask(1, 'initialize', {'processId': None, 'capabilities': {}})
p.stdin.write(frame({'jsonrpc': '2.0', 'method': 'textDocument/didOpen', 'params': {'textDocument': {'uri': URI, 'languageId': 'icon', 'version': 1, 'text': TEXT}}})); p.stdin.flush()
pos = {'textDocument': {'uri': URI}, 'position': {'line': 0, 'character': 11}}
took = []
for i, m in enumerate(['references', 'codeLens', 'hover', 'semanticTokens/full', 'documentHighlight']):
    took.append('%s %.1f s' % (m, ask(10 + i, 'textDocument/' + m, dict(pos, context={'includeDeclaration': True}))))
ask(99, 'shutdown', None)
verdict(True, 'every request answered within 30 s: ' + ', '.join(took))
