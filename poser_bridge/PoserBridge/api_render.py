"""Rendering, render settings, previews, movies."""
import os
import time

import poser

from api_util import ToolError, scene, rnd, get_attrs, set_attrs, find_actor, resolve_path
import api_scene
import api_ui

ENGINES = api_scene.ENGINES
ENGINE_NAMES = api_scene.ENGINE_NAMES

FIREFLY_ALIASES = {
    "pixel_samples": "PixelSamples", "raytracing": "RayTracing", "ray_tracing": "RayTracing",
    "bounces": "MaxRayDepth", "max_ray_depth": "MaxRayDepth", "gi": "UseGI", "use_gi": "UseGI",
    "gi_bounces": "GINumBounces", "gi_samples": "GINumSamples", "gi_intensity": "GIIntensity",
    "shadows": "Shadows", "shading_rate": "MinShadingRate", "min_shading_rate": "MinShadingRate",
    "texture_filtering": "TextureFiltering", "depth_of_field": "DepthOfField", "motion_blur": "MotionBlur",
    "toon_outline": "DrawToonOutline", "sss": "UseSSS", "displacement": "Displacement",
    "smooth_polys": "SmoothPolys", "gamma": "Gamma", "use_gamma": "UseGamma", "exposure": "ToneExposure",
    "tone_mapper": "ToneMapper", "filter_size": "FilterSize", "filter_type": "FilterType",
    "bucket_size": "BucketSize", "irradiance_cache": "UseIrradianceCache", "max_error": "MaxError",
    "gi_only": "GIOnlyRender", "hdri": "HDRIOutput", "accelerator": "RayAccelerator",
}
SUPERFLY_ALIASES = {
    "samples": "PixelSamples", "pixel_samples": "PixelSamples", "bounces": "MaxBounces",
    "max_bounces": "MaxBounces", "min_bounces": "MinBounces", "diffuse_bounces": "DiffuseBounces",
    "glossy_bounces": "GlossyBounces", "transmission_bounces": "TransmissionBounces",
    "transparent_bounces": "MaxTransparentBounces", "depth_of_field": "DepthOfField", "motion_blur": "MotionBlur",
    "clamp_direct": "ClampDirectSamples", "clamp_indirect": "ClampIndirectSamples",
    "caustics_reflective": "ReflectiveCaustics", "caustics_refractive": "RefractiveCaustics",
    "device": "Device", "bucket_size": "BucketSize", "progressive": "ProgressiveRefinement",
    "filter_glossy": "FilterGlossy", "ao_samples": "AOSamples", "diffuse_samples": "DiffuseSamples",
    "glossy_samples": "GlossySamples", "transmission_samples": "TransmissionSamples",
    "subsurface_samples": "SubsurfaceSamples", "volume_samples": "VolumeSamples",
    "mesh_light_samples": "MeshLightSamples",
}


def _opts(engine):
    sc = scene()
    return sc.CurrentFireFlyOptions() if engine == "firefly" else sc.CurrentSuperFlyOptions()


def render_settings_get(engine=None):
    sc = scene()
    cur = ENGINE_NAMES.get(sc.CurrentRenderEngine())
    d = {"engine": cur, "output_res": list(sc.OutputRes()), "resolution_scale": sc.ResolutionScale(),
         "dim_autoscale": sc.RenderDimAutoscale(), "output_range": list(sc.OutputRange()),
         "anti_aliased": bool(sc.RenderAntiAliased()), "cast_shadows": bool(sc.RenderCastShadows()),
         "bump_maps": bool(sc.RenderBumpMaps()), "texture_maps": bool(sc.RenderTextureMaps()),
         "render_over": sc.RenderOverType(), "ignore_shader_trees": bool(sc.RenderIgnoreShaderTrees()),
         "render_threads": poser.NumRenderThreads(), "render_in_separate_process": bool(poser.RenderInSeparateProcess())}
    for eng in ([engine] if engine else ["firefly", "superfly"]):
        if eng in ("firefly", "superfly"):
            o = _opts(eng)
            d[eng] = get_attrs(o)
    d["engine_options"] = sorted(ENGINES)
    return d


def render_settings_set(engine=None, width=None, height=None, resolution_scale=None, firefly=None, superfly=None,
                        anti_aliased=None, cast_shadows=None, bump_maps=None, texture_maps=None, render_over=None,
                        threads=None, separate_process=None, ignore_shader_trees=None, output_range=None,
                        dim_autoscale="exact"):
    """firefly / superfly are dicts of option names (Poser's FireFly/SuperFly option names, or aliases like
    pixel_samples, gi, bounces, samples, ...)."""
    sc = scene()
    done = {}
    if engine:
        if engine.lower() not in ENGINES:
            raise ToolError("engine must be one of %s" % sorted(ENGINES))
        sc.SetCurrentRenderEngine(ENGINES[engine.lower()]); done["engine"] = engine
    if dim_autoscale is not None and (width or height):
        sc.SetRenderDimAutoscale({"exact": 0, "fit": 1, "match": 2}.get(dim_autoscale, dim_autoscale))
    if width or height:
        cw, ch = sc.OutputRes()
        sc.SetOutputRes(int(width or cw), int(height or ch)); done["output_res"] = [int(width or cw), int(height or ch)]
    if resolution_scale is not None:
        sc.SetResolutionScale({"full": 0, "half": 1, "quarter": 2}.get(resolution_scale, resolution_scale))
    for key, fn in (("anti_aliased", sc.SetRenderAntiAliased), ("cast_shadows", sc.SetRenderCastShadows),
                    ("bump_maps", sc.SetRenderBumpMaps), ("texture_maps", sc.SetRenderTextureMaps),
                    ("ignore_shader_trees", sc.SetRenderIgnoreShaderTrees)):
        v = locals()[key]
        if v is not None:
            fn(1 if v else 0); done[key] = bool(v)
    if render_over is not None:
        sc.SetRenderOverType({"color": 0, "black": 1, "background": 2, "shader": 3}.get(render_over, render_over))
    if output_range is not None:
        sc.SetOutputRange(int(output_range[0]), int(output_range[1]))
    if threads is not None:
        poser.SetNumRenderThreads(int(threads))
    if separate_process is not None:
        poser.SetRenderInSeparateProcess(1 if separate_process else 0)
    errs = {}
    for label, vals, aliases in (("firefly", firefly, FIREFLY_ALIASES), ("superfly", superfly, SUPERFLY_ALIASES)):
        if vals:
            o = _opts(label)
            if label == "firefly" and any(k in ("pixel_samples", "PixelSamples", "RayTracing", "ray_tracing", "shading_rate")
                                           for k in vals):
                try:
                    o.SetManual(1)
                except Exception:
                    pass
            mapped = {}
            for k, v in vals.items():
                mapped[aliases.get(k, k)] = v
            a, e = set_attrs(o, mapped)
            done[label] = a
            if e:
                errs[label] = e
    if errs:
        done["errors"] = errs
    return done


