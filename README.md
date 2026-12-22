# Poser MCP

Lets an AI agent drive **Poser 14** (tested on 14.0.516, trial build) through code - no mouse clicks needed.

```
agent <-MCP/stdio-> poser_mcp/server.py <-TCP 127.0.0.1:47821-> PoserBridge add-on (inside Poser) -> poser Python API
```

* `poser_bridge/PoserBridge` - add-on that Poser auto-loads from `Runtime/Python/addons/PoserBridge`
  (symlinked into the Poser install). It runs a localhost-only, token-authenticated JSON server and executes every
  request on Poser's GUI thread. `api_*.py` modules are hot-reloadable (`poser_reload`) without restarting Poser.
* `poser_mcp/server.py` - the MCP server (135 tools, generated from `docs/api_intro.json`; regenerate with
  `python poser_mcp/gen_tools.py` while Poser is running). Image tools (`render`, `render_preview`,
  `viewport_screenshot`, `ui_screenshot`, `view_image`) return the picture inline so the agent can look at it and iterate.
* `.mcp.json` - ready-made config (`python .../poser_mcp/server.py`). Requires `pip install mcp pillow`.

## Tool groups
| area | tools |
|---|---|
| scene | `scene_info/new/open/save/close/set/refresh`, `undo/redo`, `select`, `keyframes_*`, `project_point` |
| actors/figures | `actor_info/set/parameters/delete/duplicate`, `figure_*`, `pose_get/set`, `pose_presets`, `pose_preset` (stand, tpose, wave, cheer, point, reach, think, shrug, bow, hero, dance, sit, run, walk, crouch), `figure_parts`, `delete_props` (bulk delete by name pattern / kind, with `dry_run`) |
| content | `library_browse/load`, `import_model`, `export_scene/export_options`, `mesh_create`, `mesh_primitive` (box, sphere, torus, cylinder, cone, dome, pyramid, steps, checker_floor, lathe, terrain...) |
| lights/cameras | `light_create/set/list`, `camera_create/set/list`, `camera_path` (keyframe a camera along waypoints, or make it current) |
| materials | `material_set` (presets: chrome, glass, neon, gold, plastic, rubber, emissive, hologram, water, wood, carpet, beige_plastic, clear_plastic, milk_glass...), `material_get`, full shader-node editing (`shader_node_add/set/connect/disconnect/delete`), `world_set/info`, `world_gradient` (procedural sky/backdrop gradient with sun, glow, stars) |
| rendering | `render` (SuperFly/FireFly/Preview/Sketch), `render_preview`, `render_settings_get/set`, `render_animation`, `render_to_queue` |
| geometry | `mesh_get` (read verts/faces), `mesh_edit` (offset/scale/noise/twist/bend/taper or replace verts), `actor_array` |
| morphs | `morph_list`, `morph_set` (bulk dials) |
| framing/lighting | `camera_frame` (auto-frame targets from azimuth/elevation), `light_rig` (three_point/studio/sunset/rim/top), `actor_look_at` |
| multi-render | `turntable` (orbit renders + contact sheet shown inline), `render_multi_camera`, `make_contact_sheet` |
| scene state | `snapshot_save/restore/list` (rollback while iterating), `scene_outline`, `scene_stats`, `material_bulk_set`, `batch` (many calls, one round trip), `environment_check` |
| reference matching | `image_compare` (PSNR / SSIM / colour offset / per-region error grid vs a target picture, returns side-by-side + error heatmap inline), `background_image` (reference behind viewport/render), `image_card` (emissive or diffuse textured card sized to an image) |
| deformers | `magnet_create` (sculpt figure parts / props: move, inflate, rotate within a falloff zone), `wave_create` |
| hair & sims | `hair_grow` / `hair_set` / `hair_list` (Poser strand hair on a prop growth surface: length, density, kink, clumping, dynamics), `simulations_list` / `simulation_run` (run or clear cloth / bullet sims set up in the GUI; Poser 14's Python cannot create them) |
| material presets | adds `skin`, `latex`, `hair`, `velvet` to the existing presets |
| GUI parity | `ui_menu_list/invoke` (every menu command), `ui_click/drag/scroll/key/type`, `ui_screenshot`, `ui_room`, `ui_palette`, dialogs |
| escape hatch | `poser_exec` - arbitrary Python in Poser (full `poser` module) |
| lifecycle | `poser_status`, `poser_launch`, `poser_reload` |

## Notes / limitations
* The trial library only ships the Andy mannequin + primitives; the examples build everything else procedurally.
* Units are Poser units (1 PNU = 8 ft); `examples/lib.py` lets scenes be written in meters.
* Legs use IK by default - turn it off (`figure_set ik={\"LeftLeg\":false,\"RightLeg\":false}`) before bending thighs;
  `pose_preset` does this automatically for presets that bend the legs (and `lib.pose_free()` does it before a custom pose dict).
* In SuperFly, textures/procedural nodes must feed the **PoserSurface** root (see `lib.checker`).
* World light: `world_set(world_color=[r,g,b])` (uniform), `sky=`, `environment_image=` or `world_gradient(...)`
  (writes a gradient/sun/stars JPG and sets it as environment in one call); `cast_light` is enabled automatically.
* `mesh_create` and `material_set` no longer redraw the viewport after every call (this makes building hundreds of
  primitives much faster). Renderers always use the current scene; call `scene_refresh` when you need the live
  Poser viewport / `ui_screenshot` to update.
* `lib.render(name, w, h, samples, superfly={...})` merges a `superfly` dict into the explicit render options (it used
  to pop the key twice and raise `KeyError`).
* SuperFly render cost grows with the number of emissive objects: many small neon/emissive props act as mesh lights.
  Merge repeated neon bits into one `Geo` mesh, keep only a few large light panels, and lower `PixelSamples` while iterating.
* Sky/environment: `examples/lib.env_sky(name, top, horizon, bottom, sun={azimuth, elevation, color, size, glow}, glow, stars, strength)`
  generates `renders/env/<name>.jpg` and sets it as the scene environment. Azimuth convention: the camera facing -Z sees
  azimuth 270 dead center; 0 = +X (right), 90 = +Z (behind camera), 180 = -X (left).

## Examples (`examples/sceneN.py` -> `renders/*.png`)
1. `01_chrome_butler_sky_mansion` 2. `02_neon_server_room_robot` 3. `03_bliss_dreamscape_crt_clouds`
4. `04_blobject_plaza_dance` 5. `05_cyber_disco_trio` 6. `06_robot_at_1999_pc`
7. `07_megacity_giant_chrome_robot` (~0.75M faces: towers, 10k+ lit windows, traffic trails, drone swarm)
8. `08_y2k_ball_pit_robot` (1.6M faces of glossy balls)
9. `09_orbital_station_galaxy_robot` (~0.7M faces: spiral galaxy, asteroid belt, rings, planet)

### Robots, liminal spaces, 90s/2000s nostalgia and Y2K (renders 10-29)
New robot builders live in `examples/robots.py` (`retro_bot`, `astro_bot`, `robo_dog`, `orb_bot`, `office_bot`, `mech_bot`,
all facing +Z); `examples/lib.py` adds `box/cyl/sph/tor/panel/side_panels/env_sky/Geo/tile_floor/pose_preset/pose_free`.

10. `10_liminal_mall_atrium_robot` - empty neon mall atrium at night, checker floor, glowing orb guard bot by the fountain
11. `11_poolrooms_chrome_diver` - endless tiled indoor pools, chrome android wading through
12. `12_backrooms_office_bot` - mono-yellow backrooms corridors, CRT-headed clerk bot with a mug
13. `13_nineties_bedroom_toy_robot` - 90s kid's bedroom at night, tin toy robot on the rug, CRT TV, glow stars
14. `14_twin_sunset_droid` - chrome android and astro droid watching twin suns over the desert
15. `15_chrome_city_mech_walk` - giant mech striding through a chrome city canyon at dusk
16. `16_laundromat_astromech` - late-night 24h laundromat, astro droid among spinning washers
17. `17_hotel_hallway_bellhop` - long hotel corridor, gold android bellhop with luggage cart
18. `18_airport_terminal_sunset` - empty airport gate at sunset, chrome android alone by the window
19. `19_robot_dog_living_room` - 2000s living room, robot pup on the rug, CRT TV, console and controller
20. `20_gas_station_night` - lonely desert highway gas station at 2AM, clerk bot, pickup truck, neon pole sign
21. `21_cyber_cafe_y2k` - Y2K internet cafe, translucent bondi-blue all-in-one PCs, orb-bot waiter with a tray
22. `22_y2k_utopia_skyway` - daytime white-and-chrome city of tomorrow, jetpack android over the skyway, monorail
23. `23_video_rental_store` - 90s video rental store, walls of VHS spines, neon signs, CRT-headed clerk at the counter
24. `24_arcade_night` - 90s arcade at night, retro tin robot cheering in front of glowing cabinets and claw machine
25. `25_bowling_alley_90s` - 90s bowling alley, chrome android bowling, bright retro masking unit, ball returns
26. `26_liminal_subway_platform` - empty night subway platform, orb bot with a suitcase, train arriving
27. `27_chrome_diner_dusk` - retro chrome diner at dusk, dome-headed waiter droid, milkshake, jukebox, booths
28. `28_empty_cinema_android` - empty movie theater, chrome android alone in red seats, giant robot movie on screen
29. `29_y2k_newyear_rooftop_party` - midnight 1999 -> 2000 rooftop party, chrome android + robots, neon "2000", fireworks

Scenes 10-29 render at 1024x768 (SuperFly, 32 samples, reduced bounces) to keep 20 renders practical; pass
`samples=`, `w=`, `h=` to `lib.render(...)` for larger finals.

### Bonus scene 30: Poser 14 loading screen recreation
`examples/scene30.py` rebuilds the Poser 14 splash screen ("Polar Pod") as a real 3D Poser scene at the reference
artwork's native 1580x1090: a white glossy ring pod in a curved cream cabin, three rounded dark-framed windows onto a
procedural cloud-sea sky (`renders/env/poser14_clouds.jpg`, generated on first run), a red scoop chair and a reclining
woman in a white latex suit. The trial library only has the Andy mannequin, so she is **sculpted from scratch** in
`examples/woman.py`: ~60 tapered capsules / ellipsoids / tori blended as a signed-distance field and meshed with
marching cubes (~680k faces, 8 materials: skin, latex, black bands and shoe straps, bob hair with a fringe, lips,
closed-eye lashes, red hoop earring). Every landmark is given in reference-image pixels plus a camera depth and
unprojected through the measured splash camera (f = 1716 px), so from the main camera she lands on the original
silhouette while staying a real 3D model from other angles. The scoop chair (a swept U-channel) and the thick pod
ring are fitted to the reference the same way. `python examples/woman.py --check` previews the silhouette over the
reference offline (no Poser needed). `compose()` then overlays the POSER 14 logo panel
(`examples/assets/poser14_logo.png`, pixel-exact patch of the reference) and the trial text, writing
`renders/30_poser14_loading_screen.png` (+ `..._raw.png` without the overlay). Modes: default = full render,
`--test` = fast half-res check, `--preview` = OpenGL preview.

`video/make_orbit.py` drives the same scene: it orbits the camera a full 360 degrees around the ring (120 frames,
720x405 SuperFly) and encodes `video/poser14_orbit.mp4` (8 s loop, 24 fps).

### Heavy scenes
`examples/lib.py` has a `Geo` accumulator: build thousands of boxes/spheres/quads in Python and send them as a few big
meshes with `mesh_create` / `flush_multi` (120k faces take ~1.5 s). Millions of faces render fine in SuperFly.

## Showreel video
`video/make_video.py` renders 1920x1080 SuperFly frames for 9 shots (camera paths + pose animation), `video/run_all.py` batches them with Poser restarts (long sessions slow down), `video/audio.py` synthesizes the soundtrack and `video/assemble.py` interpolates 8->24 fps, crossfades and muxes the audio into `video/showreel.mp4` (~110 s).
