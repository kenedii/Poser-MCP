# Temporary probe addon: learns how Poser's embedded Python behaves, then dumps the API surface.
import poser, poseraddon, wx, threading, time, os, json, traceback, sys

OUT = r"X:\coding_projects\software-mcps\poser-mcp\docs\probe"
os.makedirs(OUT, exist_ok=True)

def w(name, obj):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        if isinstance(obj, str):
            f.write(obj)
        else:
            json.dump(obj, f, indent=1, default=repr)

def describe(obj):
    out = {}
    for n in dir(obj):
        if n.startswith("__"):
            continue
        try:
            a = getattr(obj, n)
        except Exception as e:
            out[n] = "ERR " + repr(e)
            continue
        out[n] = (getattr(a, "__doc__", None) or "")[:600] if callable(a) else "VALUE " + repr(a)[:200]
    return out

class Probe(poseraddon.Addon):
    def __init__(self):
        self.addonInfo['id'] = 'com.poserbridge.probe'
        self.addonInfo['name'] = 'PoserProbe'
        self.addonInfo['version'] = '1.0'
        self.addonInfo['observer'] = 0
        self.addonInfo['scenedata'] = 0

    def load(self):
        info = {"py": sys.version, "exe": sys.executable, "thread": threading.current_thread().name}
        try:
            info["app"] = repr(wx.GetApp())
            info["toplevel"] = [repr(x) for x in wx.GetTopLevelWindows()]
            info["wx"] = wx.version()
        except Exception:
            info["wxerr"] = traceback.format_exc()
        w("env.json", info)
        # heartbeat thread: does a pure-python thread run while Poser idles?
        def hb():
            n = 0
            while n < 40:
                time.sleep(0.5)
                n += 1
                try:
                    with open(os.path.join(OUT, "heartbeat.txt"), "w") as f:
                        f.write("%d %f" % (n, time.time()))
                except Exception:
                    pass
        threading.Thread(target=hb, daemon=True).start()
        # timer on main thread
        self.cnt = 0
        class H(wx.EvtHandler):
            pass
        self.h = H()
        self.t = wx.Timer(self.h)
        def on_t(evt):
            self.cnt += 1
            with open(os.path.join(OUT, "timer.txt"), "w") as f:
                f.write("%d %f %s" % (self.cnt, time.time(), threading.current_thread().name))
        self.h.Bind(wx.EVT_TIMER, on_t, self.t)
        self.t.Start(500)
        # API dump
        try:
            w("poser_module.json", describe(poser))
            sc = poser.Scene()
            w("Scene.json", describe(sc))
            objs = {}
            acts = sc.Actors()
            objs["actors"] = [a.Name() for a in acts]
            if acts:
                objs["actor"] = describe(acts[0])
                ps = acts[0].Parameters()
                objs["params"] = [p.Name() for p in ps][:50]
                if ps:
                    objs["parameter"] = describe(ps[0])
                try:
                    g = acts[0].Geometry()
                    objs["geometry"] = describe(g) if g else None
                except Exception as e:
                    objs["geom_err"] = repr(e)
            for nm, fn in (("firefly", lambda: sc.CurrentFireFlyOptions()),
                           ("camera", lambda: sc.CurrentCamera()),
                           ("light", lambda: sc.Lights()[0] if sc.Lights() else None),
                           ("material", lambda: sc.CurrentMaterial()),
                           ("cycles", lambda: sc.CurrentCyclesOptions() if hasattr(sc, "CurrentCyclesOptions") else None),
                           ("sketch", lambda: sc.SketchOptions() if hasattr(sc, "SketchOptions") else None),
                           ("renderengine", lambda: sc.CurrentRenderEngine()),
                           ):
                try:
                    o = fn()
                    objs[nm] = describe(o) if o is not None and not isinstance(o, (int, str, float)) else repr(o)
                except Exception as e:
                    objs[nm + "_err"] = repr(e)
            w("objects.json", objs)
            w("done.txt", "ok")
        except Exception:
            w("dump_error.txt", traceback.format_exc())

    def unload(self):
        pass

poser.RegisterAddon("com.poserbridge.probe.addon", Probe())
