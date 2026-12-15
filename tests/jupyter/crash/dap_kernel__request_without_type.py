#!/usr/bin/env python3
# dap_kernel (designer_07, jupyter-crash-dap-kernel): an attack on the notebook's debugger road. Header and start() are the template's, kernel_core__a_fresh_kernel_answers_info_and_a_cell.py. Run: python3 -P THIS_FILE ROOT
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
import json, queue
class K:
    def __init__(self, root=None, name="scrip"):
        self.km, self.kc = start(name)
        self.pid = self.km.provisioner.process.pid
        self.seq = 100
        signal.signal(signal.SIGALRM, lambda *a: verdict(False, "the witness overran 110 s"))
        signal.alarm(110)
    def alive(self):
        try:
            os.kill(self.pid, 0)
            return open("/proc/%d/stat" % self.pid).read().split()[2] != "Z"
        except Exception:
            return False

    def dap(self, command, args=None, timeout=25, raw=None):
        self.seq += 1
        req = raw if raw is not None else {"type": "request", "seq": self.seq, "command": command, "arguments": args if args is not None else {}}
        msg = self.kc.session.msg("debug_request", req)
        self.kc.control_channel.send(msg)
        t0 = time.time()
        while time.time() - t0 < timeout:
            try:
                r = self.kc.control_channel.get_msg(timeout=0.5)
            except queue.Empty:
                if not self.alive():
                    return ("DEAD", None)
                continue
            if r["parent_header"].get("msg_id") == msg["header"]["msg_id"] and r["msg_type"] == "debug_reply":
                return ("OK", r["content"])
        return ("HANG" if self.alive() else "DEAD", None)

    def events(self, t=0.4):
        out = []
        while True:
            try:
                m = self.kc.iopub_channel.get_msg(timeout=t)
            except queue.Empty:
                return out
            if m["msg_type"] == "debug_event":
                out.append(m["content"])

    def wait_event(self, name, timeout=20):
        t0 = time.time()
        while time.time() - t0 < timeout:
            for e in self.events(0.3):
                if e.get("event") == name:
                    return e
        return None

    def run(self, code, timeout=30):
        mid = self.kc.execute(code)
        t0 = time.time()
        txt = ""
        while time.time() - t0 < timeout:
            try:
                m = self.kc.iopub_channel.get_msg(timeout=0.5)
            except queue.Empty:
                if not self.alive():
                    return "DEAD"
                continue
            if m["parent_header"].get("msg_id") != mid:
                continue
            if m["msg_type"] == "stream":
                txt += m["content"]["text"]
            elif m["msg_type"] == "status" and m["content"]["execution_state"] == "idle":
                return txt
        return "HANG" if self.alive() else "DEAD"

    def probe(self, timeout=30):
        if not self.alive():
            return False
        try:
            self.kc.kernel_info(reply=False)
            return "alive" in self.run("%%snobol4\n OUTPUT = 'alive'\nEND\n", timeout)
        except Exception:
            return False

    def close(self):
        kill_all()

INIT = {"clientID": "jupyterlab", "adapterID": "", "pathFormat": "path", "linesStartAt1": True, "columnsStartAt1": True, "supportsVariableType": True, "supportsVariablePaging": True, "locale": "en"}

def attach(k, code, lines, run=True):
    k.dap("initialize", INIT); k.dap("attach", {})
    r = k.dap("dumpCell", {"code": code})
    path = r[1]["body"]["sourcePath"] if r[1] and r[1].get("success") else "/none.cell"
    k.dap("setBreakpoints", {"source": {"path": path}, "breakpoints": [{"line": l} for l in lines]})
    k.dap("configurationDone", {})
    if run:
        k.kc.execute(code)
    return path

def finish(k):
    ok = k.probe()
    verdict(ok, "the kernel lived and answered a kernel_info and a one-line cell" if ok else "the kernel died, hung or is unusable after the attack")

def must(k, cmd, args):
    st, body = k.dap(cmd, args)
    if st != "OK":
        verdict(False, cmd + " got no reply in 25 s (" + st + ")")
    return body

# a debug_request at a stop whose content lacks "type" (or has a string seq) was forwarded to the engine as it came; the engine dropped it and the kernel never answered
k = K()
code = "%%snobol4\n X = 1\n Y = 2\n OUTPUT = X + Y\nEND\n"
attach(k, code, [3])
if not k.wait_event("stopped"): verdict(False, "no first stop")
for content in [{"command": "stackTrace", "seq": "a"}, {"command": "stackTrace", "arguments": []}, {"command": "scopes", "seq": None, "arguments": {"frameId": 1}}, {"type": "event", "command": "variables", "arguments": {"variablesReference": 1}}]:
    msg = k.kc.session.msg("debug_request", content)
    k.kc.control_channel.send(msg)
    t0 = time.time()
    while True:
        try:
            r = k.kc.control_channel.get_msg(timeout=0.5)
            if r["parent_header"].get("msg_id") == msg["header"]["msg_id"]:
                break
        except queue.Empty:
            pass
        if time.time() - t0 > 20:
            verdict(False, "no reply in 20 s to " + json.dumps(content))
k.dap("continue", {"threadId": 1}); k.dap("disconnect", {}); time.sleep(1)
finish(k)
