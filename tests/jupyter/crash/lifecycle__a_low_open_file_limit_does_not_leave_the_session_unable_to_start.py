#!/usr/bin/env python3
# lifecycle: a kernel started under a low open-file limit (ulimit -n 64, a container or a launchd job) found fcntl(F_DUPFD, 100) failing, took its -1 for a file
# descriptor and every cell answered 'the session ended (exit 127)': kernel_info was fine and no cell could run. The session's pipes now take a copy at 8 when 100 is
# out of range. Run: python3 -P THIS_FILE ROOT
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
def start(spec='scrip', pre=None):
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
    km.start_kernel(cwd=SCRATCH, preexec_fn=pre) if pre else km.start_kernel(cwd=SCRATCH)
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
def alive(km, kc, when):
    if not km.is_alive(): verdict(False, 'the kernel process died ' + when)
    try: r = kc.kernel_info(reply=True, timeout=30)
    except Exception as e: verdict(False, 'no kernel_info reply in 30 s ' + when)
    if r['content'].get('status') != 'ok': verdict(False, 'kernel_info answered %s %s' % (r['content'].get('status'), when))
    st, out = run(kc, "%%snobol4\n OUTPUT = 'alive'")
    if st != 'ok' or out != 'alive\n': verdict(False, 'a one-line cell %s answered %r %r' % (when, st, out))

import resource
def lowfd():
    resource.setrlimit(resource.RLIMIT_NOFILE, (64, 64))
try:
    km, kc = start(pre=lowfd)
    dn, o = run(kc, "%%snobol4\n OUTPUT = 'low fds'\n", timeout=30)
    if dn != 'ok' or 'low fds' not in o: verdict(False, 'under an open-file limit of 64 a cell answered %r' % o[:80])
    dn, o = run(kc, "%%icon\nprocedure main(); write(\"icon too\"); end\n", timeout=30)
    if dn != 'ok' or 'icon too' not in o: verdict(False, 'under an open-file limit of 64 an icon cell answered %r' % o[:80])
    alive(km, kc, 'under an open-file limit of 64')
    verdict(True, 'a kernel under an open-file limit of 64 ran its cells')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
