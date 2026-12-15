import json, os, subprocess, sys
ROOT = os.path.abspath(sys.argv[1])
NAME = 'ide__a_notebook_splice_past_the_end_leaves_the_server_answering'
def frame(o): b = json.dumps(o).encode(); return b'Content-Length: %d\r\n\r\n' % len(b) + b
NB, N = 'file:///crash/many.ipynb', 1100
CELLS = [{'kind': 2, 'document': 'vscode-notebook-cell:/crash/many.ipynb#C%d' % i} for i in range(N)]
MSGS = [{'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'processId': None, 'capabilities': {}}},
    {'jsonrpc': '2.0', 'method': 'notebookDocument/didOpen', 'params': {'notebookDocument': {'uri': NB, 'notebookType': 'jupyter-notebook', 'version': 1, 'cells': CELLS}, 'cellTextDocuments': []}},
    {'jsonrpc': '2.0', 'method': 'notebookDocument/didChange', 'params': {'notebookDocument': {'uri': NB, 'version': 2}, 'change': {'cells': {'structure': {'array': {'start': N, 'deleteCount': 9223372036854774784, 'cells': []}}}}}},
    {'jsonrpc': '2.0', 'id': 2, 'method': 'shutdown'}, {'jsonrpc': '2.0', 'method': 'exit'}]
p = subprocess.Popen(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=1G', '-p', 'MemorySwapMax=0', ROOT + '/scrip', '--lsp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
try: out, _ = p.communicate(b''.join(frame(m) for m in MSGS), timeout=60)
except subprocess.TimeoutExpired:
    p.kill(); p.wait(); print('FAIL ' + NAME + ': scrip --lsp hung'); sys.exit(1)
if b'"id":2,"result":null' in out.replace(b' ', b'') and p.returncode == 0: print('PASS ' + NAME + ': scrip --lsp answered shutdown after a splice at cell 1100 of 1100 deleting 2^63-1024 cells'); sys.exit(0)
print('FAIL ' + NAME + ': scrip --lsp died (rc %d) or left shutdown unanswered after a splice deleting 2^63-1024 cells' % p.returncode); sys.exit(1)
