"""Thin client for the PoserBridge add-on running inside Poser."""
import json
import os
import socket
import threading
import time

STATE_DIR = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "PoserMCP")


class BridgeError(RuntimeError):
    pass


class BridgeUnavailable(BridgeError):
    pass


class PoserClient(object):
    def __init__(self, host=None, port=None, token=None):
        info = {}
        try:
            with open(os.path.join(STATE_DIR, "bridge.json")) as f:
                info = json.load(f)
        except Exception:
            pass
        self.host = host or info.get("host", "127.0.0.1")
        self.port = int(port or os.environ.get("POSER_BRIDGE_PORT") or info.get("port", 47821))
        self._token = token
        self._lock = threading.Lock()
        self._id = 0

    @property
    def token(self):
        if self._token:
            return self._token
        try:
            with open(os.path.join(STATE_DIR, "token.txt")) as f:
                return f.read().strip()
        except Exception:
            raise BridgeUnavailable("Poser bridge token not found (%s). Has Poser been started with the "
                                    "PoserBridge add-on installed?" % STATE_DIR)

    def request(self, payload, timeout=900):
        """One request per connection (simple, robust against a hung socket)."""
        with self._lock:
            self._id += 1
            payload = dict(payload, token=self.token, id=self._id)
        try:
            s = socket.create_connection((self.host, self.port), timeout=5)
        except OSError as e:
            raise BridgeUnavailable("Cannot reach Poser bridge on %s:%s (%s). Is Poser running with the "
                                    "PoserBridge add-on? Try the poser_launch tool." % (self.host, self.port, e))
        try:
            s.settimeout(timeout)
            s.sendall((json.dumps(payload) + "\n").encode("utf-8"))
            buf = b""
            while not buf.endswith(b"\n"):
                chunk = s.recv(1 << 20)
                if not chunk:
                    break
                buf += chunk
        finally:
            s.close()
        if not buf:
            raise BridgeError("empty response from bridge")
        return json.loads(buf.decode("utf-8"))

    # --- convenience -------------------------------------------------------------------------
    def ping(self):
        return self.request({"op": "ping"}, timeout=10)

    def is_up(self):
        try:
            return bool(self.ping().get("pong"))
        except Exception:
            return False

    def _unwrap(self, resp):
        if resp.get("pending") and resp.get("job"):
            return resp
        if not resp.get("ok"):
            msg = resp.get("error", "unknown error")
            tb = resp.get("traceback")
            out = resp.get("stdout")
            raise BridgeError(msg + (("\n--- stdout ---\n" + out) if out else "") +
                              (("\n--- traceback ---\n" + tb) if tb else ""))
        return resp

    def exec(self, code, timeout=600, full=False):
        r = self._unwrap(self.request({"op": "exec", "code": code, "timeout": timeout}, timeout=timeout + 15))
        if full:
            return r
        return r.get("result")

    def call(self, fn, timeout=600, full=False, **args):
        r = self._unwrap(self.request({"op": "call", "fn": fn, "args": args, "timeout": timeout},
                                      timeout=timeout + 15))
        if r.get("pending"):
            return self.wait_job(r["job"], timeout)
        if full:
            return r
        return r.get("result")

    def call_async(self, fn, **args):
        r = self._unwrap(self.request({"op": "call", "fn": fn, "args": args, "async": True}))
        return r["job"]

    def job(self, job_id, wait=0):
        return self.request({"op": "job_result", "job": job_id, "wait": wait}, timeout=wait + 30)

    def wait_job(self, job_id, timeout=600):
        t0 = time.time()
        while True:
            r = self.job(job_id, wait=5)
            if not r.get("pending"):
                r = self._unwrap(r)
                return r.get("result")
            if time.time() - t0 > timeout:
                raise BridgeError("timed out waiting for job %s" % job_id)

    def reload(self):
        return self._unwrap(self.request({"op": "reload"}))


if __name__ == "__main__":
    import sys
    c = PoserClient()
    if len(sys.argv) < 2:
        print(json.dumps(c.ping(), indent=1))
    else:
        code = sys.argv[1] if sys.argv[1] != "-" else sys.stdin.read()
        r = c.exec(code, full=True)
        if r.get("stdout"):
            print(r["stdout"], end="")
        print(json.dumps(r.get("result"), indent=1, default=str))
