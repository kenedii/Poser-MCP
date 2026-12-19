"""UI-level control: screenshots, menus, synthetic mouse/keyboard, dialogs, rooms."""
import ctypes
import ctypes.wintypes as wt
import os
import time

import poser
import wx

from api_util import ToolError

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32

WM_MOUSEMOVE, WM_LBUTTONDOWN, WM_LBUTTONUP = 0x0200, 0x0201, 0x0202
WM_RBUTTONDOWN, WM_RBUTTONUP = 0x0204, 0x0205
WM_MBUTTONDOWN, WM_MBUTTONUP = 0x0207, 0x0208
WM_LBUTTONDBLCLK = 0x0203
WM_MOUSEWHEEL = 0x020A
WM_KEYDOWN, WM_KEYUP, WM_CHAR = 0x0100, 0x0101, 0x0102
MK_LBUTTON, MK_RBUTTON, MK_MBUTTON = 1, 2, 16


# ---------------------------------------------------------------------------------------------
# windows
# ---------------------------------------------------------------------------------------------

def main_frame():
    for w in wx.GetTopLevelWindows():
        if w.GetClassName() == "wxPoserMainFrame":
            return w
    return None


def _visible_tops():
    out = []
    for w in wx.GetTopLevelWindows():
        try:
            if w.IsShown():
                out.append(w)
        except Exception:
            pass
    return out


def active_dialog():
    """Topmost visible dialog (modal or not) if any."""
    for w in reversed(_visible_tops()):
        if isinstance(w, wx.Dialog):
            return w
    return None


def ui_windows():
    out = []
    for w in _visible_tops():
        try:
            r = w.GetScreenRect()
            out.append({"class": w.GetClassName(), "title": w.GetTitle(), "name": w.GetName(),
                        "dialog": isinstance(w, wx.Dialog),
                        "modal": bool(isinstance(w, wx.Dialog) and w.IsModal()),
                        "rect": [r.x, r.y, r.width, r.height], "hwnd": w.GetHandle()})
        except Exception:
            pass
    return out


def _target_window(target="auto"):
    if target in ("auto", "dialog"):
        d = active_dialog()
        if d is not None:
            return d
        if target == "dialog":
            raise ToolError("no dialog is open")
    if target not in ("auto", "main", "dialog"):
        for w in _visible_tops():
            if w.GetTitle() == target or w.GetClassName() == target:
                return w
        raise ToolError("no visible window %r" % target)
    return main_frame()


def capture_hwnd(hwnd, path):
    """Capture a window (even if covered by others) with PrintWindow and save as PNG."""
    from PIL import Image
    rect = wt.RECT()
    user32.GetWindowRect(hwnd, ctypes.byref(rect))
    w, h = rect.right - rect.left, rect.bottom - rect.top
    hdc = user32.GetWindowDC(hwnd)
    mdc = gdi32.CreateCompatibleDC(hdc)
    bmp = gdi32.CreateCompatibleBitmap(hdc, w, h)
    gdi32.SelectObject(mdc, bmp)
    user32.PrintWindow(hwnd, mdc, 2)

    class BMI(ctypes.Structure):
        _fields_ = [("biSize", wt.DWORD), ("biWidth", wt.LONG), ("biHeight", wt.LONG), ("biPlanes", wt.WORD),
                    ("biBitCount", wt.WORD), ("biCompression", wt.DWORD), ("biSizeImage", wt.DWORD),
                    ("biXPelsPerMeter", wt.LONG), ("biYPelsPerMeter", wt.LONG), ("biClrUsed", wt.DWORD),
                    ("biClrImportant", wt.DWORD)]
    bi = BMI(ctypes.sizeof(BMI), w, -h, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * h * 4)
    gdi32.GetDIBits(mdc, bmp, 0, h, buf, ctypes.byref(bi), 0)
    img = Image.frombuffer("RGBA", (w, h), buf, "raw", "BGRA", 0, 1).convert("RGB")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    img.save(path)
    gdi32.DeleteObject(bmp)
    gdi32.DeleteDC(mdc)
    user32.ReleaseDC(hwnd, hdc)
    return {"path": path, "width": w, "height": h}


