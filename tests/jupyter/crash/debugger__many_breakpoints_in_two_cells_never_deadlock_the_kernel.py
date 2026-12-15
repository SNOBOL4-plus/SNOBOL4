# Two cells dumped and given 20000 breakpoints each (the Lab sends a setBreakpoints a source), then a cell run under the debugger.
# Before the cure the kernel wrote every stored setBreakpoints frame to the engine's pipe with a blocking write before it read one reply:
# the engine's replies filled its pipe while the kernel's second frame filled the other, and both waited for ever (no execute_reply,
# no kernel_info, the heartbeat stopped). Green: the cell runs to its end and prints, and the kernel answers kernel_info and a one-line cell.
import os, sys, time, json, queue, shutil, signal, subprocess, tempfile, resource
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager
ROOT = os.path.abspath(sys.argv[1])
SCRIP = os.path.join(ROOT, "scrip")
def limit(): resource.setrlimit(resource.RLIMIT_AS, (4 << 30, 4 << 30))
def tree(pid):
    out, todo = [], [pid]
    while todo:
        p = todo.pop()
        try: kids = [int(c) for c in open("/proc/%d/task/%d/children" % (p, p)).read().split()]
        except OSError: kids = []
        out += kids
        todo += kids
    return out
def reply(kc, chan, mid, t):
    end = time.time() + t
    while time.time() < end:
        try: r = chan.get_msg(timeout=0.5)
        except queue.Empty: continue
        if r["parent_header"].get("msg_id") == mid: return r
    return None
def dap(kc, seq, command, arguments):
    m = kc.session.msg("debug_request", {"seq": seq, "type": "request", "command": command, "arguments": arguments})
    kc.control_channel.send(m)
    r = reply(kc, kc.control_channel, m["header"]["msg_id"], 60)
    return r["content"] if r else None
def cell(kc, code, want, t):
    mid = kc.execute(code)
    if not reply(kc, kc.shell_channel, mid, t): return "no execute reply within %d s" % t
    txt, end = "", time.time() + 10
    while want not in txt and time.time() < end:
        try: r = kc.iopub_channel.get_msg(timeout=0.5)
        except queue.Empty: continue
        if r["msg_type"] == "stream" and r["parent_header"].get("msg_id") == mid: txt += r["content"]["text"]
    return None if want in txt else "the cell printed %r" % txt[:80]
def attack(tmp):
    kd = os.path.join(tmp, "jp", "kernels")
    subprocess.run([SCRIP, "--kernel-install", kd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    km = KernelManager(kernel_name="scrip-snobol4", kernel_spec_manager=KernelSpecManager(kernel_dirs=[kd]))
    km.start_kernel(preexec_fn=limit, env={**os.environ, "TMPDIR": tmp})
    pid = km.provisioner.process.pid
    kc = km.client()
    kc.start_channels()
    try:
        kc.wait_for_ready(timeout=60)
        dap(kc, 1, "initialize", {"clientID": "jupyterlab", "adapterID": "", "pathFormat": "path", "linesStartAt1": True, "columnsStartAt1": True})
        dap(kc, 2, "attach", {})
        dap(kc, 3, "configurationDone", {})
        for i in range(2):
            r = dap(kc, 4 + 2 * i, "dumpCell", {"code": "        OUTPUT = 'CELL %d'\n" % i})
            if not r or not r.get("success"): return "dumpCell was not answered"
            bps = [{"line": n, "condition": "X" * 40} for n in range(1, 20001)]
            if not dap(kc, 5 + 2 * i, "setBreakpoints", {"source": {"path": r["body"]["sourcePath"]}, "breakpoints": bps}): return "setBreakpoints was not answered within 60 s"
        why = cell(kc, "        OUTPUT = 'RAN'\n", "RAN", 40)
        if why: return "the cell run under the debugger: " + why
        if not km.is_alive(): return "the kernel died"
        if not reply(kc, kc.shell_channel, kc.kernel_info(), 30): return "no kernel_info reply within 30 s"
        why = cell(kc, "        OUTPUT = 'ALIVE'\n", "ALIVE", 30)
        return "the one-line cell after: " + why if why else None
    finally:
        kids = tree(pid)
        kc.stop_channels()
        for p in kids + [pid]:
            try: os.kill(p, signal.SIGKILL)
            except OSError: pass
        km.cleanup_resources()
tmp = tempfile.mkdtemp(prefix="crash_bps_")
try:
    why = attack(tmp)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("FAIL: " + why if why else "PASS: two cells of 20000 breakpoints each and a debugged cell: the kernel runs it and answers")
sys.exit(1 if why else 0)
