#!/usr/bin/env python3
# cells: an Icon cell that reads a 20000-character stdin answer must end, and an interrupt must end it if it does not (Lon 2026-12-15).
# kernel_core: the control. A fresh scrip --kernel answers kernel_info and a one-line cell, and dies when shut down. Every witness of this
# folder ends with the same check after its attack; copy this file to start one (README.md). Run: python3 -P THIS_FILE ROOT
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
def stdin_run(kc, code, answer, deadline):
    mid = kc.execute(code, allow_stdin=True)
    out = []; reply = None; idle = False; sent = False; end = time.time() + deadline
    while time.time() < end and not (idle and reply):
        for get in (kc.get_stdin_msg, kc.get_iopub_msg, kc.get_shell_msg):
            try: m = get(timeout=0.2)
            except Exception: continue
            if m['parent_header'].get('msg_id') != mid and m['msg_type'] != 'input_request': continue
            if m['msg_type'] == 'input_request' and not sent: kc.input(answer); sent = True
            elif m['msg_type'] == 'stream': out.append(m['content']['text'])
            elif m['msg_type'] == 'status' and m['content']['execution_state'] == 'idle': idle = True
            elif m['msg_type'] == 'execute_reply': reply = m['content']['status']
    return mid, idle, reply, ''.join(out)
def wait_idle(kc, mid, deadline):
    end = time.time() + deadline; idle = False
    while time.time() < end and not idle:
        try: m = kc.get_iopub_msg(timeout=0.5)
        except Exception: continue
        if m['parent_header'].get('msg_id') == mid and m['msg_type'] == 'status' and m['content']['execution_state'] == 'idle': idle = True
    return idle
CELL = '%%icon\nprocedure main()\n  x := read();\n  write(*x);\nend\n'
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    mid, idle, reply, out = stdin_run(kc, CELL, 'y' * 5000, 30)
    if not (idle and reply == 'ok' and out == '5000\n'): verdict(False, 'a 5000-character answer to an Icon read() answered %r %r' % (reply, out))
    mid, idle, reply, out = stdin_run(kc, CELL, 'y' * 20000, 60)
    if idle and reply == 'ok' and out == '20000\n':
        alive(km, kc, 'after a 20000-character answer')
        verdict(True, 'a 20000-character answer to an Icon read() ended its cell, and the kernel answers')
    km.interrupt_kernel()
    if not wait_idle(kc, mid, 30): verdict(False, 'the Icon cell reading a 20000-character answer is still busy 30 s after an interrupt (no reply, no idle)')
    alive(km, kc, 'after the interrupt of a cell that did not end in 60 s')
    verdict(True, 'the interrupt ended the slow 20000-character answer, and the kernel answers (slow, not a crash)')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
