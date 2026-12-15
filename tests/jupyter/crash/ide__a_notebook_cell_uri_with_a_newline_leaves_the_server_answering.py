import json, os, subprocess, sys
ROOT = os.path.abspath(sys.argv[1])
NAME = 'ide__a_notebook_cell_uri_with_a_newline_leaves_the_server_answering'
def frame(o): b = json.dumps(o).encode(); return b'Content-Length: %d\r\n\r\n' % len(b) + b
NB = 'file:///crash/a.ipynb'
def attack(cell):
    return [{'jsonrpc': '2.0', 'method': 'notebookDocument/didOpen', 'params': {'notebookDocument': {'uri': NB, 'notebookType': 'jupyter-notebook', 'version': 1, 'cells': [{'kind': 2, 'document': cell}]}, 'cellTextDocuments': [{'uri': cell, 'languageId': 'icon', 'version': 1, 'text': 'procedure main(); write(1); end\n'}]}},
        {'jsonrpc': '2.0', 'method': 'notebookDocument/didChange', 'params': {'notebookDocument': {'uri': NB, 'version': 2}, 'change': {'cells': {'structure': {'array': {'start': 0, 'deleteCount': 0, 'cells': []}}}}}},
        {'jsonrpc': '2.0', 'method': 'notebookDocument/didClose', 'params': {'notebookDocument': {'uri': NB}, 'cellTextDocuments': [{'uri': cell}]}}]
MSGS = [{'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'processId': None, 'capabilities': {}}}] + attack('cell\n') + attack('\n\n7')
MSGS += [{'jsonrpc': '2.0', 'method': 'notebookDocument/didOpen', 'params': {'notebookDocument': {'uri': NB, 'notebookType': 'jupyter-notebook', 'version': 1, 'cells': []}, 'cellTextDocuments': []}},
    {'jsonrpc': '2.0', 'method': 'textDocument/didChange', 'params': {'textDocument': {'uri': NB, 'version': 2}, 'contentChanges': [{'text': '\n\n7\n2\t0\t99\tx\n'}]}},
    {'jsonrpc': '2.0', 'method': 'notebookDocument/didChange', 'params': {'notebookDocument': {'uri': NB, 'version': 3}, 'change': {'cells': {'structure': {'array': {'start': 0, 'deleteCount': 0, 'cells': []}}}}}},
    {'jsonrpc': '2.0', 'id': 2, 'method': 'shutdown'}, {'jsonrpc': '2.0', 'method': 'exit'}]
p = subprocess.Popen(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=1G', ROOT + '/scrip', '--lsp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
try: out, _ = p.communicate(b''.join(frame(m) for m in MSGS), timeout=60)
except subprocess.TimeoutExpired:
    p.kill(); p.wait(); print('FAIL ' + NAME + ': scrip --lsp hung'); sys.exit(1)
if b'"id":2,"result":null' in out.replace(b' ', b'') and p.returncode == 0: print('PASS ' + NAME + ': scrip --lsp answered shutdown after cells named cell\\n and \\n\\n7 and a notebook text replaced by didChange'); sys.exit(0)
print('FAIL ' + NAME + ': scrip --lsp died (rc %d) or left shutdown unanswered' % p.returncode); sys.exit(1)
