"""Staged world builds, visible integrity checks and headless integration tests."""
import contextlib
import fcntl
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

from . import preflight as tools
from . import release as ref
from .release import ROOT, BUILD, DATA

STAMP = BUILD / "world-state.json"


@contextlib.contextmanager
def exclusive():
    """Avoid concurrent writers using the same checkout."""
    BUILD.mkdir(exist_ok=True)
    with (BUILD / ".dev.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Another development command is using this checkout.") from None
        yield


def state():
    if STAMP.is_file():
        value = json.loads(STAMP.read_text(encoding="utf-8"))
        if isinstance(value, dict) and all(isinstance(value.get(k), dict) for k in ("sources", "data")):
            return value
        raise ValueError(f"Invalid build receipt at {STAMP}")
    return None


def need_world(*, strict=False):
    if not (DATA / "city.zone").is_file() or DATA.is_symlink():
        raise ValueError("Prepare game/data first with python3 dev.py build.")
    receipt = state()
    warnings = []
    if receipt is None:
        warnings.append("Missing build receipt.")
    else:
        for name, actual in (("sources", ref.sources()), ("data", ref.checksums(DATA))):
            changed = ref.differences(actual, receipt[name])
            if changed:
                warnings.append(f"Changed {name}: " + ", ".join(changed[:5]))
    if warnings and strict:
        raise ValueError(" ".join(warnings) + " Run python3 dev.py build before packaging.")
    for item in warnings:
        print("Warning:", item)


