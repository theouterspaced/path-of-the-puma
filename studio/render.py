#!/usr/bin/env python3
"""Photograph the game using the same Godot project as the release build."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image

STUDIO = Path(__file__).resolve().parent
ROOT = STUDIO.parent
DATA = ROOT / "game" / "data"


def render(args):
    output = args.output.resolve()
    if output == ROOT or output.is_relative_to(ROOT / "game"):
        raise SystemExit("Choose a separate output directory outside game/.")
    frames = output / "qa"
    target = output / "game" / "data"
    frames.mkdir(parents=True, exist_ok=True)
    target.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=str(ROOT / "tools") + os.pathsep + os.getenv("PYTHONPATH", ""),
               CROWD="125", FX="1", GRADE=str(args.detail), AA=str(args.aa))
    for key in ("STAGE", "VIEWS", "FINAL"):
        env.pop(key, None)
    host = env.get("GODOT", "godot")

    def plan(script, *keys):
        result = subprocess.check_output([sys.executable, STUDIO / script, *keys], env=env, cwd=ROOT)
        return json.loads(result)

    def shoot(name, shape, which, folder, final=False):
        folder.mkdir(parents=True, exist_ok=True)
        cmd = [host, "--path", ROOT / "game", "--audio-driver", "Dummy", "--fixed-fps", "60",
               "--rendering-method", "gl_compatibility", "--resolution", shape, "--disable-vsync",
               "--script", STUDIO / (name + ".gd"), "--", json.dumps(which, separators=(",", ":"))]
        settings = dict(env, PLATES=str(folder))
        if final:
            settings["FINAL"] = "1"
        log = output / (name + ".log")
        with log.open("w") as handle:
            result = subprocess.run(cmd, cwd=ROOT, env=settings, stdout=handle, stderr=subprocess.STDOUT)
        text = log.read_text(errors="replace")
        if result.returncode or "ERROR:" in text:
            print(text[-1800:], file=sys.stderr)
            raise SystemExit(f"Render failed. See {log}")
        print(f"Finished {name}. Log in {log}", flush=True)

    def install(name):
        if args.install:
            source = target / name
            dest = DATA / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            temp = dest.with_suffix(".pending")
            if temp.exists() or temp.is_symlink() or dest.is_symlink():
                raise SystemExit(f"Refusing to replace a link or uncommitted file at {dest}")
            shutil.copyfile(source, temp)
            os.replace(temp, dest)

    if args.cover:
        print("Rendering title portrait.", flush=True)
        shoot("portrait", "3072x1728", plan("portrait.py"), frames, True)
        with Image.open(frames / "bg.png") as full:
            assert full.size == (3072, 1728)
            full.convert("RGB").save(target / "cover.art", format="WEBP", quality=96, method=6)
        install("cover.art")

    if args.guide:
        entries = json.loads((DATA / "guide.json").read_text())
        ids = {t["id"] for t in entries}
        if args.only:
            unknown = set(args.only) - ids
            if unknown:
                raise SystemExit("Unknown place names " + ", ".join(sorted(unknown)))
            entries = [r for r in entries if r["id"] in args.only]
        plan0 = plan("plateplan.py", *(args.only or []))
        if [p[0] for p in plan0] != ["plates/" + s["id"] for s in entries]:
            raise SystemExit("Check that the illustration plan follows the field guide.")
        (frames / "plates").mkdir(exist_ok=True)
        print(f"Rendering {len(entries)} guide photographs.", flush=True)
        shoot("plates", "1664x936", plan0, frames)
        (target / "guide.json").write_text(json.dumps(entries, ensure_ascii=False), encoding="utf-8")
        subprocess.run([sys.executable, ROOT / "tools/plates.py"], cwd=output, env=env, check=True)
        for entry in entries:
            install("plates/" + entry["id"] + ".art")

    if args.calendar:
        print("Rendering the calendar. Existing WebP frames in the same directory will be reused.", flush=True)
        shoot("calendar", "948x232", 0, frames / "year")
        subprocess.run([sys.executable, ROOT / "tools/daystrip.py"], cwd=output, env=env, check=True)
        install("daystrip.dat")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "captures")
    parser.add_argument("--detail", type=int, choices=(0, 1, 2), default=2, help="Guide drawing quality")
    parser.add_argument("--aa", type=int, choices=(0, 1, 2), default=1, help="Guide antialiasing tier")
    parser.add_argument("--cover", action="store_true")
    parser.add_argument("--guide", action="store_true")
    parser.add_argument("--only", nargs="+", metavar="ID", help="Render a selection of guide entries")
    parser.add_argument("--calendar", action="store_true")
    parser.add_argument("--install", action="store_true", help="Replace the corresponding game artwork")
    options = parser.parse_args()
    if options.only and not options.guide:
        parser.error("--only requires --guide")
    if not (options.cover or options.guide or options.calendar):
        parser.error("choose --cover, --guide or --calendar")
    render(options)
