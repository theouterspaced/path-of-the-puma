#!/usr/bin/env python3
"""Install a verified local Godot editor, optionally with the Linux templates."""
import argparse
import hashlib
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "build/engine"
BASE = "https://github.com/godotengine/godot-builds/releases/download/4.7.2-stable/"
PREFIX = "Godot_v4.7.2-stable_"
VERSION = "4.7.2.stable"
MANIFEST = ROOT / "releases/1.1.0/godot.sha512"


def archive(name, cache, source):
    expected = {row.split()[1]: row.split()[0] for row in MANIFEST.read_text().splitlines()}[name]
    path = (source or cache) / name
    if not source:
        print("Downloading", name, flush=True)
        subprocess.run(["curl", "--proto", "=https", "--fail", "--location",
                        "--retry", "3", "--output", path, BASE + name], check=True)
    print("Checking", name, flush=True)
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha512").hexdigest() != expected:
            raise ValueError(f"Checksum mismatch for {name}")
    return zipfile.ZipFile(path)


def unpack(package, item, path):
    with package.open(item) as src, path.open("xb") as dst:
        shutil.copyfileobj(src, dst, 1024 * 1024)
    path.chmod(0o755)


def setup(args):
    if (platform.system(), platform.machine()) != ("Linux", "x86_64"):
        raise ValueError("These binaries target x86-64 Linux.")
    if not args.offline and not shutil.which("curl"):
        raise ValueError("Install curl or pass --offline DIRECTORY.")
    if DEST.is_symlink() or (DEST.exists() and not (DEST / "_sc_").is_file()):
        raise ValueError("Unexpected build/engine directory. Choose a fresh checkout.")
    DEST.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as tmp:
        staging = Path(tmp)
        if not DEST.exists():
            with archive(PREFIX + "linux.x86_64.zip", staging, args.offline) as package:
                binary = staging / "local" / "godot"
                binary.parent.mkdir()
                unpack(package, PREFIX + "linux.x86_64", binary)
                (binary.parent / "_sc_").touch()
            binary.parent.rename(DEST)
        target = DEST / "editor_data/export_templates" / VERSION
        if args.templates and not target.exists():
            with archive(PREFIX + "export_templates.tpz", staging, args.offline) as package:
                templates = staging / VERSION
                templates.mkdir()
                for file in ("linux_release.x86_64", "linux_debug.x86_64"):
                    unpack(package, "templates/" + file, templates / file)
                (templates / "version.txt").write_text(VERSION, encoding="ascii")
            target.parent.mkdir(parents=True, exist_ok=True)
            templates.rename(target)
    print("Run from the repository root in each new shell")
    print('export PATH="$PWD/build/engine:$PATH"')
    print("godot --version")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--templates", action="store_true",
                        help="also fetch the 1.28 GB template archive and keep the Linux x86-64 pair")
    parser.add_argument("--offline", type=Path, metavar="DIRECTORY",
                        help="read previously downloaded official archives from this directory")
    try:
        setup(parser.parse_args())
    except (OSError, subprocess.CalledProcessError, ValueError, zipfile.BadZipFile) as error:
        sys.exit(f"godot setup: {error}")