def install(staged, receipt):
    """Switch on the same filesystem. Keep the last full copy on replacement."""
    if DATA.is_symlink() or DATA.exists() and not DATA.is_dir():
        raise ValueError(f"Refusing to replace a link or non-directory at {DATA}")
    if staged.stat().st_dev != DATA.parent.stat().st_dev:
        raise ValueError("Use a build directory on the same filesystem as game/.")
    backup = None
    pending = staged.parent / "pending-state.json"
    pending.write_text(json.dumps(receipt, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    if DATA.exists():
        backup = Path(tempfile.mkdtemp(dir=BUILD, prefix="previous-"))
        if STAMP.is_file():
            shutil.copy2(STAMP, backup / STAMP.name)
        DATA.rename(backup / "data")
    try:
        staged.rename(DATA)
        pending.replace(STAMP)
    except BaseException:
        if DATA.exists() and not staged.exists():
            DATA.rename(staged)
        if backup:
            (backup / "data").rename(DATA)
        raise
    if backup:
        print("Previous world kept in", backup)


def prepare(archive=None, force=False):
    # The staging project has a separate .godot cache. Import the working one too.
    if archive is not None:
        tools.engine()
    prepare_data(archive, force)
    invoke("import", [tools.GODOT, "--headless", "--path", "game", "--import"],
           os.environ.copy(), 300)


def prepare_data(archive, force):
    if DATA.is_symlink() or DATA.exists() and not DATA.is_dir():
        raise ValueError("game/data must be a local directory.")
    before = ref.sources()
    if archive:
        ref.require_match("Compiler inputs", before, ref.manifest("inputs"))
    if DATA.is_dir() and any(DATA.iterdir()) and not force:
        previous = state()
        if not previous or previous["data"] != ref.checksums(DATA):
            raise ValueError("game/data has local changes or no receipt. Inspect it first. "
                             "Use --force to keep a backup and replace it.")
        if previous["sources"] == before and (not archive or previous["data"] == ref.manifest("data")):
            print("World is current. Use --force for a clean rebuild.")
            return
    if not archive:
        tools.doctor()
    with tempfile.TemporaryDirectory(prefix="compile-", dir=BUILD) as scratch:
        work = Path(scratch)
        if archive:
            staged = work / "data"
            ref.restore(archive, staged)
        else:
            copy = work / "project"
            try:
                subprocess.run([sys.executable, "-u", "tools/worldbuild.py", copy], cwd=ROOT, check=True)
            finally:
                if (copy / "logs").exists():
                    logs = BUILD / (work.name + "-logs")
                    (copy / "logs").rename(logs)
                    print("World logs:", logs)
            staged = copy / "game/data"
            if (copy / "game/legal/Surfaces.txt").read_bytes() != (ROOT / "game/legal/Surfaces.txt").read_bytes():
                raise ValueError("Surface credits changed. Review the material set and update game/legal/Surfaces.txt.")
        if before != ref.sources():
            raise ValueError("Compiler inputs changed during the build. Run again from a stable checkout.")
        install(staged, {"method": "restore" if archive else "build", "sources": before,
                         "data": ref.checksums(staged)})
    print("World ready at", DATA)


def invoke(name, cmd, env, timeout, success=None):
    log = BUILD / (name + ".log")
    print(f"Running {name} ...", flush=True)
    with log.open("w", encoding="utf-8") as handle:
        try:
            process = subprocess.run(cmd, env=env, cwd=ROOT, stdout=handle,
                                     stderr=subprocess.STDOUT, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise ValueError(f"Timed out in {name}. See {log}.") from None
    output = log.read_text(encoding="utf-8", errors="replace")
    result = re.search(success, output, re.MULTILINE) if success else None
    if process.returncode or "ERROR:" in output or (success and not result):
        print(output[-1800:], file=sys.stderr)
        raise ValueError(f"{name} failed. See {log}.")
    if result:
        print(result.group(0))


def tests(tour=None, paths=False):
    need_world()
    tools.engine()
    subprocess.run([sys.executable, "tools/actor_index.py", "--check"], cwd=ROOT, check=True)
    commands = {
        "world": r"^\d+ checks with 0 failures$",
        "journey": r"^Progress test \d+ checks with 0 failures$",
        "doorways": r"^ROOMS \d+ checks 0 failures$",
        "takeoff": r"^Takeoff \| \d+ checks \| 0 failures$",
        "trail": r"^\d+ checks with 0 failures$",
    }
    with tempfile.TemporaryDirectory(dir=BUILD, prefix="profile-") as prof:
        env = os.environ.copy()
        for name in ("DATA", "CONFIG", "CACHE"):
            directory = Path(prof) / name.lower()
            directory.mkdir()
            env["XDG_" + name + "_HOME"] = str(directory)
        for key in ("QOSQO_READ_ONLY", "PLATES"):
            env.pop(key, None)
        cmd = [tools.GODOT, "--headless", "--path", "game"]
        invoke("import", cmd + ["--import"], env, 300)
        for name, success in commands.items():
            invoke(name, cmd + ["--script", "../checks/" + name + ".gd"], env, 240, success)
        if paths:
            env["QOSQO_CHECK_OUTPUT"] = str(BUILD)
            for name, success in (
                ("entrances", r"^Complete 3724 approaches\. Blocked 0\. Rooms 3052 entered 3052 closed 0\. Recoveries 0 .*"),
                ("traversal", r"^FINISHED 340 paths, .* 0 snags, 0 blocked, 0 recoveries, .*"),
            ):
                invoke(name, cmd + ["--fixed-fps", "60", "--script", "../checks/" + name + ".gd"],
                       env, 5400, success)
        if tour:
            env.update(SITES=str(tour), LENGTH="360", FIRST="0")
            invoke("expedition", cmd + ["--fixed-fps", "60", "--script", "../checks/expedition.gd",
                                       "--", "--guest", "--free-mouse"], env, 3600,
                   rf"^CIRCUIT \d+ checks 0 failures, .*?, {tour} visits, 0 shots, 0 recoveries, .*")
    print("Checks passed. Logs in", BUILD)


def package():
    need_world(strict=True)
    tools.engine()
    tools.packaging()
    subprocess.run(["bash", "packaging/build.sh"], cwd=ROOT, check=True)
