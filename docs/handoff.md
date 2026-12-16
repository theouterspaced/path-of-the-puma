# Developer handoff

[First build](build.md) · [Architecture](architecture.md) · [Compiler](world.md) · [Formats](formats.md) · [Tests](testing.md) · [Release](release.md)

Qosqo 1.1.0 is a single-player, third-person exploration game for x86-64 Linux. You control a puma. The city models an interpretation of Cusco around 1450. The intentional starting experience is free exploration. The bilingual guide, comparison map, photographs and optional circuit support it.

## Pick up a checkout

1. Read [AGENTS.md](../AGENTS.md). Inspect `git status --short` and local changes. A prepared development machine may already have a working world and a populated editor cache. Neither belongs in Git.
2. On a fresh clone, follow [build.md](build.md). On a prepared clone, activate the local Python environment, put Godot 4.7.2 on the path, and run `python3 dev.py test`. The logs are in `build/`. `python3 dev.py verify --world` compares the pristine baseline. Deliberate edits can cause expected hash differences.
3. Run `godot --path game -- --guest --plaza`. The first stop is `hawkay`. Walk, sprint, jump, enter a room, try the camera, open the map with **M**, start the optional trail with **L** and open the guide with **J**. Read the console arrival line. An apparently empty editor scene is expected.
4. Locate the producer and the runtime consumer below. Make a small change and choose a regression check that could catch a mistake. Rerun the larger suite before releasing. Record versions, the exact reproduction steps, any expected differences and the remaining uncertainty.

## Ownership map

| Task | Edit first | Follow through |
| --- | --- | --- |
| Boot, travel, focus, pause, save timing | [valley.gd](../game/scripts/valley.gd) | [archive.gd](../game/scripts/archive.gd), [journey.gd](../game/scripts/journey.gd), `test --tour 8` |
| Motion on slopes, jumps or collision | [runner.gd](../game/scripts/runner.gd) | [orbit.gd](../game/scripts/orbit.gd), takeoff, physical entrances, traversal |
| Body shape or animation | [cougar.py](../tools/cougar.py), [puma.gd](../game/scripts/puma.gd) | [stride_fit.py](../tools/stride_fit.py), [skin.gd](../game/scripts/skin.gd), all detail levels |
| City plan, roofs, courts, stairs | [plan.py](../tools/plan.py), [bake.py](../tools/bake.py) | District builders, [city.py](../tools/city.py), [landscape.gd](../game/scripts/landscape.gd), `test --paths` |
| Stalls, holes or popping at cell edges | [landscape.gd](../game/scripts/landscape.gd) | [districts.gd](../game/scripts/districts.gd), [catalog.gd](../game/scripts/catalog.gd), [meshpack.py](../tools/meshpack.py) |
| People and animals | [population.py](../tools/population.py), [residents.gd](../game/scripts/residents.gd) | [actor_index.py](../tools/actor_index.py), [crowd.gd](../game/scripts/crowd.gd), arrival and contact tests |
| Sky, seasons, indoor light | [skies.gd](../game/scripts/skies.gd), [almanac.gd](../game/scripts/almanac.gd) | [calendar_sky.py](../tools/calendar_sky.py), [relight.py](../tools/relight.py), [room_light.gd](../game/scripts/room_light.gd) |
| Map, trail and field guide | [locations.py](../tools/locations.py), [readings.py](../tools/readings.py) | [wayfinding.gd](../game/scripts/wayfinding.gd), [walk.gd](../game/scripts/walk.gd), [itinerary.gd](../game/ui/itinerary.gd), guide indexes |
| Interface language or controls | [interface.gd](../game/ui/interface.gd), [controls.gd](../game/scripts/controls.gd) | [options.gd](../game/ui/options.gd), input defaults in journey, both languages and controller focus |
| Linux delivery | [build.sh](../packaging/build.sh), [export preset](../game/export_presets.cfg) | [launcher](../packaging/qosqo), [installed checker](../packaging/qosqo-check), test account |

## Current baseline

* The repository contains the game source, world producers, editable inputs and tests. It excludes release installers, films, the separate website package, the full PDF and the earlier precompiled source archive. No external website is needed to build or play.
* The compiled reference contains 191 world files and 174 Ogg sounds. The original developer archive is optional. The new layout unpacks calendar and guide imagery into individual editable WebPs. At build time the formats are reassembled without changing their contents.
* The model covers a 2,880 m square terrain atlas. The puma center has 2,731.8 m of range per axis before local obstacles. The generator reports 3,052 room volumes, 3,724 approaches and 312 stair records. These are model counts.
* There are 104 guide entries in 13 chapters and 85 bibliography records. The [place index](places.md) gives an image, guide ID and arrival position for each. The two recorded circuits are about 21.33 and 21.40 km long.
* The original save edition is 1. The 1.1.0 release reads 1.0 progress. It adds the two-way circuit and resume support, corrects uphill jump clearance and fixes the Spanish single-photo caption. See [save handling](formats.md#journey-and-photographs).
* The [1.1.0 reference folder](../releases/1.1.0/) holds historical checksums. `inputs.sha256` describes this Git layout. `data.sha256` and `sound.sha256` refer to the published game files. `source.sha256` identifies the earlier ready-made source tarball. `godot.sha512` contains the upstream editor and template download checksums.

## Practical boundaries

* A record can be true to the supplied model without establishing historical accuracy. Keep the guide's uncertainties visible, especially when moving a building or extending a conjectural street. See [credits](credits.md).
* A geometry edit can invalidate one recorded path, a photograph, a discovery radius, a camera position or a baked horizon. Visit each affected place and its neighbors. The trail test checks the recording and navigation logic. Walking the path checks the geometry.
* This game targets the Linux desktop. The installer is an unsigned local Flatpak. A public store, a signed remote, additional architectures and a browser port are separate engineering projects.
* The build has no online dependency after installing the tools. Optional raw sky regeneration uses externally credited catalogues and imagery. The original Peru PBF, research PDFs, unpublished experiments and generated QA caches are excluded.
* Exact numerical output can differ with CPU, compiler and library builds. Keep a clean reference checkout alongside a changed one to distinguish a deliberate art change from a toolchain change. Review failed runtime tests even if the checksum difference appears harmless.

## A useful first change

For a small editorial fix, locate `drum` in the place index, edit both language versions of the associated note, rebuild and regenerate the indexes. Run the world and trail checks, then inspect the guide, the arrival position and the photograph. Review `git diff`. A copy change should not accidentally include hundreds of megabytes of baked geometry.

For a future performance pass, measure a cold arrival and a warm return to the same place, with identical driver, quality, resolution, date and weather. Log the `Arrival` line and frame times separately. The headless expedition is useful for streaming correctness. Its timings do not estimate a player's rendered frame rate.
