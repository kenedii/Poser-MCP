"""Restart Poser with TEMP on X:, click 'Free Trial' on the registration screen (no data entered), wait for the bridge."""
import ctypes, ctypes.wintypes as w, os, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "poser_mcp"))
from client import PoserClient
EXE = r"X:\coding_projects\software-mcps\Poser 14.0.516\Poser.exe"
subprocess.run(["powershell", "-c", "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | ? {$_.CommandLine -like '*make_video*'} | % { Stop-Process -Id $_.ProcessId -Force }; Stop-Process -Name Poser -Force -EA SilentlyContinue"])
time.sleep(4)
env = dict(os.environ, TEMP=r"X:\coding_projects\software-mcps\poser_tmp", TMP=r"X:\coding_projects\software-mcps\poser_tmp")
p = subprocess.Popen([EXE], cwd=os.path.dirname(EXE), env=env)
u = ctypes.windll.user32; c = PoserClient(); clicked = 0; t0 = time.time()
def reg_rect():
    out = []
    def cb(h, _):
        if u.IsWindowVisible(h):
            n = u.GetWindowTextLengthW(h); b = ctypes.create_unicode_buffer(n + 1); u.GetWindowTextW(h, b, n + 1)
            pid = w.DWORD(); u.GetWindowThreadProcessId(h, ctypes.byref(pid))
            if pid.value == p.pid and b.value == "Registration":
                r = w.RECT(); u.GetWindowRect(h, ctypes.byref(r)); out.append((h, r.left, r.top))
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, w.HWND, w.LPARAM)(cb), 0); return out
while time.time() - t0 < 400:
    if c.is_up() and c.ping().get("scene_valid"): print("poser up"); break
    r = reg_rect()
    if r and time.time()-clicked>20:
        time.sleep(2); h, l, t = r[0]
        u.SetForegroundWindow(h); time.sleep(0.5); u.SetCursorPos(l + 338, t + 532); time.sleep(0.3)
        u.mouse_event(2, 0, 0, 0, 0); time.sleep(0.08); u.mouse_event(4, 0, 0, 0, 0); clicked = time.time(); print("clicked free trial")
    time.sleep(4)
else:
    print("timeout"); sys.exit(1)
