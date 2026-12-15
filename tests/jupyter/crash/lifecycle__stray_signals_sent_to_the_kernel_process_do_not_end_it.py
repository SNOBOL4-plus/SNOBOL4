#!/usr/bin/env python3
# lifecycle: a signal sent to the kernel process (a terminal's Ctrl-C or hangup that reached its process group, a stray SIGUSR1 or SIGALRM) ended it, as
# did the signals that dump core. The kernel takes them as no-ops (a handler, so that the session and the cells it starts keep the default and an
# interrupt still reaches a cell). SIGTERM and SIGKILL still end it. Run: python3 -P THIS_FILE ROOT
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
def alive(km, kc, when):
    if not km.is_alive(): verdict(False, 'the kernel process died ' + when)
    try: r = kc.kernel_info(reply=True, timeout=30)
    except Exception as e: verdict(False, 'no kernel_info reply in 30 s ' + when)
    if r['content'].get('status') != 'ok': verdict(False, 'kernel_info answered %s %s' % (r['content'].get('status'), when))
    st, out = run(kc, "%%snobol4\n OUTPUT = 'alive'")
    if st != 'ok' or out != 'alive\n': verdict(False, 'a one-line cell %s answered %r %r' % (when, st, out))

import queue
def reply_for(kc, mid, t):
    end = time.time() + t
    while time.time() < end:
        try: m = kc.get_shell_msg(timeout=0.5)
        except queue.Empty: continue
        if m['parent_header'].get('msg_id') == mid: return m
    return None
SIGS = ['SIGINT', 'SIGHUP', 'SIGQUIT', 'SIGUSR1', 'SIGUSR2', 'SIGALRM', 'SIGPROF', 'SIGVTALRM', 'SIGIO', 'SIGXCPU', 'SIGXFSZ', 'SIGSYS']
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    pid = km.provisioner.process.pid
    for name in SIGS:
        os.kill(pid, getattr(signal, name))
        time.sleep(0.3)
        if not km.is_alive(): verdict(False, 'the kernel process died of %s sent while it was idle' % name)
    alive(km, kc, 'after %d signals sent while it was idle' % len(SIGS))
    loop = kc.execute('%%icon\nprocedure main(); repeat { }; end')
    time.sleep(2)
    for name in SIGS:
        os.kill(pid, getattr(signal, name))
        time.sleep(0.3)
        if not km.is_alive(): verdict(False, 'the kernel process died of %s sent while a cell was busy' % name)
    km.interrupt_kernel()
    if reply_for(kc, loop, 20) is None: verdict(False, 'the busy cell took no interrupt_request after the signals')
    alive(km, kc, 'after %d signals sent while a cell was busy' % len(SIGS))
    verdict(True, 'the kernel survived %d signals idle and busy, and an interrupt_request still ended the cell' % len(SIGS))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
