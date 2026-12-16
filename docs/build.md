# Build the game

[Project overview](../README.md) · [Development handoff](handoff.md) · [Linux packaging](release.md)

Use the top-level folder that contains `dev.py`, `game/` and `tools/`. A checkout includes the editable terrain and character sources, the recorded trail, all sounds, photographs and the three prepared sky inputs. You can fully compile it without a previous release, a GitHub token, a hosted game, or a connection to its original development machine.

## Choose a starting point

| Goal | Tools | First command after installing the tools |
| --- | --- | --- |
| Verify an untouched checkout | Python 3.12 standard library | `python3 dev.py verify` |
| Generate the world from this repository | Godot, Python environment, C++17 and OpenMP | `python3 dev.py build` |
| Work on runtime code with a local copy of the earlier source release | Godot, Python 3.12, original source archive | [Restore the release world](#restore-the-release-world) |
| Run the prepared game or open the editor | Godot | `godot --path game` |
| Create the Linux installer | Godot with release template, Bash, Python, Flatpak, desktop-file-utils | [Release procedure](release.md) |

## Host

The reference platform is x86-64 Linux with glibc 2.28 or newer, CPython 3.12, Godot **4.7.2 stable, standard edition**, GCC 14.2 and an OpenMP runtime. The Python wheel set in `requirements.lock` targets that platform. An accelerated OpenGL 3.3 or newer driver is recommended to play. A display is unnecessary for the build and normal tests.

Allow about 4 GiB of free space for one build and its Python environment. Allow 8 GiB or more for an editor install, templates, export, local Flatpak repository and an installer. Repeated packaging and forced builds retain earlier outputs. A 16 GiB RAM machine is a comfortable starting point. The heaviest stage is `bake`. It can remain on this step for several minutes.

For example, on Ubuntu with Python 3.12 available from the distribution, install the compilation prerequisites with

```sh
sudo apt update
sudo apt install python3.12 python3.12-venv g++ libgomp1 libsndfile1 libgl1 libx11-6 libxcursor1 libxi6 libxrandr2 libxinerama1 libxrender1 libxkbcommon0 curl ca-certificates
```

Package names vary by distribution. If the system Python differs, install 3.12 alongside it. Keep system Python intact. FFmpeg with `libvorbis` is needed only for resynthesizing sounds. For Flatpak, see the [additional prerequisites](release.md#prerequisites).

## Godot

If `godot --version` starts with `4.7.2.stable`, use that editor. Otherwise install the [official release](https://github.com/godotengine/godot-builds/releases/tag/4.7.2-stable) or run the following helper. It downloads the Linux x86-64 editor into `build/engine/`, checks the official SHA-512 digest and uses Godot's portable editor mode. It makes no system-wide changes.

```sh
python3.12 maintenance/godot.py
export PATH="$PWD/build/engine:$PATH"
godot --version
```

To export a game, run `python3.12 maintenance/godot.py --templates` as well. This downloads a 1.28 GB archive and installs only the Linux x86-64 template pair. In each new shell, repeat the `export PATH` line. For an offline install pass `--offline /directory/with/archives`. Keep the official filenames from [godot.sha512](../releases/1.1.0/godot.sha512). The helper reuses an existing install. A regular editor installation can use **Editor → Manage Export Templates** instead.

Set `GODOT` to an absolute executable path to override the binary in the development commands. Set `CXX` to a C++ compiler executable if necessary. Use a single executable path for each. The compiler builds two local shared libraries for light and shadow work. On a host with a `noexec` temporary directory, select a private writable execution-enabled location for the compiler.

```sh
mkdir -p build/tmp
export TMPDIR="$PWD/build/tmp"
```

## Install the Python tools

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.lock
python3 -m pip check
python3 dev.py doctor
python3 dev.py verify
```

The lock includes transitive dependencies, permits only wheels and requires a hash for every package. The shorter `requirements.txt` records direct requirements for porting or regenerating the lock. A different Python, architecture or wheel build may require a new lock and a new comparison against the release baseline. Keep the original environment for diagnosis.

For a disconnected workstation, use a machine with the same platform and interpreter to prepare the wheel directory, then copy it across. Use the second command in the target virtual environment.

```sh
python3 -m pip download -r requirements.lock -d build/wheels
python3 -m pip install --no-index --find-links build/wheels -r requirements.lock
```

## Compile and launch

```sh
python3 dev.py build
python3 dev.py test
godot --path game -- --guest --plaza
```

The build prints a row per stage. `build/compile-*-logs/` preserves the stage logs, even after most failures. While a stage runs, its log is in `build/compile-*/project/logs/`. The builder uses a private copy of the project to avoid mixing intermediate and live data. It verifies the cast, imports the project and runs the world, takeoff and trail checks before switching the generated directory into `game/data/`. The root project gets its own Godot import. An interrupted or failed run before installation leaves the previous world in place.

The first build on the reference machine took around 13 minutes including optional audio generation. Allow extra time on slower CPUs. The engine's import cache and the output are local. Git does not track them.

Use `godot --editor --path game` to edit. The root scene holds a script-driven scene tree. Run with F5 to see the world. Use `godot --path game` to play with a regular save. Only options after the second `--` are game flags.

## Restore the release world

If you have the original **Qosqo-1.1.0-source.tar.xz**, an unmodified checkout can reuse the matching data. This is optional. The GitHub ZIP and the website ZIP have different structures and cannot be used as the archive argument. Use a Python 3.12 interpreter with Godot on the path. This route does not require the compiler packages.

```sh
python3.12 dev.py restore /path/to/Qosqo-1.1.0-source.tar.xz
python3.12 dev.py verify --world
python3.12 dev.py test
godot --path game -- --guest --plaza
```

The importer checks the original archive SHA-256, reads only expected regular files under the release's `game/data/`, and checks each file before installation. It refuses mismatched compiler inputs. For a clean compilation after restoring, use `python3 dev.py build --force`.

## Iteration and recovery

* For most runtime or UI edits, run the tests and relaunch. A world rebuild is unnecessary. The puma pose, stride and object catalogue scripts also participate in world compilation.
* `dev.py build` hashes inputs and generated files before reusing a world. `build/world-state.json` identifies the prepared data. The receipt covers project inputs, not host library versions. Force a build after a toolchain change.
* With changed world sources, close the editor and run `python3 dev.py build`. The previous set is kept in `build/previous-*/data/`. A locally edited or unrecognized data folder requires `--force`, which also keeps a backup. Keep `build/` and `game/` on the same filesystem.
* If storage is tight, inspect backups, staging folders and generated exports before removing disposable outputs. `build/` may also hold the editor, templates, captures and backups. Save intentional changes to tracked inputs first.
* If Godot reports missing fonts or textures, run `godot --headless --path game --import`. If the city or animations fail integrity checks, review the stage logs, then build in a fresh directory. The [testing guide](testing.md) lists more diagnostic paths.
