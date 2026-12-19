# Poser MCP

Lets an AI agent drive **Poser 14** (tested on 14.0.516, trial build) through code - no mouse clicks needed.

```
agent <-MCP/stdio-> poser_mcp/server.py <-TCP 127.0.0.1:47821-> PoserBridge add-on (inside Poser) -> poser Python API
```

* `poser_bridge/PoserBridge` - add-on that Poser auto-loads from `Runtime/Python/addons/PoserBridge`
  (symlinked into the Poser install). It runs a localhost-only, token-authenticated JSON server and executes every
  request on Poser's GUI thread. `api_*.py` modules are hot-reloadable (`poser_reload`) without restarting Poser.
* `poser_mcp/server.py` - the MCP server (110+ tools, generated from `docs/api_intro.json`; regenerate with
  `python poser_mcp/gen_tools.py` while Poser is running). Image tools (`render`, `render_preview`,
  `viewport_screenshot`, `ui_screenshot`, `view_image`) return the picture inline so the agent can look at it and iterate.
* `.mcp.json` - ready-made config (`python .../poser_mcp/server.py`). Requires `pip install mcp pillow`.

## Tool groups
| area | tools |
|---|---|
| scene | `scene_info/new/open/save/close/set`, `undo/redo`, `select`, `keyframes_*`, `project_point` |
| actors/figures | `actor_info/set/parameters/delete/duplicate`, `figure_*`, `pose_get/set`, `figure_parts` |
| content | `library_browse/load`, `import_model`, `export_scene/export_options`, `mesh_create`, `mesh_primitive` (box, sphere, torus, lathe, terrain...) |
| lights/cameras | `light_create/set/list`, `camera_create/set/list` |
| materials | `material_set` (presets: chrome, glass, neon, gold...), `material_get`, full shader-node editing (`shader_node_add/set/connect/disconnect/delete`), `world_set/info` |
| rendering | `render` (SuperFly/FireFly/Preview/Sketch), `render_preview`, `render_settings_get/set`, `render_animation`, `render_to_queue` |
| geometry | `mesh_get` (read verts/faces), `mesh_edit` (offset/scale/noise/twist/bend/taper or replace verts), `actor_array` |
| morphs | `morph_list`, `morph_set` (bulk dials) |
| framing/lighting | `camera_frame` (auto-frame targets from azimuth/elevation), `light_rig` (three_point/studio/sunset/rim/top), `actor_look_at` |
| multi-render | `turntable` (orbit renders + contact sheet shown inline), `render_multi_camera`, `make_contact_sheet` |
| scene state | `snapshot_save/restore/list` (rollback while iterating), `scene_outline`, `scene_stats`, `material_bulk_set`, `batch` (many calls, one round trip), `environment_check` |
| GUI parity | `ui_menu_list/invoke` (every menu command), `ui_click/drag/scroll/key/type`, `ui_screenshot`, `ui_room`, `ui_palette`, dialogs |
| escape hatch | `poser_exec` - arbitrary Python in Poser (full `poser` module) |
| lifecycle | `poser_status`, `poser_launch`, `poser_reload` |

## Notes / limitations
* The trial library only ships the Andy mannequin + primitives; the examples build everything else procedurally.
* Units are Poser units (1 PNU = 8 ft); `examples/lib.py` lets scenes be written in meters.
* Legs use IK by default - turn it off (`figure_set ik={"LeftLeg":false,"RightLeg":false}`) before bending thighs.
* In SuperFly, textures/procedural nodes must feed the **PoserSurface** root (see `lib.checker`).
* World light: `world_set(world_color=[r,g,b])` (uniform) or `sky=` / `environment_image=`; `cast_light` is enabled automatically.

## Examples (`examples/sceneN.py` -> `renders/*.png`, 1280x960 SuperFly)
1. `01_chrome_butler_sky_mansion` 2. `02_neon_server_room_robot` 3. `03_bliss_dreamscape_crt_clouds`
4. `04_blobject_plaza_dance` 5. `05_cyber_disco_trio` 6. `06_robot_at_1999_pc`
7. `07_megacity_giant_chrome_robot` (~0.75M faces: towers, 10k+ lit windows, traffic trails, drone swarm)
8. `08_y2k_ball_pit_robot` (1.6M faces of glossy balls)
9. `09_orbital_station_galaxy_robot` (~0.7M faces: spiral galaxy, asteroid belt, rings, planet)

### Heavy scenes
`examples/lib.py` has a `Geo` accumulator: build thousands of boxes/spheres/quads in Python and send them as a few big
meshes with `mesh_create` (120k faces take ~1.5 s). Millions of faces render fine in SuperFly.

## Showreel video
`video/make_video.py` renders 1920x1080 SuperFly frames for 9 shots (camera paths + pose animation), `video/run_all.py` batches them with Poser restarts (long sessions slow down), `video/audio.py` synthesizes the soundtrack and `video/assemble.py` interpolates 8->24 fps, crossfades and muxes the audio into `video/showreel.mp4` (~110 s).
