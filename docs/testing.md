# Test and diagnose changes

[Build](build.md) · [Runtime](architecture.md) · [File formats](formats.md) · [Release](release.md)

Choose the smallest test that exercises your change, then test its neighbors. Scripted movement and guide samples cover specific cases. A real graphical walk is still necessary for feel, lighting, captions, readability and sound.

## Before the first build

```sh
python3 -m unittest discover -s checks -p 'test_*.py'
python3 dev.py verify
```

The unit checks need only the Python standard library. The second command compares the compiler sources, authored inputs and sound bank with the repository's 1.1.0 reference. Changed inputs are expected during development. Read the changed paths and use Git to inspect them. Do not replace the historical manifest to make an intentional change disappear.

## After building

| Command | Scope |
| --- | --- |
| `python3 dev.py test` | Checks the cast, imports into a private test profile, then runs the five suites below. |
| `python3 dev.py test --tour 8` | Also travels to eight sites, exercises movement, weather, photos and controls. Useful while iterating. |
| `python3 dev.py test --tour` | Visits all 104 sites in a non-geographic order. |
| `python3 dev.py test --paths` | Also sends the body through 3,724 entrances, then walks 340 camera and collision routes. |
| `python3 dev.py test --paths --tour` | Combined extended run. Budget tens of minutes on a CPU-only host. |
| `python3 dev.py verify --world` | Compares compiler inputs, audio and all generated data with the release reference. |
| `python3 maintenance/index_notes.py --check` | Compares the documented site and reference indexes with the built guide. |

The test runner uses an isolated XDG profile and saves logs to `build/`. It treats a nonzero exit, an engine error, a timeout or a missing successful summary as a failure. The counter values below are observations for 1.1.0. When changing coverage, inspect the difference and update the corresponding tests and notes.

| Check | What a clean 1.1.0 run exercises |
| --- | --- |
| [world.gd](../checks/world.gd) | 4,670 checks for imported fonts, icon, puma rigs, audio, maps, guide illustrations and calendar frames. |
| [journey.gd](../checks/journey.gd) | 25 checks for interrupted replacement, backups, unknown editions, wrong bounds, a second writer and guest mode. Two expected warnings simulate a changed save and a failed open. |
| [doorways.gd](../checks/doorways.gd) | 591,388 checks of indoor transitions, including partially built spaces. It samples room response and openness. |
| [takeoff.gd](../checks/takeoff.gd) | 3,072 checks above slopes and below two-sided lintels. |
| [trail.gd](../checks/trail.gd) | 77,836 checks across both recordings. It tests progression, resuming and completing the route. It drives the navigation logic from samples. Use physical tests for the body. |

To isolate a failure after import, run a single suite directly from the repository root.

```sh
godot --headless --path game --script ../checks/takeoff.gd
godot --headless --path game --script ../checks/trail.gd
godot --headless --path game --script ../checks/journey.gd
```

## Movement and camera

[entrances.gd](../checks/entrances.gd) derives approach positions from the newly built `daylight.dat`. It clusters nearby doors, streams real collision geometry, moves the player through each opening and checks overhead hits. The baseline is 3,052 rooms, 3,724 approaches, including 3,705 finished portals. A changed building count can require a reviewed fixture change.

[traversal.gd](../checks/traversal.gd) follows [routes.json](../checks/routes.json). Each route consists of X/Z waypoints in metres. List order determines which walks get active orbit input. The reference set covers 1,666 legs, about 131 km in total. The test fails on a snag, a blocked leg, a recovery or a camera alert. The scripted rescue movement after a blocked leg helps locate further faults. It cannot turn that leg into a pass.

A camera alert includes loss of sight to every sampled point on the puma, camera intersection with static geometry, an eye displacement over 1.37 m or a change of view axis over 16 degrees in one sampled step. The wrapper writes `build/camera.json` with counters and suspect frames. Inspect `study()` for their order. An isolated route is good for diagnosis. Its orbit pattern can differ from the full ordered run.

```sh
godot --headless --fixed-fps 60 --path game --script ../checks/traversal.gd -- Antisuyu
godot --headless --fixed-fps 60 --path game --script ../checks/entrances.gd
```

## Streaming expedition

[expedition.gd](../checks/expedition.gd) visits guide indices in strides of 41. It changes detail, language, date, weather, movement and camera. It checks discovery, arrival offsets, stability and other runtime conditions. `FIRST` selects the start in the test sequence. `SITES` sets the count and `LENGTH` the walking ticks per site. The wrapper uses 360 ticks. A normal run ends with `CIRCUIT` and zero failures and recoveries.

```sh
FIRST=0 SITES=4 LENGTH=360 godot --headless --fixed-fps 60 --path game --script ../checks/expedition.gd -- --guest --free-mouse
```

To collect images on a graphical host, pass a new empty absolute folder as `PLATES`. A software driver may be slow. This invocation uses a temporary output directory and prints its location.

```sh
mkdir -p build
shots=$(mktemp -d "$PWD/build/views.XXXXXXXX")
echo "$shots"
PLATES="$shots" SITES=4 LENGTH=240 godot --fixed-fps 60 --audio-driver Dummy --path game --script ../checks/expedition.gd -- --guest --free-mouse
```

## Manual acceptance walk

1. Launch `godot --path game -- --guest --plaza`. Sprint toward a stair, prowl through a narrow lane, jump uphill and then under a lintel. Orbit the camera against a wall and walk into a covered room. Listen for the transition and compare the coat shading.
2. Open the map. Toggle the modern comparison, set a pin, travel, then follow the circuit in both directions. In the guide, open a reference and return to the same entry. Switch to Spanish and inspect long captions and control hints.
3. Change season and weather. Check dawn, deep shade and a rainy slope. Take a photo, open the gallery and return to play. Check that the puma still stands where you left it.
4. In a separate test profile, save part-way through a route, quit and relaunch. Verify progress, language and position. Check input with the actual controller model you plan to support.
5. After exporting, repeat the walk using the package. Check X11 and Wayland as appropriate, with and without an audio server. Headless tests cannot establish graphics performance or input support on another machine.

## Common failures

| Symptom | Investigate |
| --- | --- |
| Import runs but the title shows an error | Check `build/import.log` and the earliest Godot error. Verify `game/data/` and `game/sound/` exist. Reimport with the pinned editor. |
| `No module named ...` inside a stage | Activate the environment used for pip. Confirm `python3 -m pip check` and `python3 dev.py doctor`. The build intentionally isolates the tools import path. |
| Shared library cannot be mapped | Check available C++17, OpenMP and an execution-enabled `TMPDIR`. |
| A stage appears idle | Inspect `build/compile-*/project/logs/<stage>.log` during the run. Check CPU, RAM and space. Finished logs move to `build/compile-*-logs/`. |
| City archive integrity error | Check all three files for each archive, data hashes and any change to the zone ID order. Rebuild the complete set. |
| Trail absent, city otherwise usable | Check the exact `trail.json` digest against `walk.gd`, guide order and safe arrival points. |
| Restore or packaging says sources changed | Compare the input manifest or build receipt with your working tree. Compile edited sources before exporting. |
| Low frame rate or no window | Try `godot --path game -- --safe-mode`. Check the actual GPU driver, resolution scale, shadows and smoothing. |
| Save disabled | Look at the startup log. Guest mode, an active writer, a changed record, an unfamiliar save version and storage problems have different remedies. Preserve all copies before repair. |
