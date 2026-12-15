import json, os, subprocess, sys, time
ROOT = os.path.abspath(sys.argv[1])
WHAT = "Content-Length 2**64-1 and 2**64-2"
def frame(o): b = json.dumps(o).encode(); return b'Content-Length: %d\r\n\r\n' % len(b) + b
ATTACK = b'Content-Length: 18446744073709551615\r\n\r\n{}' + b'Content-Length: 18446744073709551614\r\n\r\n{}'
p = subprocess.Popen(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=1G', ROOT + '/scrip', '--lsp'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
MSG = frame({'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'processId': None, 'capabilities': {}}}) + ATTACK + frame({'jsonrpc': '2.0', 'id': 2, 'method': 'shutdown'}) + frame({'jsonrpc': '2.0', 'method': 'exit'})
try: out, _ = p.communicate(MSG, timeout=60)
except subprocess.TimeoutExpired:
    p.kill(); p.wait(); print('FAIL ide__a_content_length_past_any_buffer_is_skipped_and_the_next_message_answered: scrip --lsp hung after ' + WHAT); sys.exit(1)
if b'"id":2,"result":null' in out.replace(b' ', b'') and p.returncode == 0: print('PASS ide__a_content_length_past_any_buffer_is_skipped_and_the_next_message_answered: scrip --lsp answered shutdown after ' + WHAT); sys.exit(0)
print('FAIL ide__a_content_length_past_any_buffer_is_skipped_and_the_next_message_answered: scrip --lsp died (rc %d) or left shutdown unanswered after ' % p.returncode + WHAT); sys.exit(1)
