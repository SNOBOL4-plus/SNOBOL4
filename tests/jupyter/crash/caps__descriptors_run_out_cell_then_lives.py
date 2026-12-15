#!/usr/bin/env python3
# caps: one attack on a kernel that must not die (Lon 2026-12-15). Run: python3 -P THIS_FILE ROOT. Exit 0 when the kernel lived and answered, 1 when it died or hung.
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
def wait_idle(kc, mid, timeout):
    t0 = time.time()
    while time.time() - t0 < timeout:
        try: m = kc.get_iopub_msg(timeout=0.5)
        except Exception: continue
        if m['parent_header'].get('msg_id') == mid and m['msg_type'] == 'status' and m['content']['execution_state'] == 'idle': return True
    return False

try:
    import json
    os.makedirs(SCRATCH + '/kernels/scrip-lowfd', exist_ok=True)
    json.dump({'argv': ['sh', '-c', 'ulimit -n 200; exec ' + ROOT + '/scrip --kernel "$0"', '{connection_file}'], 'display_name': 'lowfd', 'language': 'scrip', 'interrupt_mode': 'message', 'metadata': {'debugger': True}, 'env': {}}, open(SCRATCH + '/kernels/scrip-lowfd/kernel.json', 'w'))
    km, kc = start('scrip-lowfd')
    alive(km, kc, 'at the start, under 200 descriptors')
    st, out = run(kc, '%%icon\nprocedure main();\n local f, i;\n every i := 1 to 500000 do { f := open("/dev/null") | break; };\n write("opened ", i);\nend\n', 60)
    if st is None: verdict(False, 'a cell that opens files until the descriptors run out got no reply in 60 s: ' + out)
    alive(km, kc, 'after a cell that ran the descriptors out')
    st2, out2 = run(kc, '%%icon\nprocedure main();\n local f, i;\n every i := 1 to 500000 do { f := open("cat", "rp") | break; };\n write("pipes ", i);\nend\n', 60)
    if st2 is None: verdict(False, 'a cell that opens pipes until the descriptors run out got no reply in 60 s: ' + out2)
    alive(km, kc, 'after a cell that ran the pipes out')
    verdict(True, 'descriptors run out in a cell (%s; then %s), and the kernel answered kernel_info and a cell' % (out.strip().replace('\n', ' '), out2.strip().replace('\n', ' ')))
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