def ui_screenshot(path, target="auto"):
    """Screenshot ONLY Poser's own window (never the rest of the desktop)."""
    win = _target_window(target)
    if win is None:
        raise ToolError("Poser main window not found")
    info = capture_hwnd(win.GetHandle(), path)
    info["window"] = {"title": win.GetTitle(), "class": win.GetClassName()}
    return info


# ---------------------------------------------------------------------------------------------
# menus
# ---------------------------------------------------------------------------------------------

def menu_items():
    fr = main_frame()
    mb = fr.GetMenuBar()
    out = []

    def walk(m, path):
        for it in m.GetMenuItems():
            if it.IsSeparator():
                continue
            lab = it.GetItemLabel().split("\t")
            text = lab[0].replace("&", "")
            p = path + [text]
            if it.GetSubMenu():
                walk(it.GetSubMenu(), p)
            else:
                out.append({"path": " > ".join(p), "id": it.GetId(), "enabled": it.IsEnabled(),
                            "checked": it.IsChecked() if it.IsCheckable() else None,
                            "shortcut": lab[1] if len(lab) > 1 else ""})
    for i in range(mb.GetMenuCount()):
        walk(mb.GetMenu(i), [mb.GetMenuLabelText(i)])
    return out


def ui_menu_list(filter=None, enabled_only=False):
    items = menu_items()
    if filter:
        f = filter.lower()
        items = [i for i in items if f in i["path"].lower()]
    if enabled_only:
        items = [i for i in items if i["enabled"]]
    return items


def ui_menu_invoke(path=None, item_id=None):
    """Click a menu item by its path ('File > Export > GLB...') or numeric id."""
    fr = main_frame()
    hit = None
    cands = []
    for it in menu_items():
        if item_id is not None and it["id"] == item_id:
            hit = it
        elif path:
            lp = path.lower().strip()
            if it["path"].lower() == lp:
                hit = it
            elif lp in it["path"].lower():
                cands.append(it)
    if hit is None and len(cands) == 1:
        hit = cands[0]
    if hit is None:
        raise ToolError("menu item %r not found%s" % (path or item_id, (" (ambiguous: %s)" % [c["path"] for c in cands[:8]]) if cands else ""))
    if not hit["enabled"]:
        raise ToolError("menu item %r is currently disabled" % hit["path"])
    evt = wx.CommandEvent(wx.wxEVT_MENU, hit["id"])
    evt.SetEventObject(fr)
    fr.GetEventHandler().ProcessEvent(evt)
    return hit


# ---------------------------------------------------------------------------------------------
# synthetic input (PostMessage - does not move the user's real mouse or steal focus)
# ---------------------------------------------------------------------------------------------

def _lparam(x, y):
    return ((y & 0xFFFF) << 16) | (x & 0xFFFF)


def _child_at(root_hwnd, sx, sy):
    """Deepest visible child window at screen point."""
    hwnd = root_hwnd
    for _ in range(12):
        pt = wt.POINT(sx, sy)
        user32.ScreenToClient(hwnd, ctypes.byref(pt))
        child = user32.ChildWindowFromPointEx(hwnd, pt, 0x0001 | 0x0004)  # CWP_SKIPINVISIBLE|CWP_SKIPTRANSPARENT
        if not child or child == hwnd:
            break
        hwnd = child
    return hwnd


def _resolve_point(x, y, target="auto"):
    win = _target_window(target)
    root = win.GetHandle()
    rect = wt.RECT()
    user32.GetWindowRect(root, ctypes.byref(rect))
    sx, sy = rect.left + int(x), rect.top + int(y)
    h = _child_at(root, sx, sy)
    pt = wt.POINT(sx, sy)
    user32.ScreenToClient(h, ctypes.byref(pt))
    return h, pt.x, pt.y, sx, sy


