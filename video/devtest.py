import os,sys,time,runpy
os.environ["SHOT"]="1"; sys.path.insert(0,"../examples")
from lib import *
runpy.run_path("../examples/scene7.py")
for dev in ["AMD Ryzen 7 9800X3D 8-Core Processor", ""]:
    call("render_settings_set", superfly={"Device": dev})
    t=time.time(); r=call("render",path=os.path.abspath("t.png"),engine="superfly",width=960,height=540,superfly={"PixelSamples":28,"Device":dev},timeout=900)
    print(repr(dev), round(time.time()-t,1), flush=True)
