# Runtime architecture

[Handoff](handoff.md) · [World compiler](world.md) · [File formats](formats.md) · [Tests](testing.md)

A single Godot scene owns a continuous world. The compiler decides where objects go, what collides and what gets streamed together. GDScript runs the simulation and manages resources. The shaders handle surface appearance, light, motion detail and distance transitions. The shipped game needs neither Python nor C++ plugins.

## Find the entry point

Open [project.godot](../game/project.godot). Its main scene, [Valley.tscn](../game/scenes/Valley.tscn), is one `Node3D` with [valley.gd](../game/scripts/valley.gd) attached. An empty view in the editor is normal. Run the project and use Godot's **Remote** scene tree to inspect live nodes.

```text
Valley
  book       archive.gd              opening, worker, illustrations, catalogue
  file       journey.gd              settings, controls, progress, recovery
  nav        wayfinding.gd           discovery, pin, recorded circuit
  input      controls.gd             held actions, gamepads, movement and look
  land       landscape.gd            terrain, streaming, collision, visibility
  player     runner.gd               movement, collision and puma presentation
  camera     orbit.gd                collision-aware follow camera and flight
  sun        skies.gd                light, time, seasons and weather
  crowd      crowd.gd                population simulation and animation
  fx         atmosphere.gd           environment effects
  traces     traces.gd               ground marks, splashes, water and weather
  frames     presentation.gd         interpolation for display
  sound      soundscape.gd           ambient, spatial, music and interface audio
  screen     ui/interface.gd         menus, HUD, overlays and focus
```

These are field names, including reference-counted helpers. The corresponding scripts live in [game/scripts](../game/scripts/) unless indicated otherwise. There is no autoload registry to edit when adding a runtime subsystem.

## Boot, travel and shutdown

1. `Valley._ready()` parses game flags, prepares the journey and graphics defaults, wires signals and opens the book. `archive.gd` loads the small title and guide resources first. The title can respond before the whole terrain has loaded.
2. `book.begin()` starts preparation. `archive.prepare()` decodes the historical map, builds `catalog.gd`, loads three puma meshes with one rig and prepares the residents. Progress and cancellation use a mutex. Keep live node and scene-tree mutations on the main thread. `book.finished()` polls completion.
3. `travel(index)` snapshots the current state where appropriate, chooses a guide arrival or resume location, and enters `loading`. `load_tick()` calls `assemble()` on first use, applies the requested season and time, resets transient effects, and asks the landscape to prioritize the destination.
4. `land.pump(11600)` works through the loading queue within a microsecond budget. `settle_world()` advances a six-tick warmup. Tick three drops the puma, snaps the camera and seeds the crowd. A graphical session submits two completed draws under the loading overlay before handing control to the player. The headless path skips those draws.
5. A successful arrival logs `Arrival` with a guide ID or `resume`, position, cell count and elapsed milliseconds. It also updates navigation and the journey. When diagnosing travel, distinguish failure to assemble from failure to populate cells or release the overlay.
6. `close_game()` coordinates a save, cancellation and frame draining. `archive.shutdown()` handles removal while loading, including graphics synchronization before joining the worker. A direct blocking join on the graphics thread can deadlock when that worker still has rendering commands in flight.

## A physics tick

The project uses Jolt at 60 physics ticks per second with a maximum of 12 physics steps per frame. GL Compatibility is the rendering baseline. Preserve the separation of simulation and rendering when profiling.

* `_physics_process` handles loading first. During play it restores simulation poses, applies camera input, advances the clock and transforms the player's movement through `camera.direction`.
* `player.step` resolves motion. `camera.advance` follows the resolved player. Valley accumulates walking distance, prioritizes nearby cells and calls `nav.update` with the new position. It updates visitor lighting, sky, crowd, effects and traces, then captures an interpolation sample.
* `_process` handles work that can vary with frame rate, including streaming, menu animation, saves, audio and interpolated display poses. `presentation.gd` restores authoritative state before the next physics step. Avoid measuring gameplay distances from an interpolated render transform.
* Photo mode has a separate fly-camera branch and returns before the normal walk simulation. Full-screen menus suspend simulation. A shutter can suppress pose updates. Exercise pausing, resuming and saving when changing any of these branches.

## Terrain and streaming

[Districts](../game/scripts/districts.gd) validates each zone and its coordinate table once, then holds the verified handles. [Catalogue](../game/scripts/catalog.gd) supplies the height field, materials, shared models and record readers. [Landscape](../game/scripts/landscape.gd) owns visible cells, collision bodies and pending work.

