# A Pascal cell reads a line from the kernel's stdin (readln), the client does not answer, and ONE interrupt arrives.
# Before the cure the kernel's first interrupt while a read waits wrote a 0xFF byte into the cell's stdin and let the cell go on;
# no reader of the runtime takes 0xFF for end of input, so readln waited for a newline for ever: no execute_reply, no kernel_info,
# the kernel busy until it was killed. Green: the cell ends (an error reply with the interrupt, or ok), and the kernel answers
# kernel_info and a one-line cell after it.
import os, sys, time, queue, shutil, signal, subprocess, tempfile
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager
ROOT = os.path.abspath(sys.argv[1])
SCRIP = os.path.join(ROOT, "scrip")
def tree(pid):
    out, todo = [], [pid]
    while todo:
        p = todo.pop()
        try: kids = [int(c) for c in open("/proc/%d/task/%d/children" % (p, p)).read().split()]
        except OSError: kids = []
        out += kids
        todo += kids
    return out
def reply(chan, mid, t):
    end = time.time() + t
    while time.time() < end:
        try: r = chan.get_msg(timeout=0.5)
        except queue.Empty: continue
        if r["parent_header"].get("msg_id") == mid: return r
    return None
def cell(kc, code, want, t):
    mid = kc.execute(code)
    if not reply(kc.shell_channel, mid, t): return "no execute reply within %d s" % t
    txt, end = "", time.time() + 10
    while want not in txt and time.time() < end:
        try: r = kc.iopub_channel.get_msg(timeout=0.5)
        except queue.Empty: continue
        if r["msg_type"] == "stream" and r["parent_header"].get("msg_id") == mid: txt += r["content"]["text"]
    return None if want in txt else "the cell printed %r" % txt[:80]
def attack(tmp):
    kd = os.path.join(tmp, "jp", "kernels")
    subprocess.run([SCRIP, "--kernel-install", kd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    km = KernelManager(kernel_name="scrip-pascal", kernel_spec_manager=KernelSpecManager(kernel_dirs=[kd]))
    km.start_kernel(env={**os.environ, "TMPDIR": tmp})
    pid = km.provisioner.process.pid
    if os.path.realpath(os.readlink("/proc/%d/exe" % pid)) != os.path.realpath(SCRIP): km.shutdown_kernel(now=True); return "WRONG KERNEL: the kernel runs %s, not %s" % (os.readlink("/proc/%d/exe" % pid), SCRIP)
    kc = km.client()
    kc.start_channels()
    try:
        kc.wait_for_ready(timeout=60)
        mid = kc.execute("program rd; var s: string; begin readln(s); writeln('got [', s, ']') end.", allow_stdin=True)
        end, asked = time.time() + 30, False
        while time.time() < end and not asked:
            try: asked = kc.stdin_channel.get_msg(timeout=0.5)["msg_type"] == "input_request"
            except queue.Empty: pass
        if not asked: return "the cell never asked for a line of input"
        time.sleep(1)
        km.interrupt_kernel()
        if not reply(kc.shell_channel, mid, 30): return "the cell that waits for a line never ended after one interrupt: no execute_reply within 30 s"
        if not km.is_alive(): return "the kernel died"
        if not reply(kc.shell_channel, kc.kernel_info(), 30): return "no kernel_info reply within 30 s"
        why = cell(kc, "program ok; begin writeln('ALIVE') end.", "ALIVE", 30)
        return "the one-line cell after: " + why if why else None
    finally:
        kids = tree(pid)
        kc.stop_channels()
        for p in kids + [pid]:
            try: os.kill(p, signal.SIGKILL)
            except OSError: pass
        km.cleanup_resources()
os.makedirs(os.path.join(ROOT, ".scratch"), exist_ok=True)
tmp = tempfile.mkdtemp(prefix="crash_readln_", dir=os.path.join(ROOT, ".scratch"))
try:
    why = attack(tmp)
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("FAIL: " + why if why else "PASS: one interrupt while readln waits ends the cell, and the kernel answers kernel_info and a one-line cell")
sys.exit(1 if why else 0)
