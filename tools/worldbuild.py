#!/usr/bin/env python3
"""Build a complete, independent project in a new directory.

The normal build is offline. Only --sky requests external source files.
Use python3 dev.py build for the game/ directory in a working checkout.
"""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from daystrip import pack

ROOT = Path(__file__).resolve().parents[1]
HEAD = (
    "relief", "highlands", "outlying", "cougar --sculpt", "texturec",
    "locations", "readings", "plant_atlas", "people", "generations", "gaits",
    "wild", "distant", "allqu", "cavy", "dyes", "fiber", "scree", "strata",
    "weather", "cumulus", "calendar_sky", "today",
)
WORLD = (
    "bake --all", "housedogs", "colibri", "actor_index", "cartography",
    "levels.gd", "cordillera", "skyline", "relight",
)
SOUND = (
    "effects", "wetvoice", "plot_audio", "yard_audio", "footfalls",
    "stone_audio", "thatch", "score",
)
SKY = ("sunpath.json", "firmament.dat", "moon.dat")
REFERENCE = ROOT / "releases" / "1.1.0"
INPUTS = ("S14W072.hgt.gz", "S14W073.hgt.gz", "mhbase.obj", "poly.json")


def duplicate(path, new):
    if path.is_dir():
        shutil.copytree(path, new, ignore=shutil.ignore_patterns(".godot", "__pycache__", "*.pyc"))
    else:
        shutil.copy2(path, new)


def prepare(out, args):
    if args.sky_inputs:
        for name in ("heasarc_bsc5p.tdat.gz", "gaia2020.exr", "lunarmap"):
            if not (args.sky_inputs / name).is_file():
                raise SystemExit(f"Missing sky input {name}")
    for item in ("godot", "c++", "ffmpeg"):
        if item == "ffmpeg" and not args.audio:
            continue
        program = {"godot": os.getenv("GODOT", "godot"), "c++": os.getenv("CXX", "c++")}.get(item, item)
        if not shutil.which(program):
            raise SystemExit(f"Please install {program} before building the world.")
    if out.exists() or out.is_relative_to(ROOT / "game") or out == ROOT:
        raise SystemExit("Choose a new working directory outside game/.")
    for item in ("tools", "packaging", "studio", "research", "assets", "checks"):
        if out.is_relative_to(ROOT / item):
            raise SystemExit("Choose a working directory outside the source folders.")
    out.mkdir(parents=True)
    duplicate(ROOT / "releases/1.1.0", out / "releases/1.1.0")
    for folder in ("game/data", "cache", "qa", "research", "logs"):
        (out / folder).mkdir(parents=True)
    for item in ("tools", "packaging", "studio", "assets", "checks"):
        if (ROOT / item).is_dir():
            duplicate(ROOT / item, out / item)
    for item in (ROOT / "game").iterdir():
        if item.name in (".godot", "data", "sound"):
            continue
        duplicate(item, out / "game" / item.name)
    for name in INPUTS:
        duplicate(ROOT / "research" / name, out / "research" / name)
    for path in (ROOT / "research").glob("mh_*.target"):
        duplicate(path, out / "research" / path.name)
    data = out / "game/data"
    art = out / "assets"
    duplicate(art / "cover.webp", data / "cover.art")
    duplicate(art / "trail.json", data / "trail.json")
    (data / "plates").mkdir()
    for path in sorted((art / "plates").glob("*.webp")):
        duplicate(path, data / "plates" / (path.stem + ".art"))
    pack(art / "calendar", data / "daystrip.dat")
    if not args.sky:
        for item in SKY:
            duplicate(art / "sky" / item, data / item)
    if args.sky_inputs:
        for name in ("heasarc_bsc5p.tdat.gz", "gaia2020.exr", "lunarmap"):
            duplicate(args.sky_inputs / name, out / "research" / name)
    if args.audio:
        (out / "game/sound").mkdir()
    else:
        duplicate(ROOT / "game/sound", out / "game/sound")


def compile_world(out, args):
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", OMP_NUM_THREADS="1",
               PYTHONPATH=str(out / "tools"), PYTHONHASHSEED="0", PYTHONUTF8="1",
               PYTHONNOUSERSITE="1")
    env.pop("LABELS_ONLY", None)
    # Relative executable paths supplied by the caller must survive the cwd change.
    for key in ("CXX", "GODOT"):
        if key in env:
            env[key] = str(Path(shutil.which(env[key])).resolve())
    env.pop("PYTHONOPTIMIZE", None)
    godot = env.get("GODOT", "godot")
    def step(label, cmd):
        t0 = time.monotonic()
        dest = out / "logs" / (label + ".log")
        print(f"  {label:<22} ", end="", flush=True)
        with dest.open("w", encoding="utf-8") as f:
            process = subprocess.run(cmd, cwd=out, env=env, stdout=f, stderr=subprocess.STDOUT)
        text = dest.read_text(errors="replace")
        if process.returncode != 0 or "SCRIPT ERROR:" in text or "ERROR:" in text:
            print("failed")
            print(text[-1400:], file=sys.stderr)
            raise SystemExit(f"Full log at {dest}")
        print(f"{time.monotonic() - t0:8.1f} s")
    for entry in HEAD + (("night",) if args.sky else ()) + WORLD + (SOUND if args.audio else ()):
        label = entry.split()[0]
        if label.endswith(".gd"):
            step(label, [godot, "--headless", "--path", "game", "--script", "../tools/" + label])
        else:
            step(label, [sys.executable, "-u", "-m", *entry.split()])
    step("verify-cast", [sys.executable, "tools/actor_index.py", "--check"])
    step("import", [godot, "--headless", "--path", "game", "--import"])
    if (out / "checks/world.gd").exists():
        step("verify-world", [godot, "--headless", "--path", "game", "--script", "../checks/world.gd"])
        for check in ("takeoff", "trail"):
            step("verify-" + check, [godot, "--headless", "--path", "game", "--script", f"../checks/{check}.gd"])


def compare(out):
    """Report expected numeric drift separately from missing files."""
    expected = {}
    for row in (REFERENCE / "data.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = row.split("  ", 1)
        expected[name] = digest
    base = out / "game/data"
    current = {p.relative_to(base).as_posix() for p in base.rglob("*") if p.is_file()}
    missing = set(expected) - current
    if missing:
        raise SystemExit("Incomplete output, missing " + ", ".join(sorted(missing)))
    changes = []
    for name in sorted(current):
        with open(base / name, "rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != expected.get(name):
                changes.append(name)
                print("  Updated", name)
    print(f"{len(current) - len(changes)} of {len(current)} data files match 1.1.0 byte for byte.")
    print("Audio is compared separately because Ogg stream identifiers can vary.")
    return changes


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("output", type=Path, help="New directory for the rebuilt project")
    ap.add_argument("--audio", action="store_true", help="Synthesize all music and sounds with FFmpeg")
    ap.add_argument("--sky", action="store_true",
                    help="Download and verify NASA inputs to regenerate the stellar and lunar maps")
    ap.add_argument("--sky-inputs", type=Path, metavar="DIRECTORY",
                    help="Regenerate the sky with the three local source files instead of downloading")
    args = ap.parse_args()
    if args.sky_inputs:
        args.sky = True
    folder = args.output.resolve()
    prepare(folder, args)
    compile_world(folder, args)
    compare(folder)
    print("Built", folder / "game")
