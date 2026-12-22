"""Poser MCP server: exposes the PoserBridge API (running inside Poser 14) as MCP tools.

Tool list is generated from docs/api_intro.json (regenerate with `python poser_mcp/gen_tools.py` while
Poser is running).  Image-producing tools return the image inline so an agent can inspect it.
"""
import base64
import io
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from client import PoserClient, BridgeError, BridgeUnavailable  # noqa: E402

import mcp.types as types  # noqa: E402
from mcp.server import Server  # noqa: E402
from mcp.server.stdio import stdio_server  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
INTRO = os.path.join(HERE, "..", "docs", "api_intro.json")
POSER_EXE = os.environ.get("POSER_EXE", r"X:\coding_projects\software-mcps\Poser 14.0.516\Poser.exe")
IMAGE_TOOLS = {"render": "path", "render_preview": "path", "viewport_screenshot": "path", "ui_screenshot": "path"}
SKIP = {"hello"}

client = PoserClient()
server = Server("poser")


def parse_sig(sig):
    """'(a, b=1, *, c=None)' -> [(name, has_default)]"""
    import ast
    fn = ast.parse("def f%s: pass" % sig).body[0]
    a = fn.args
    out = []
    pos = a.posonlyargs + a.args
    nd = len(a.defaults)
    for i, arg in enumerate(pos):
        out.append((arg.arg, i >= len(pos) - nd))
    for arg, d in zip(a.kwonlyargs, a.kw_defaults):
        out.append((arg.arg, d is not None))
    return [(n, d) for n, d in out if n != "_"]


def load_tools():
    tools = []
    try:
        intro = json.load(open(INTRO))
    except Exception:
        intro = {}
    for name, info in sorted(intro.items()):
        if name in SKIP:
            continue
        params = parse_sig(info["sig"])
        props = {n: {"description": n} for n, _ in params}
        req = [n for n, d in params if not d]
        desc = (info["doc"] or name.replace("_", " ")).strip()
        desc += "\nSignature: %s%s" % (name, info["sig"])
        if name in IMAGE_TOOLS:
            desc += "\n(Returns the resulting image inline.)"
        tools.append(types.Tool(name=name, description=desc,
                                inputSchema={"type": "object", "properties": props, "required": req,
                                             "additionalProperties": True}))
    tools += [
        types.Tool(name="poser_exec",
                   description="Run arbitrary Python inside Poser (full `poser` module; persistent namespace; value of the "
                               "last expression is returned). Use for anything the typed tools do not cover.",
                   inputSchema={"type": "object", "properties": {"code": {"type": "string"},
                                "timeout": {"type": "number"}}, "required": ["code"]}),
        types.Tool(name="poser_status", description="Is Poser running and the bridge reachable? Busy/scene state.",
                   inputSchema={"type": "object", "properties": {}}),
        types.Tool(name="poser_launch", description="Start Poser (if not running) and wait for the bridge.",
                   inputSchema={"type": "object", "properties": {"wait": {"type": "number"}}}),
        types.Tool(name="poser_reload", description="Hot-reload the bridge API modules inside Poser.",
                   inputSchema={"type": "object", "properties": {}}),
        types.Tool(name="image_compare",
                   description="Score an image (e.g. a render) against a reference: PSNR, SSIM, mean error, colour "
                               "offset, per-region error grid; returns a side-by-side + error-heatmap sheet inline. "
                               "Use it to iterate a scene toward a target picture. crop/reference_crop = "
                               "[left,top,right,bottom] to score one region.",
                   inputSchema={"type": "object", "properties": {
                       "image": {"type": "string"}, "reference": {"type": "string"}, "out": {"type": "string"},
                       "crop": {"type": "array", "items": {"type": "number"}},
                       "reference_crop": {"type": "array", "items": {"type": "number"}},
                       "grid": {"type": "integer"}}, "required": ["image", "reference"]}),
        types.Tool(name="view_image", description="Return an image file from disk inline (e.g. a previous render).",
                   inputSchema={"type": "object", "properties": {"path": {"type": "string"},
                                "max_size": {"type": "integer"}}, "required": ["path"]}),
    ]
    return tools


TOOLS = load_tools()
NAMES = {t.name for t in TOOLS}


def image_content(path, max_size=1280):
    from PIL import Image
    im = Image.open(path)
    if im.mode not in ("RGB", "L"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im.convert("RGBA"), mask=im.convert("RGBA").split()[3])
        im = bg
    if max(im.size) > max_size:
        im.thumbnail((max_size, max_size))
    buf = io.BytesIO()
    im.convert("RGB").save(buf, "JPEG", quality=88)
    return types.ImageContent(type="image", mimeType="image/jpeg", data=base64.b64encode(buf.getvalue()).decode())


def text(o):
    return types.TextContent(type="text", text=o if isinstance(o, str) else json.dumps(o, indent=1, default=str))


@server.list_tools()
async def list_tools():
    return TOOLS


@server.call_tool()
async def call_tool(name, arguments):
    arguments = arguments or {}
    import anyio
    return await anyio.to_thread.run_sync(_dispatch, name, arguments)


def _dispatch(name, args):
    try:
        if name == "poser_status":
            return [text(client.ping())]
        if name == "poser_launch":
            if client.is_up():
                return [text("already running: %s" % json.dumps(client.ping()))]
            subprocess.Popen([POSER_EXE], cwd=os.path.dirname(POSER_EXE))
            import time
            t0 = time.time()
            while time.time() - t0 < float(args.get("wait", 180)):
                if client.is_up():
                    return [text(client.ping())]
                time.sleep(3)
            return [text("launched, bridge not up yet")]
        if name == "poser_reload":
            return [text(client.reload())]
        if name == "image_compare":
            from imgtools import image_compare
            r = image_compare(**args)
            return [text(r), image_content(r["sheet"], 2400)]
        if name == "view_image":
            return [image_content(args["path"], int(args.get("max_size", 1280)))]
        if name == "poser_exec":
            r = client.exec(args["code"], timeout=int(args.get("timeout", 600)), full=True)
            out = ""
            if r.get("stdout"):
                out += r["stdout"] + "\n"
            return [text(out + json.dumps(r.get("result"), indent=1, default=str))]
        if name not in NAMES:
            return [text("unknown tool %s" % name)]
        timeout = int(args.pop("_timeout", 1800 if name.startswith("render") else 600))
        r = client.call(name, timeout=timeout, **args)
        content = [text(r)]
        if name in IMAGE_TOOLS:
            p = args.get(IMAGE_TOOLS[name])
            if isinstance(r, dict):
                p = r.get("path") or p
            if p and os.path.exists(p):
                content.append(image_content(p))
        elif isinstance(r, dict) and r.get("sheet") and os.path.exists(r["sheet"]):
            content.append(image_content(r["sheet"]))
        return content
    except BridgeUnavailable as e:
        raise RuntimeError(str(e))
    except BridgeError as e:
        raise RuntimeError(str(e))


async def main():
    async with stdio_server() as (r, w):
        await server.run(r, w, server.create_initialization_options())

if __name__ == "__main__":
    import anyio
    anyio.run(main)
