#!/usr/bin/env python3
# comm_history: a history_request search whose pattern is made of stars. The kernel's glob recursed once per star and backtracked:
# a pattern of a million stars overflowed the C stack and the kernel exited, and a pattern of stars between letters ran for ever,
# so no reply came and the kernel's shell was busy for good. Run: python3 -P THIS_FILE ROOT (see README.md).
import os, sys, time, signal, shutil, subprocess, tempfile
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
def start(spec='scrip'):
    want = os.path.realpath(ROOT + '/scrip')
    if not os.path.isfile(want):
        print('WRONG KERNEL: no scrip at ' + want, flush=True)
        os._exit(2)
    subprocess.run([want, '--kernel-install', SCRATCH + '/kernels'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    from jupyter_client import KernelManager
    from jupyter_client.kernelspec import KernelSpecManager
    ksm = KernelSpecManager()
    ksm.kernel_dirs = [SCRATCH + '/kernels']
    km = KernelManager(kernel_spec_manager=ksm, kernel_name=spec)
    km.start_kernel(cwd=SCRATCH)
    PIDS.append(km.provisioner.process.pid)
    got = os.path.realpath('/proc/%d/exe' % km.provisioner.process.pid)
    if got != want:
        print('WRONG KERNEL: ' + got, flush=True)
        kill_all()
        os._exit(2)
    kc = km.client()
    kc.start_channels()
    kc.wait_for_ready(timeout=30)
    return km, kc
def run(kc, code, timeout=30):
    out = []
    try: r = kc.execute_interactive(code, timeout=timeout, output_hook=lambda m: out.append(m['content'].get('text', '')) if m['msg_type'] == 'stream' else None)
    except Exception as e: return None, 'no reply in %d s (%s)' % (timeout, type(e).__name__)
    return r['content']['status'], ''.join(out)
def ask(kc, kind, content, timeout=30):
    m = kc.session.msg(kind, content)
    kc.shell_channel.send(m)
    deadline = time.time() + timeout
    while time.time() < deadline:
        try: r = kc.get_shell_msg(timeout=max(0.1, deadline - time.time()))
        except Exception: return None
        if r['parent_header'].get('msg_id') == m['header']['msg_id']: return r
    return None
def alive(km, kc, when):
    if not km.is_alive(): verdict(False, 'the kernel process died ' + when)
    try: r = kc.kernel_info(reply=True, timeout=30)
    except Exception as e: verdict(False, 'no kernel_info reply in 30 s ' + when)
    if r['content'].get('status') != 'ok': verdict(False, 'kernel_info answered %s %s' % (r['content'].get('status'), when))
    st, out = run(kc, "%%snobol4\n OUTPUT = 'alive'")
    if st != 'ok' or out != 'alive\n': verdict(False, 'a one-line cell %s answered %r %r' % (when, st, out))
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    run(kc, '%%icon\n' + 'a' * 60)
    attacks = [('a run of 1000000 stars', '*' * 1000000), ('stars between letters', '*a' * 25 + '*b')]
    for label, pat in attacks:
        r = ask(kc, 'history_request', {'hist_access_type': 'search', 'pattern': pat}, timeout=30)
        if r is None:
            if not km.is_alive(): verdict(False, 'the kernel process died on the search of %s' % label)
            verdict(False, 'no reply in 30 s to the search of %s (the shell is busy for ever)' % label)
        alive(km, kc, 'after the search of ' + label)
    verdict(True, 'both searches answered, and the kernel answers a kernel_info and a cell after them')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
