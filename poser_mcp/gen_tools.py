"""Regenerate docs/api_intro.json from the live bridge (Poser must be running)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from client import PoserClient
code = '''
import inspect, api
out={}
for n in dir(api):
    f=getattr(api,n)
    if n.startswith("_") or not inspect.isfunction(f) or f.__module__=="api_util": continue
    out[n]={"sig":str(inspect.signature(f)),"doc":inspect.getdoc(f) or "","mod":f.__module__}
out
'''
r = PoserClient().exec(code)
json.dump(r, open(os.path.join(os.path.dirname(__file__), "..", "docs", "api_intro.json"), "w"), indent=1)
print(len(r), "tools")
