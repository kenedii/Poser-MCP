"""PoserBridge - an in-process control bridge for Poser 14.

This add-on is auto-loaded by Poser at start-up (it lives in Runtime/Python/addons).
It opens a localhost-only TCP server (newline-delimited JSON) and executes every request on
Poser's *main* GUI thread (via a wx.Timer pump), because the Poser Python API is not thread safe.

A background I/O thread keeps answering `ping`/`status`/`job_result` even while the main thread
is busy (for example during a long render).

Operations
----------
ping                      liveness + busy information (answered from the I/O thread)
exec    {code}            run arbitrary Python inside Poser (persistent namespace, REPL semantics)
call    {fn, args}        call a function from PoserBridge.api (hot-reloadable)
reload                    reload api.py without restarting Poser
job_result {job}          fetch the result of an async job
cancel / quit_bridge      housekeeping

Every request carries the shared secret token (stored in %LOCALAPPDATA%/PoserMCP/token.txt).
"""
import ast
import contextlib
import importlib
import io
import json
import os
import queue
import secrets
import socketserver
import sys
import threading
import time
import traceback

import poser
import poseraddon
import wx

START_TIME = time.time()
PORT = int(os.environ.get("POSER_BRIDGE_PORT", "47821"))
HOST = "127.0.0.1"
STATE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "PoserMCP")
os.makedirs(STATE_DIR, exist_ok=True)
TOKEN_FILE = os.path.join(STATE_DIR, "token.txt")
INFO_FILE = os.path.join(STATE_DIR, "bridge.json")
LOG_FILE = os.path.join(STATE_DIR, "bridge.log")

_here = os.path.dirname(os.path.abspath(__file__))
if _here not in sys.path:
    sys.path.insert(0, _here)


def log(msg):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write("%s %s\n" % (time.strftime("%H:%M:%S"), msg))
    except Exception:
        pass


def _load_token():
    try:
        with open(TOKEN_FILE, "r") as f:
            t = f.read().strip()
            if t:
                return t
    except Exception:
        pass
    t = secrets.token_hex(24)
    with open(TOKEN_FILE, "w") as f:
        f.write(t)
    return t


TOKEN = _load_token()

# ---------------------------------------------------------------------------------------------
# JSON helpers
# ---------------------------------------------------------------------------------------------

def to_jsonable(o, depth=0):
    if depth > 12:
        return repr(o)
    if o is None or isinstance(o, (bool, int, str)):
        return o
    if isinstance(o, float):
        if o != o or o in (float("inf"), float("-inf")):
            return repr(o)
        return o
    if isinstance(o, bytes):
        return "<bytes %d>" % len(o)
    if isinstance(o, dict):
        return {str(k): to_jsonable(v, depth + 1) for k, v in o.items()}
    if isinstance(o, (list, tuple, set, frozenset)):
        return [to_jsonable(v, depth + 1) for v in o]
    try:  # numpy scalars / arrays
        import numpy as np
        if isinstance(o, np.generic):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
    except Exception:
        pass
    return repr(o)


# ---------------------------------------------------------------------------------------------
# Main-thread job machinery
# ---------------------------------------------------------------------------------------------

class Job(object):
    _next = 1
    _lock = threading.Lock()

    def __init__(self, label, fn):
        with Job._lock:
            self.id = "j%d" % Job._next
            Job._next += 1
        self.label = label
        self.fn = fn
        self.done = threading.Event()
        self.result = None
        self.error = None
        self.stdout = ""
        self.created = time.time()
        self.started = None
        self.finished = None
        self.cancelled = False


JOBS = {}
JOB_QUEUE = queue.Queue()
CURRENT = {"job": None}
NS = {"poser": poser, "wx": wx, "__name__": "poser_exec"}
API = {"mod": None}


def get_api():
    if API["mod"] is None:
        API["mod"] = importlib.import_module("api")
        NS["api"] = API["mod"]
    return API["mod"]