def ui_click(x, y, target="auto", button="left", double=False, hold_ms=40):
    """Click at pixel (x,y) of the window screenshot returned by ui_screenshot."""
    h, cx, cy, sx, sy = _resolve_point(x, y, target)
    down, up, flag = {"left": (WM_LBUTTONDOWN, WM_LBUTTONUP, MK_LBUTTON),
                      "right": (WM_RBUTTONDOWN, WM_RBUTTONUP, MK_RBUTTON),
                      "middle": (WM_MBUTTONDOWN, WM_MBUTTONUP, MK_MBUTTON)}[button]
    lp = _lparam(cx, cy)
    user32.PostMessageW(h, WM_MOUSEMOVE, 0, lp)
    for _ in range(2 if double else 1):
        user32.PostMessageW(h, down, flag, lp)
        user32.PostMessageW(h, up, 0, lp)
    return {"hwnd": h, "client": [cx, cy]}


def ui_drag(x1, y1, x2, y2, target="auto", button="left", steps=12):
    h, cx, cy, sx, sy = _resolve_point(x1, y1, target)
    h2, cx2, cy2, _, _ = _resolve_point(x2, y2, target)
    down, up, flag = {"left": (WM_LBUTTONDOWN, WM_LBUTTONUP, MK_LBUTTON),
                      "right": (WM_RBUTTONDOWN, WM_RBUTTONUP, MK_RBUTTON),
                      "middle": (WM_MBUTTONDOWN, WM_MBUTTONUP, MK_MBUTTON)}[button]
    user32.PostMessageW(h, WM_MOUSEMOVE, 0, _lparam(cx, cy))
    user32.PostMessageW(h, down, flag, _lparam(cx, cy))
    for i in range(1, steps + 1):
        px = cx + (cx2 - cx) * i // steps
        py = cy + (cy2 - cy) * i // steps
        user32.PostMessageW(h, WM_MOUSEMOVE, flag, _lparam(px, py))
    user32.PostMessageW(h, up, 0, _lparam(cx2, cy2))
    return {"hwnd": h}


def ui_scroll(x, y, clicks=1, target="auto"):
    h, cx, cy, sx, sy = _resolve_point(x, y, target)
    delta = int(clicks) * 120
    wparam = ((delta & 0xFFFF) << 16)
    user32.PostMessageW(h, WM_MOUSEWHEEL, wparam, _lparam(sx, sy))
    return {"hwnd": h}


VK = {"enter": 0x0D, "return": 0x0D, "tab": 0x09, "escape": 0x1B, "esc": 0x1B, "space": 0x20, "backspace": 0x08,
      "delete": 0x2E, "left": 0x25, "up": 0x26, "right": 0x27, "down": 0x28, "home": 0x24, "end": 0x23,
      "pageup": 0x21, "pagedown": 0x22, "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73, "f5": 0x74, "f6": 0x75,
      "f7": 0x76, "f8": 0x77, "f9": 0x78, "f10": 0x79, "f11": 0x7A, "f12": 0x7B}


def _focus_hwnd(target):
    win = _target_window(target)
    fw = wx.Window.FindFocus()
    if fw is not None:
        return fw.GetHandle()
    return win.GetHandle()


def ui_key(key, target="auto"):
    """Send a key press (named key like 'enter', 'escape', 'tab', 'f5', or a single character)."""
    h = _focus_hwnd(target)
    k = key.lower()
    if k in VK:
        vk = VK[k]
        user32.PostMessageW(h, WM_KEYDOWN, vk, 0)
        user32.PostMessageW(h, WM_KEYUP, vk, 0xC0000000)
    elif len(key) == 1:
        user32.PostMessageW(h, WM_CHAR, ord(key), 0)
    else:
        raise ToolError("unknown key %r" % key)
    return {"hwnd": h}


