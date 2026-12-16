# Linux release procedure

[Build the game](build.md) · [Test plan](testing.md) · [Player instructions](player-guide.txt) · [First push](github.md)

## Prerequisites

Use x86-64 Linux, the standard Godot 4.7.2 editor and matching **Linux release** export template, Bash, Python 3.12, GNU coreutils, findutils, sed, grep, desktop-file-utils and a recent Flatpak. The reference build used Flatpak 1.16.6. If `flatpak build-finish` rejects `--device=input`, check the Flatpak version. The game uses controllers. A build machine does not have to install the Freedesktop runtime merely to create the local bundle.

On a Debian-family host with suitable repository versions, install the packaging commands with

```sh
sudo apt install flatpak desktop-file-utils
```

Use the [Godot installation instructions](build.md#godot). To add templates to the local portable editor, run

```sh
python3.12 maintenance/godot.py --templates
export PATH="$PWD/build/engine:$PATH"
```

## Build a candidate

Start with a fresh checkout and the Python environment described in [build.md](build.md). Keep the release directory on a filesystem with room for the unpacked application, export, local repository and compressed bundle.

```sh
python3 dev.py doctor --flatpak
python3 dev.py build
python3 dev.py test --paths --tour
python3 maintenance/index_notes.py --check
python3 dev.py flatpak
(cd build && sha256sum --check --strict Qosqo-1.1.0-x86_64.flatpak.sha256)
git status --short
```

For an unchanged 1.1.0 rebuild, also run `python3 dev.py verify --world`. After intentional edits, use the old hashes to explain differences. New Flatpak commits have their own timestamps and digests even when the game data match.

The wrapper checks for stale sources and a modified prepared world. [packaging/build.sh](../packaging/build.sh) checks the cast, imports the editor project, runs the world, takeoff and trail checks, exports the `Linux` preset into an empty directory, validates the desktop shortcut, installs the legal files and checks the file manifest. It finishes and exports the application before constructing the single-file bundle. The raw Bash script is also usable in an independent project produced by `tools/worldbuild.py`.

| Output | Purpose |
| --- | --- |
| `build/Qosqo-1.1.0-x86_64.flatpak` and `.flatpak.sha256` | Unsigned installer and checksum. |
| `build/latest-export` | File containing the path of the new native Linux executable and sibling `qosqo.pck` directory. Keep the pair together. |
| `build/latest-stage` | File containing the latest staging path. Inspect `metadata` and `files/share/doc/org.qosqo.Puma/` there. |
| `build/repo/` | Local OSTree repository. These instructions do not configure an update service. |
| `build/import.log`, `archive.log`, `takeoff.log`, `trail.log`, `export.log` | Godot logs for the most recent packaging run. |

To check the staging tree without installing, run

```sh
stage=$(cat build/latest-stage)
(cd "$stage/files" && sha256sum --check --strict --quiet share/doc/org.qosqo.Puma/SHA256SUMS)
exported=$(cat build/latest-export)
"$exported/qosqo" -- --guest --plaza
```

## Install for a test account

Use a disposable account or a test machine. The stable application ID is shared with earlier builds. Save the whole application data directory before replacing another build. If the runtime is missing and you choose to use Flathub, run

```sh
flatpak remote-add --user --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo
flatpak install --user flathub org.freedesktop.Platform//25.08
```

Then install and check the local candidate.

```sh
flatpak install --user ./build/Qosqo-1.1.0-x86_64.flatpak
flatpak info --user --show-permissions org.qosqo.Puma
flatpak run --user --command=qosqo-check org.qosqo.Puma
flatpak run --user org.qosqo.Puma -- --guest --plaza
```

The launcher is `/app/bin/qosqo`. It starts `/app/libexec/qosqo`, using a nonblocking lock for normal saves. `qosqo-check` uses the installed SHA-256 manifest. Review `ipc`, graphics and input devices, X11, Wayland and PulseAudio permissions. The stable build requests neither a general home-directory grant nor networking. Test concurrent windows and read-only progress behavior separately from guest mode.

The checked-in AppStream file describes the local bundle. A standalone AppStream validator can warn about the absent homepage tag. This source edition preserves the original application metadata. Before a store submission, review the catalogue's current metadata, licence, signing, runtime-support and update requirements separately.

## Versioning

1. Update `config/version` in [project.godot](../game/project.godot) and the release history in [AppStream](../packaging/org.qosqo.Puma.metainfo.xml). The packaging script derives the three-part numeric version from Godot. Review the project notice, player instructions and README. Save edition and application version are independent.
2. Keep legacy release manifests for comparison. For a new baseline, make a new release directory, update the reference selection deliberately and regenerate hashes only after a reviewed build and source comparison. Update archive import prefixes if supporting another original source archive.
3. Review [credits](credits.md) and both adapted map databases. If a new file format appears, add it to the include filter in [export_presets.cfg](../game/export_presets.cfg) and exercise the exported game.
4. Compare a clean clone with the working tree. Review the test evidence and the exact installer hash. Store distributable binaries as release assets. Keep signing keys, build caches and release media out of the repository.