def _api_module_names():
    names = []
    for fn in sorted(os.listdir(_here)):
        if fn.startswith("api") and fn.endswith(".py"):
            names.append(fn[:-3])
    # facade "api" last so it re-imports fresh submodules
    names = [n for n in names if n != "api"] + ["api"]
    return names


def reload_api():
    """Drop every api* module and import the facade fresh (so no stale function objects survive)."""
    for n in [k for k in list(sys.modules) if k == "api" or k.startswith("api_")]:
        sys.modules.pop(n, None)
    mod = importlib.import_module("api")
    API["mod"] = mod
    NS["api"] = mod
    return mod


def _exec_code(code):
    """REPL-style execution: run statements, return value of a trailing expression."""
    tree = ast.parse(code, "<poser_exec>", "exec")
    last = None
    if tree.body and isinstance(tree.body[-1], ast.Expr):
        last = ast.Expression(tree.body.pop().value)
    NS.pop("result", None)
    exec(compile(tree, "<poser_exec>", "exec"), NS)
    value = None
    if last is not None:
        value = eval(compile(last, "<poser_exec>", "eval"), NS)
        NS["_"] = value
    else:
        value = NS.get("result")
    return value


def run_job(job):
    if job.cancelled:
        job.error = "cancelled before start"
        job.finished = time.time()
        job.done.set()
        return
    CURRENT["job"] = job
    job.started = time.time()
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
            job.result = job.fn()
    except BaseException as e:  # noqa
        job.error = "".join(traceback.format_exception_only(type(e), e)).strip()
        job.traceback = traceback.format_exc()
    finally:
        job.stdout = buf.getvalue()
        job.finished = time.time()
        CURRENT["job"] = None
        job.done.set()


class _Pump(wx.EvtHandler):
    def __init__(self):
        wx.EvtHandler.__init__(self)
        self.timer = wx.Timer(self)
        self.Bind(wx.EVT_TIMER, self.on_timer, self.timer)
        self.busy = False
        self.tick = 0
        self.ready_seen = False

    def start(self):
        self.timer.Start(15)

    def on_timer(self, evt):
        if self.busy:
            return
        self.busy = True
        try:
            self.tick += 1
            if self.tick % 60 == 0 and not self.ready_seen and time.time() - START_TIME < 600:
                # first-run convenience: dismiss Poser's modal "Launcher" so a scene exists
                try:
                    if scene_valid():
                        self.ready_seen = True
                    else:
                        get_api().auto_launcher()
                except Exception:
                    log("auto_launcher: " + traceback.format_exc())
            n = 0
            while n < 20:
                try:
                    job = JOB_QUEUE.get_nowait()
                except queue.Empty:
                    break
                run_job(job)
                n += 1
        finally:
            self.busy = False


PUMP = {"obj": None}


def submit(label, fn, wait=None):
    job = Job(label, fn)
    JOBS[job.id] = job
    JOB_QUEUE.put(job)
    # trim history
    if len(JOBS) > 200:
        for k in sorted(JOBS, key=lambda k: JOBS[k].created)[:100]:
            if JOBS[k].done.is_set():
                JOBS.pop(k, None)
    if wait is not None:
        job.done.wait(wait)
    return job


def job_payload(job, include_pending=True):
    if not job.done.is_set():
        return {"ok": True, "pending": True, "job": job.id, "label": job.label,
                "running_for": (time.time() - job.started) if job.started else None,
                "queued_for": time.time() - job.created}
    if job.error:
        return {"ok": False, "error": job.error, "traceback": getattr(job, "traceback", None),
                "stdout": job.stdout, "job": job.id}
    return {"ok": True, "result": to_jsonable(job.result), "stdout": job.stdout, "job": job.id,
            "elapsed": (job.finished - job.started) if job.started else None}


# ---------------------------------------------------------------------------------------------
# Request handling (runs on I/O threads)
# ---------------------------------------------------------------------------------------------

def scene_valid():
    try:
        poser.Scene().NumFrames()
        return True
    except Exception:
        return False


