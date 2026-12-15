#!/usr/bin/env python3
# lab: a Lab client closes its tab while a cell is stopped at a breakpoint, a new client comes to the same kernel and asks it to go on
# (a control interrupt, then a debugger continue). The kernel must end the cell and answer kernel_info and a one-line cell.
# Run: python3 -P THIS_FILE ROOT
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
def dbg(kc, cmd, args=None, seq=[0]):
    seq[0] += 1
    kc.control_channel.send(kc.session.msg("debug_request", {"type": "request", "seq": seq[0], "command": cmd, "arguments": args or {}}))
    end = time.time() + 20
    from queue import Empty
    while time.time() < end:
        try:
            m = kc.get_control_msg(timeout=0.5)
            if m["msg_type"] == "debug_reply": return m["content"]
        except Empty: pass
    return None
CODE = "%%icon\nprocedure main()\n  x := 1;\n  y := 2;\n  every i := 1 to 3 do x := x + i;\n  write(x + y);\nend\n"
try:
    km, kc = start()
    alive(km, kc, 'at the start')
    dbg(kc, "initialize", {"adapterID": "x", "linesStartAt1": True, "columnsStartAt1": True})
    d = dbg(kc, "dumpCell", {"code": CODE})
    src = d["body"]["sourcePath"] if d and "body" in d else None
    if not src: verdict(False, 'dumpCell gave no source path')
    dbg(kc, "setBreakpoints", {"source": {"path": src}, "breakpoints": [{"line": 3}]})
    dbg(kc, "configurationDone")
    mid = kc.execute(CODE)
    from queue import Empty
    stopped = False; end = time.time() + 30
    while time.time() < end and not stopped:
        try:
            m = kc.get_iopub_msg(timeout=0.5)
            if m["msg_type"] == "debug_event" and m["content"].get("event") == "stopped": stopped = True
        except Empty: pass
    if not stopped: verdict(False, 'the cell did not stop at its breakpoint')
    kc.stop_channels()
    time.sleep(1)
    kc = km.client(); kc.start_channels()
    kc.control_channel.send(kc.session.msg("interrupt_request", {}))
    time.sleep(3)
    alive(km, kc, 'after the next client interrupted the stopped cell')
    verdict(True, 'the stopped cell ended on the next client\'s interrupt, and the kernel answered')
except SystemExit: raise
except BaseException as e: verdict(False, 'the witness broke: %s: %s' % (type(e).__name__, e))
