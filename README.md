# qosqo · path of the puma

explore cusco around 1450 as a puma. follow the saphi to the great square, slip through a courtyard doorway, or climb to the stoneworks at saqsaywaman and watch the last sunlight leave the rooftops.

![a puma on a stone ledge overlooking the roofs of cusco](assets/cover.webp)

**third person · linux x86-64 · godot 4.7.2 · english and spanish · version 1.1.0**

wander freely or follow a circuit of 104 places in either direction. change the date and weather, take photographs, and compare the streets with a modern map. the field guide explains which parts of each scene come from surviving remains, written accounts, landscape or interpretation. the city uses metres, but no complete plan of cusco in 1450 survives.

[project website](https://kevinmarx.org/path-of-the-puma.html) · [places and photographs](docs/places.md) · [historical sources](docs/references.md) · [player guide](docs/player-guide.txt)

## build and play

this is the development checkout. it contains the game, the world compiler and its inputs. the first build generates the city locally. once the tools are installed, the standard build works offline.

start on x86-64 linux with python 3.12, a c++17 compiler with openmp, and the standard godot 4.7.2 editor on your path. the [build guide](docs/build.md) covers the system packages, a local editor install and the matching export templates.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.lock
python3 dev.py doctor
python3 dev.py build
python3 dev.py test
godot --path game -- --guest --plaza
```

the first build takes several minutes. later runs reuse the checked world. the guest command starts in the plaza and leaves your saved walk alone. use `godot --path game` for a normal session. if you already have the original 1.1.0 source archive, you can [restore the world](docs/build.md#restore-the-release-world) without recompiling it.

| action | keys |
| --- | --- |
| move and look | w a s d and mouse |
| sprint, prowl, jump | shift, ctrl, space |
| call, recenter | f, r |
| map, optional circuit | m, then l |
| field guide, controls | j, f1 |
| photo mode, take a photo | p, f12 |

## make a flatpak

install flatpak, desktop-file-utils and the matching linux export templates. after building the world, run

```sh
python3 dev.py doctor --flatpak
python3 dev.py flatpak
```

the bundle and its checksum appear under `build/`. see [packaging and verification](docs/release.md) before distributing a build.

## continue development

| i want to | start here |
| --- | --- |
| pick up the project | [developer handoff](docs/handoff.md) |
| find the player, camera, menus or save code | [runtime architecture](docs/architecture.md) |
| change a neighbourhood, animal, sound or photograph | [world production](docs/world.md) |
| change an archive, trail or save format | [data contracts](docs/formats.md) |
| check a change in motion | [tests and diagnostics](docs/testing.md) |
| put this folder on github | [first push](docs/github.md) |

git tracks the editable sources. compiled world files, editor caches, installers and videos stay out of the repository. no git lfs or submodules are required.

## credits and reuse

the original game material has no public reuse licence selected. the engine, fonts, meshes, textures, map data and astronomical sources carry their own notices. see [credits and terms](docs/credits.md) before sharing or reusing the work.