def handle(req):
    op = req.get("op")
    if req.get("token") != TOKEN:
        return {"ok": False, "error": "bad token"}
    if op == "ping":
        cur = CURRENT["job"]
        return {"ok": True, "pong": True, "pid": os.getpid(), "busy": cur is not None,
                "current": cur.label if cur else None,
                "running_for": (time.time() - cur.started) if cur and cur.started else None,
                "queued": JOB_QUEUE.qsize(), "scene_valid": scene_valid(),
                "python": sys.version.split()[0], "bridge_version": "1.0"}
    if op == "job_result":
        job = JOBS.get(req.get("job"))
        if not job:
            return {"ok": False, "error": "unknown job"}
        if req.get("wait"):
            job.done.wait(float(req["wait"]))
        return job_payload(job)
    if op == "cancel":
        job = JOBS.get(req.get("job"))
        if job:
            job.cancelled = True
        return {"ok": True}

    timeout = float(req.get("timeout", 600))
    is_async = bool(req.get("async"))

    if op == "exec":
        code = req.get("code", "")
        job = submit("exec: " + code.strip().splitlines()[0][:60] if code.strip() else "exec",
                     lambda: _exec_code(code), None if is_async else timeout)
    elif op == "call":
        fn = req.get("fn")
        args = req.get("args") or {}

        def _call():
            mod = get_api()
            f = getattr(mod, fn)
            return f(**args)
        job = submit("call: %s" % fn, _call, None if is_async else timeout)
    elif op == "reload":
        job = submit("reload", lambda: (reload_api() and "api reloaded"), timeout)
    else:
        return {"ok": False, "error": "unknown op %r" % op}
    if is_async:
        return {"ok": True, "pending": True, "job": job.id}
    return job_payload(job)


class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        while True:
            try:
                line = self.rfile.readline(64 * 1024 * 1024)
            except Exception:
                return
            if not line:
                return
            try:
                req = json.loads(line.decode("utf-8"))
            except Exception as e:
                resp = {"ok": False, "error": "bad json: %s" % e}
            else:
                try:
                    resp = handle(req)
                except BaseException as e:  # noqa
                    resp = {"ok": False, "error": repr(e), "traceback": traceback.format_exc()}
                resp["id"] = req.get("id")
            try:
                self.wfile.write((json.dumps(resp, default=repr) + "\n").encode("utf-8"))
                self.wfile.flush()
            except Exception:
                return


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


SERVER = {"srv": None, "thread": None}


def start_server():
    if SERVER["srv"] is not None:
        return
    srv = Server((HOST, PORT), Handler)
    t = threading.Thread(target=srv.serve_forever, name="PoserBridgeIO", daemon=True)
    t.start()
    SERVER["srv"], SERVER["thread"] = srv, t
    with open(INFO_FILE, "w") as f:
        json.dump({"host": HOST, "port": PORT, "pid": os.getpid(), "started": time.time()}, f)
    log("server listening on %s:%d" % (HOST, PORT))


class PoserBridgeAddon(poseraddon.Addon):
    def __init__(self):
        self.addonInfo['id'] = 'com.poserbridge.addon'
        self.addonInfo['author'] = 'poser-mcp'
        self.addonInfo['copyright'] = 'MIT'
        self.addonInfo['name'] = 'Poser MCP Bridge'
        self.addonInfo['version'] = '1.0'
        self.addonInfo['observer'] = 0
        self.addonInfo['scenedata'] = 0

    def load(self):
        try:
            PUMP["obj"] = _Pump()
            PUMP["obj"].start()
            start_server()
            log("addon loaded; main thread = %s" % threading.current_thread().name)
        except Exception:
            log("load failed: " + traceback.format_exc())

    def unload(self):
        try:
            if SERVER["srv"]:
                SERVER["srv"].shutdown()
                SERVER["srv"].server_close()
                SERVER["srv"] = None
            if PUMP["obj"]:
                PUMP["obj"].timer.Stop()
        except Exception:
            pass


poser.RegisterAddon("com.poserbridge.addon", PoserBridgeAddon())
