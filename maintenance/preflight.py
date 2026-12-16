"""Local build checks. Nothing is downloaded or installed here."""
import ctypes
from importlib import metadata
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile

from .release import ROOT

GODOT = os.getenv("GODOT", "godot")
VERSION = "4.7.2.stable"


def find(tool):
    path = shutil.which(tool)
    if not path:
        raise ValueError(f"Cannot find {tool!r}. See docs/build.md.")
    return str(Path(path).resolve())


def version(tool):
    return subprocess.check_output([find(tool), "--version"], text=True, timeout=25).splitlines()[0]


def engine():
    value = version(GODOT)
    if not value.startswith(VERSION):
        raise ValueError(f"Found Godot {value}. Use the normal 4.7.2 stable editor or set GODOT.")
    print("Godot", value)


def compiler():
    tool = find(os.getenv("CXX", "c++"))
    print(version(tool))
    code = """#include <omp.h>
#include <optional>
extern "C" int probe(){return std::optional<int>(omp_get_max_threads()).value();}
"""
    with tempfile.TemporaryDirectory() as tmp:
        lib = Path(tmp) / "probe.so"
        subprocess.run([tool, "-std=c++17", "-fopenmp", "-fPIC", "-shared",
                        "-x", "c++", "-", "-o", lib], input=code, text=True,
                       timeout=45, check=True)
        try:
            if ctypes.CDLL(str(lib)).probe() <= 0:
                raise ValueError("No usable OpenMP threads")
        except OSError as exc:
            raise ValueError("Cannot load an OpenMP library. Check libgomp and TMPDIR (noexec).") from exc


def dependencies():
    problems = []
    for line in (ROOT / "requirements.lock").read_text(encoding="utf-8").splitlines():
        if line.startswith(("#", "-")) or not line.strip():
            continue
        name, pinned = line.split()[0].split("==")
        try:
            actual = metadata.version(name)
        except metadata.PackageNotFoundError:
            problems.append(name)
        else:
            if actual != pinned:
                print(f"Version difference: {name} {actual}, tested {pinned}")
    if problems:
        raise ValueError("Missing Python packages: " + ", ".join(problems) +
                         ". Activate .venv and run python3 -m pip install -r requirements.lock.")
    # Force native modules and image codecs to load before starting a long build.
    subprocess.run([sys.executable, "-c", """
from PIL import features
import ephem, fast_simplification, manifold3d, numpy, pyproj, shapely
import skimage.measure, scipy, soundfile, trimesh, vtkmodules.vtkImagingStencil
import zstandard, contourpy
if not features.check('webp') or not features.check('jpg'):
    raise RuntimeError('Pillow needs WebP and JPEG support.')
"""], check=True, timeout=90)


def packaging():
    print(version("flatpak"))
    find("desktop-file-validate")
    find("sha256sum")
    find("bash")
    data = Path(os.getenv("XDG_DATA_HOME") or Path.home() / ".local/share")
    editor = Path(find(GODOT)).parent
    portable = (editor / "_sc_").is_file() or (editor / "._sc_").is_file()
    root = editor / "editor_data" if portable else data / "godot"
    template = root / "export_templates" / VERSION / "linux_release.x86_64"
    if not template.is_file():
        print("No Linux template at the standard location", template)
        print("Use Godot's export template manager. A portable editor may use another path.")
    else:
        print("Linux export template", template)


def doctor(*, bundle=False):
    if sys.version_info < (3, 11):
        raise ValueError("Python 3.11 or newer required. Use Python 3.12 for requirements.lock.")
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise ValueError("Use an x86-64 Linux build host. See docs/build.md.")
    print("Python", platform.python_version(), sys.executable)
    engine()
    compiler()
    dependencies()
    if bundle:
        packaging()
    space = shutil.disk_usage(ROOT).free / 1024**3
    print(f"Available in project filesystem: {space:.1f} GiB")
    if space < (7 if bundle else 3):
        print("Check free space on the build volume before continuing.")
    print("Tool checks passed.")