* Each grid cell covers 96 metres. `prioritize()` schedules work for a moving center. Priorities include distance and a layer bias. The queue is sorted in reverse and popped from the end. Switching detail changes distances and object populations.
* In `emit_cell()` layer 3 creates a static physics body on collision layer 1. Its height map uses the shared edge sample on each side. Collision triangles add buildings, stones and structures that the height field cannot represent. Visual layers 0 and 1 replace one another. Layer 2 adds detail.
* Each compressed range is read, checked and decoded independently. A bad frame sets `read_failed` and clears pending work. A missing district is an integrity failure. Investigate the [zone trio](formats.md#zone-archives) together.
* Ground, mountains, distant structures and nearby geometry use several independent representations. Check horizon silhouettes, shadows and distant views after moving something tall. Check doors and player support even if a screenshot looks right.

## Player and camera

| Concern | Where to start | Important invariant |
| --- | --- | --- |
| Walking, jumping, sprint, prowl | [runner.gd](../game/scripts/runner.gd), `step`, `push_off`, `bound_flight` | Spatial values are metres. The body is a capsule, radius 0.295 and height 0.735. It is on layer 2 and queries layer 1. |
| Safe arrival and recovery | `drop`, `open_landing`, `landing_position`, `terrace_below` | Recheck the intended level on a roof, terrace, stair, riverbank and interior. A height sample alone cannot distinguish floors. |
| Slopes, ledges, lintels | `ceiling`, `ledge_support`, `catch_edge` and [treads.gd](../game/scripts/treads.gd) | The uphill jump probe can start below the ground. Skip the height field's surface while retaining a real overhead triangle on the same body. |
| Pelt and rig | [skin.gd](../game/scripts/skin.gd), [puma.gd](../game/scripts/puma.gd), [stride.gd](../game/scripts/stride.gd), [lapping.gd](../game/scripts/lapping.gd) | The three pelts share the same 37-bone rig. The compiler samples actual motion poses for skin weighting. |
| Follow camera | [orbit.gd](../game/scripts/orbit.gd), `advance`, `keep_clear`, `trace_subject` | Follow the chest with vertical damping and swept collision tests. Check a tight turn and an orbit under a doorway. |
| Photo flight | `Valley.enter_photo`, `leave_photo`, `photograph`, [album.gd](../game/scripts/album.gd) | Keep the pre-photo orientation for resume. Photographs are separate from progress. |

Current tuning includes a gravity of 17.35, a top speed of 11.65 m/s and a floor limit of 54 degrees. These are gameplay values. Preserve the existing motion checks if you tune them.

## Residents, sound and light

[residents.gd](../game/scripts/residents.gd) loads the cast. [actor_library.gd](../game/scripts/actor_library.gd) reconstructs meshes, motion clips, joints and contact samples. [crowd.gd](../game/scripts/crowd.gd) updates nearby people, activities and animal motion. Keep clip names, body IDs, ground contacts and the [actor index](formats.md#cast-and-animals) synchronized. [yarddogs.gd](../game/scripts/yarddogs.gd), [cavies.gd](../game/scripts/cavies.gd) and [hummingbirds.gd](../game/scripts/hummingbirds.gd) handle specialized behavior.

[skies.gd](../game/scripts/skies.gd) and [almanac.gd](../game/scripts/almanac.gd) combine calendar data, weather and the sun and moon positions. [room_light.gd](../game/scripts/room_light.gd) spatially indexes indoor volumes. [room_tone.gd](../game/scripts/room_tone.gd) uses the same geometry to vary the interior acoustic response. Inspect [materials](../game/materials/) for the matching shader logic. [soundbank.gd](../game/scripts/soundbank.gd) loads Ogg data, while [soundscape.gd](../game/scripts/soundscape.gd) responds to the area, player, crowd and weather.

## Input, interface and progress

The [interface](../game/ui/interface.gd) owns menu rendering and focus. See [folio.gd](../game/ui/folio.gd) for the map and field guide, [itinerary.gd](../game/ui/itinerary.gd) for the circuit, [compare.gd](../game/ui/compare.gd) for the modern layer, [about.gd](../game/ui/about.gd) for sources, and [options.gd](../game/ui/options.gd) for settings. UI copy commonly uses paired English and Spanish strings. Put defaults and valid ranges in [journey.gd](../game/scripts/journey.gd) alongside bindings. Keep keyboard, mouse and controller actions reachable.

[wayfinding.gd](../game/scripts/wayfinding.gd) tracks visits and pins. [walk.gd](../game/scripts/walk.gd) matches an optional route to actual player movement. It cannot move the puma. An invalid circuit disables guidance while free exploration stays available. See [formats.md](formats.md) before changing indices or save fields.
