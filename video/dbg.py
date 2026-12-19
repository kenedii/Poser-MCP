import os,sys,time,runpy,math
os.environ["SHOT"]="1"
sys.path.insert(0,"../examples")
from lib import *
g=None
call("render_settings_set", separate_process=True)
for i in range(8):
    call("camera_set",name="Main Camera",translate=v([5.6*math.sin(0.5-0.05*i),1.0,5.0]),look_at=v([0,1,0]),focal=30,make_current=True)
    if i>=1: call("actor_set", name="Body", figure="Andy2", rotate=[-12, -25+i, 8])
    t=time.time()
    r=call("render",path=os.path.abspath("dbg%d.png"%i),engine="superfly",width=960,height=540,superfly={"PixelSamples":16},timeout=200)
    print(i,round(time.time()-t,1),r["bytes"],flush=True)
