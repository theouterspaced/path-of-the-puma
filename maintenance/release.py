"""Read-only 1.1.0 references, compiler inputs and optional local data import."""
import hashlib
from pathlib import Path
import re
import tarfile

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "releases/1.1.0"
DATA = ROOT / "game/data"
SOUND = ROOT / "game/sound"
BUILD = ROOT / "build"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def manifest(name):
    result = {}
    for line in (REF / (name + ".sha256")).read_text(encoding="utf-8").splitlines():
        code, rel = line.split("  ", 1)
        if (not re.fullmatch("[a-f0-9]{64}", code) or rel in result or
                not re.fullmatch(r"[-A-Za-z0-9_./]+", rel) or
                any(s in ("", ".", "..") for s in rel.split("/"))):
            raise ValueError(f"Bad path or digest in {name} manifest: {rel!r}")
        result[rel] = code
    if not result:
        raise ValueError(f"Empty {name} manifest")
    return result


def files(base):
    if not base.is_dir() or base.is_symlink():
        raise ValueError(f"Expected a local directory at {base}")
    for path in sorted(base.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink at {path}")
        if path.is_file() and "__pycache__" not in path.relative_to(base).parts:
            yield path


def checksums(base, paths=None):
    return {p.relative_to(base).as_posix(): digest(p)
            for p in (files(base) if paths is None else paths)}


def inputs():
    """Only sources that may affect the packed world, plus the input toolchain."""
    for name in ("assets", "research", "tools"):
        yield from files(ROOT / name)
    # Godot motion sampling and object level generation call these directly.
    for name in ("puma", "stride", "lapping", "catalog", "ichu", "contours"):
        yield ROOT / f"game/scripts/{name}.gd"
    yield ROOT / "requirements.lock"
    yield ROOT / "requirements.txt"


def sources():
    return checksums(ROOT, inputs())


def differences(found, expected):
    return sorted(key for key in set(found) | set(expected) if found.get(key) != expected.get(key))


def require_match(label, found, expected):
    changed = differences(found, expected)
    if changed:
        raise ValueError(f"{label} differs from 1.1.0 in {len(changed)} file(s). "
                         f"First paths: {', '.join(changed[:8])}")
    print(f"{label}: {len(expected)} matching SHA-256 digests")


def verify(*, world=False):
    require_match("Compiler inputs", sources(), manifest("inputs"))
    require_match("Sound bank", checksums(SOUND), manifest("sound"))
    if world:
        require_match("World", checksums(DATA), manifest("data"))


def restore(archive, target):
    """Read only the 191 expected regular files into a new temporary directory."""
    expected_hash, = manifest("source").values()
    if not archive.is_file() or digest(archive) != expected_hash:
        raise ValueError("Expected the original 1.1.0 source.tar.xz. Check releases/1.1.0/source.sha256.")
    expected = manifest("data")
    prefix = "Qosqo-1.1.0/game/data/"
    targets = {prefix + name: name for name in expected}
    target.mkdir()
    with tarfile.open(archive, "r|xz") as tar:
        for entry in tar:
            if entry.name not in targets:
                continue
            name = targets.pop(entry.name)
            if not entry.isreg() or not 0 < entry.size <= 150 * 1024**2:
                raise ValueError(f"Unexpected file type or size: {name}")
            path = target / name
            path.parent.mkdir(exist_ok=True, parents=True)
            with tar.extractfile(entry) as stream, path.open("xb") as out:
                while block := stream.read(1024**2):
                    out.write(block)
            if digest(path) != expected[name]:
                raise ValueError(f"Restore failed integrity check for {name}")
    if targets:
        raise ValueError(f"Incomplete source archive. Missing {len(targets)} entries")
    print(f"Restored {len(expected)} checked files from the local release.")
