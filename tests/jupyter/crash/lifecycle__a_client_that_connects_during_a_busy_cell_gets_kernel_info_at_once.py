#!/usr/bin/env python3
# lifecycle: a client that connects while a cell is busy (a Lab reloaded in the browser) asks kernel_info on the shell and waits for the reply. The
# kernel served no shell message during a cell, so a busy cell left every new client at `connecting` until it ended (for ever, for a loop). The kernel
# answers kernel_info at once and holds every other shell message for after the cell. Run: python3 -P THIS_FILE ROOT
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
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    busy = kc.execute('%%icon\nprocedure main(); system("sleep 6"); write("busy done"); end')
    time.sleep(2)
    kc.stop_channels()
    kc2 = km.client()
    kc2.start_channels()
    t0 = time.time()
    mi = kc2.kernel_info()
    r = reply_for(kc2, mi, 10)
    if r is None: verdict(False, 'a client that connected while a cell was busy got no kernel_info reply in 10 s')
    if r['content'].get('status') != 'ok' or 'language_info' not in r['content']: verdict(False, 'kernel_info while busy answered %r' % r['content'].get('status'))
    secs = time.time() - t0
    me = kc2.execute("%%snobol4\n OUTPUT = 'queued'")
    got = reply_for(kc2, me, 30)
    if got is None: verdict(False, 'a cell sent while another was busy was not run after it (no reply in 30 s)')
    if got['content'].get('status') != 'ok': verdict(False, 'the queued cell answered %r' % got['content'].get('status'))
    loop = kc2.execute('%%icon\nprocedure main(); repeat { }; end')
    time.sleep(1)
    again = kc2.execute("%%snobol4\n OUTPUT = 'after the loop'")
    mi2 = kc2.kernel_info()
    if reply_for(kc2, mi2, 10) is None: verdict(False, 'no kernel_info reply in 10 s while a loop ran')
    km.interrupt_kernel()
    if reply_for(kc2, loop, 20) is None: verdict(False, 'the loop was busy 20 s after an interrupt')
    if reply_for(kc2, again, 20) is None: verdict(False, 'a cell queued behind an interrupted cell got no reply in 20 s (neither run nor aborted)')
    alive(km, kc2, 'after a kernel_info and cells sent while a cell was busy')
    verdict(True, 'a client connecting during a busy cell got kernel_info in %.1f s, its cell ran after it, and a cell queued behind an interrupted one was answered' % secs)
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