def ui_type(text, target="auto"):
    h = _focus_hwnd(target)
    for ch in text:
        user32.PostMessageW(h, WM_CHAR, ord(ch), 0)
    return {"hwnd": h, "chars": len(text)}


def ui_close_dialog(result="cancel"):
    d = active_dialog()
    if d is None:
        return {"closed": False, "reason": "no dialog open"}
    code = {"ok": wx.ID_OK, "cancel": wx.ID_CANCEL, "yes": wx.ID_YES, "no": wx.ID_NO}.get(result, wx.ID_CANCEL)
    title = d.GetTitle()
    if d.IsModal():
        d.EndModal(code)
    else:
        d.Close()
    return {"closed": True, "title": title}


# ---------------------------------------------------------------------------------------------
# launcher / rooms / commands
# ---------------------------------------------------------------------------------------------

LAUNCHER_ITEMS = {"alternate construct": 311, "developer workspace": 331, "empty scene": 351, "factory scene": 371}


def auto_launcher(startup="Empty Scene"):
    """Dismiss the start-up 'Launcher' dialog by pressing its Open Scene button."""
    dlg = None
    for w in _visible_tops():
        if isinstance(w, wx.Dialog) and w.GetTitle() == "Launcher":
            dlg = w
    if dlg is None:
        return {"launcher": False}
    cv = dlg.GetChildren()[0]
    h = cv.GetHandle()
    y = LAUNCHER_ITEMS.get(startup.lower())
    if y:
        user32.PostMessageW(h, WM_LBUTTONDOWN, MK_LBUTTON, _lparam(60, y))
        user32.PostMessageW(h, WM_LBUTTONUP, 0, _lparam(60, y))
    user32.PostMessageW(h, WM_LBUTTONDOWN, MK_LBUTTON, _lparam(80, 520))
    user32.PostMessageW(h, WM_LBUTTONUP, 0, _lparam(80, 520))
    return {"launcher": True, "clicked": "Open Scene", "startup": startup}


ROOMS = {"pose": poser.kCmdCodePOSEROOM, "material": poser.kCmdCodeMATERIALROOM, "face": poser.kCmdCodeFACEROOM
         if hasattr(poser, "kCmdCodeFACEROOM") else None, "hair": poser.kCmdCodeHAIRROOM,
         "cloth": getattr(poser, "kCmdCodeCLOTHROOM", None), "setup": poser.kCmdCodeSETUPROOM,
         "fitting": poser.kCmdCodeFITTINGROOM, "content": poser.kCmdCodeCONTENTROOM}


def ui_room(name=None):
    if name:
        code = ROOMS.get(name.lower())
        if code is None:
            raise ToolError("unknown room %r; choose from %s" % (name, [k for k, v in ROOMS.items() if v is not None]))
        poser.SetCurrentRoom(code)
    cur = poser.CurrentRoom()
    return {"current_room_code": cur, "available": poser.Rooms(),
            "names": {k: v for k, v in ROOMS.items() if v is not None}}


def ui_palette(name, show=None):
    """Show/hide/query a palette: joint, group, library, walk, animation, pandp."""
    ids = {"joint": poser.kCmdCodeJOINTPALETTE, "group": poser.kCmdCodeGROUPPALETTE,
           "library": poser.kCmdCodeLIBRARYPALETTE, "walk": poser.kCmdCodeWALKPALETTE,
           "animation": poser.kCmdCodeANIMATIONPALETTE, "pandp": poser.kCmdCodePANDPPALETTE}
    if name.lower() not in ids:
        raise ToolError("palettes: %s" % list(ids))
    pal = poser.PaletteById(ids[name.lower()])
    info = {"palette": name, "doc": [m for m in dir(pal) if not m.startswith("_")]}
    if show is not None:
        (pal.Show if show else pal.Hide)()
    return info


def ui_command(code):
    """poser.ProcessCommand(code) - send a Poser command id (see kCmdCode* constants)."""
    poser.ProcessCommand(int(code))
    return {"sent": int(code)}