# ---------------------------------------------------------------------------------------------
# rendering
# ---------------------------------------------------------------------------------------------

def _fix_size(path, width, height):
    try:
        from PIL import Image
        im = Image.open(path)
        return list(im.size)
    except Exception:
        return None


def render(path, engine=None, width=None, height=None, firefly=None, superfly=None, camera=None, frame=None,
           fmt=None, quality=None, background=None, transparent=None, keep_settings=False):
    """Render the current scene and save it to `path` (png/jpg/tif/bmp). Blocks until finished."""
    sc = scene()
    path = os.path.abspath(path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    prev = {"engine": sc.CurrentRenderEngine(), "res": sc.OutputRes(), "camera": sc.CurrentCamera(),
            "autoscale": sc.RenderDimAutoscale(), "frame": sc.Frame()}
    prev_over = None
    changes = render_settings_set(engine=engine, width=width, height=height, firefly=firefly, superfly=superfly)
    if camera:
        sc.SetCurrentCamera(find_actor(camera))
    if frame is not None:
        sc.SetFrame(int(frame))
    if transparent:
        prev_over = sc.RenderOverType()
        sc.SetRenderOverType(1)
    elif background is not None:
        pass
    eng_name = ENGINE_NAMES.get(sc.CurrentRenderEngine())
    t0 = time.time()
    try:
        sc.Render()
        dt = time.time() - t0
        ext = (fmt or os.path.splitext(path)[1].lstrip(".") or "png").lower()
        if quality is not None and ext in ("jpg", "jpeg"):
            sc.SaveImage("jpg", path, int(quality))
        else:
            sc.SaveImage("jpeg" if ext == "jpg" and False else ext, path)
    finally:
        if prev_over is not None:
            sc.SetRenderOverType(prev_over)
        if not keep_settings:
            try:
                sc.SetCurrentRenderEngine(prev["engine"])
                sc.SetOutputRes(*prev["res"])
                sc.SetRenderDimAutoscale(prev["autoscale"])
                if camera and prev["camera"] is not None:
                    sc.SetCurrentCamera(prev["camera"])
            except Exception:
                pass
    if not os.path.exists(path):
        raise ToolError("render finished but no image was written to %s" % path)
    return {"path": path, "engine": eng_name, "seconds": round(dt, 2), "size": _fix_size(path, width, height),
            "bytes": os.path.getsize(path), "settings": changes}


def render_preview(path, width=640, height=480, camera=None, engine="preview"):
    """Fast preview image (OpenGL 'Preview' engine by default, ~1 second)."""
    return render(path, engine=engine, width=width, height=height, camera=camera)


def render_to_queue(path, width=None, height=None, is_movie=False):
    """Hand the render to Poser's Queue Manager (separate process; Poser stays responsive)."""
    sc = scene()
    w, h = sc.OutputRes()
    sc.RenderToQueue(os.path.abspath(path), int(width or w), int(height or h), 1 if is_movie else 0)
    return {"queued": os.path.abspath(path)}


def render_animation(folder, basename="frame", start=None, end=None, engine=None, width=None, height=None,
                     fmt="png", firefly=None, superfly=None, make_movie=None, fps=None):
    """Render a frame range to numbered images; optionally assemble a movie (Poser's MovieMaker)."""
    sc = scene()
    render_settings_set(engine=engine, width=width, height=height, firefly=firefly, superfly=superfly)
    mm = sc.MovieMaker()
    if start is not None:
        mm.SetOutputStartFrame(int(start))
    if end is not None:
        mm.SetOutputEndFrame(int(end))
    os.makedirs(folder, exist_ok=True)
    out = os.path.join(os.path.abspath(folder), "%s_0000.%s" % (basename, fmt))
    t0 = time.time()
    ok = mm.RenderImages(out)
    res = {"frames_pattern": out, "ok": bool(ok), "seconds": round(time.time() - t0, 1),
           "files": sorted(os.listdir(folder))[:5]}
    if make_movie:
        res["movie_formats"] = mm.OutputFormats()
        try:
            res["movie_ok"] = bool(mm.MakeMovie(os.path.abspath(make_movie)))
        except Exception as e:
            res["movie_error"] = repr(e)
    return res


def movie_formats():
    mm = scene().MovieMaker()
    return {"formats": mm.OutputFormats(), "current": mm.MovieFormat(), "frame_options": mm.FrameOptions()}


def viewport_screenshot(path):
    """Capture Poser's main window (the live viewport + UI) as a PNG."""
    return api_ui.ui_screenshot(path, target="main")
