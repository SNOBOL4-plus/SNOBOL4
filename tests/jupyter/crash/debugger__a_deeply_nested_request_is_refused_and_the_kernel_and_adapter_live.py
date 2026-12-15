# A debug_request whose content nests a million arrays, sent to scrip --kernel on its control channel, and the same frame sent to scrip --dap.
# Before the cure jn_parse recursed once a level and each process died of a stack overflow (exit 1, "error 246: stack overflow").
# Green: the kernel still answers kernel_info and a one-line SNOBOL4 cell, and the adapter answers the request that follows the deep one.
import os, sys, time, queue, shutil, signal, subprocess, tempfile, resource
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpecManager
ROOT = os.path.abspath(sys.argv[1])
SCRIP = os.path.join(ROOT, "scrip")
DEEP = 1000000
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
def kernel_attack(tmp):
    kd = os.path.join(tmp, "jp", "kernels")
    subprocess.run([SCRIP, "--kernel-install", kd], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    km = KernelManager(kernel_name="scrip-snobol4", kernel_spec_manager=KernelSpecManager(kernel_dirs=[kd]))
    km.start_kernel(preexec_fn=limit, env={**os.environ, "TMPDIR": tmp})
    pid = km.provisioner.process.pid
    kc = km.client()
    kc.start_channels()
    try:
        kc.wait_for_ready(timeout=60)
        s = kc.session
        m = s.msg("debug_request", {})
        content = b'{"seq":1,"type":"request","command":"initialize","arguments":' + b"[" * DEEP + b"]" * DEEP + b"}"
        parts = [s.pack(m["header"]), s.pack({}), s.pack({}), content]
        kc.control_channel.socket.send_multipart([b"<IDS|MSG>", s.sign(parts)] + parts)
        time.sleep(2)
        if not km.is_alive(): return "the kernel died"
        if not reply(kc, kc.shell_channel, kc.kernel_info(), 30): return "the kernel gave no kernel_info reply within 30 s"
        mid = kc.execute("        OUTPUT = 'ALIVE'\n")
        if not reply(kc, kc.shell_channel, mid, 30): return "the kernel gave no execute reply within 30 s"
        txt, end = "", time.time() + 10
        while "ALIVE" not in txt and time.time() < end:
            try: r = kc.iopub_channel.get_msg(timeout=0.5)
            except queue.Empty: continue
            if r["msg_type"] == "stream" and r["parent_header"].get("msg_id") == mid: txt += r["content"]["text"]
        return None if "ALIVE" in txt else "the one-line cell printed %r" % txt[:80]
    finally:
        kids = tree(pid)
        kc.stop_channels()
        for p in kids + [pid]:
            try: os.kill(p, signal.SIGKILL)
            except OSError: pass
        km.cleanup_resources()
def dap_attack():
    def frame(b): return b"Content-Length: %d\r\n\r\n" % len(b) + b
    deep = b'{"seq":1,"type":"request","command":"initialize","arguments":' + b"[" * DEEP + b"]" * DEEP + b"}"
    nxt = b'{"seq":2,"type":"request","command":"threads"}'
    p = subprocess.Popen([SCRIP, "--dap"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=limit)
    try: out, err = p.communicate(frame(deep) + frame(nxt), timeout=30)
    except subprocess.TimeoutExpired:
        p.kill(); p.wait()
        return "scrip --dap did not end within 30 s of its input closing"
    if b'"request_seq":2' not in out: return "scrip --dap did not answer the request after the deep one (rc %s, %s)" % (p.returncode, err.decode(errors="replace").strip()[:80])
    return None
tmp = tempfile.mkdtemp(prefix="crash_deep_")
try:
    why = kernel_attack(tmp) or dap_attack()
finally:
    shutil.rmtree(tmp, ignore_errors=True)
print("FAIL: " + why if why else "PASS: a request nested %d deep is refused; scrip --kernel and scrip --dap live and answer" % DEEP)
sys.exit(1 if why else 0)
