"""Fast source and maintenance checks. No Godot, network or compiled world needed."""
import ast
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, mock
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from maintenance import project, release
from tools import daystrip


class SourceTests(TestCase):
    def test_readme(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertEqual(text, text.lower())
        self.assertRegex(text, r"\[project website\]\(https://[^)]+\)")
        for token in ("dev.py build", "dev.py test", "dev.py flatpak", "docs/handoff.md"):
            self.assertIn(token, text)

    def test_local_markdown_links(self):
        candidates = [*ROOT.glob("*.md"), *(ROOT / "docs").glob("*.md"),
                      *(ROOT / ".github").rglob("*.md")]
        for doc in candidates:
            text = doc.read_text(encoding="utf-8")
            pattern = r"\]\((?:<([^>]+)>|([^()\s]+))\)"
            for label, simple in re.findall(pattern, text):
                link = urlsplit(label or simple)
                if link.scheme:
                    self.assertEqual(link.scheme, "https", doc)
                    continue
                dest = (doc.parent / unquote(link.path)).resolve() if link.path else doc
                self.assertTrue(dest.is_relative_to(ROOT) and dest.exists(), f"{doc} → {dest}")
                if link.fragment:
                    titles = re.findall(r"^#+ (.+)$", dest.read_text(encoding="utf-8"), re.M)
                    anchors = [re.sub(r"[^\w -]", "", t.lower()).replace(" ", "-") for t in titles]
                    self.assertIn(link.fragment, anchors, f"{doc} → {dest}#{link.fragment}")

    def test_python_sources_parse(self):
        for folder in ("maintenance", "tools", "studio", "checks"):
            for path in (ROOT / folder).glob("*.py"):
                ast.parse(path.read_bytes(), filename=str(path))
        ast.parse((ROOT / "dev.py").read_bytes())

    def test_engine_and_packaging(self):
        game = ROOT / "game"
        config = (game / "project.godot").read_text()
        version = re.search(r'^config/version="(.+)"$', config, re.M).group(1)
        scene = re.search(r'^run/main_scene="res://(.+)"$', config, re.M).group(1)
        self.assertTrue((game / scene).is_file())
        self.assertIn('3d/physics_engine="Jolt Physics"', config)
        self.assertIn('renderer/rendering_method="gl_compatibility"', config)
        app = "org.qosqo.Puma"
        metadata = ElementTree.parse(ROOT / f"packaging/{app}.metainfo.xml")
        self.assertEqual(metadata.findtext("id"), app)
        self.assertEqual(metadata.find("releases/release").get("version"), version)
        self.assertIn("Exec=qosqo", (ROOT / f"packaging/{app}.desktop").read_text())
        script = (ROOT / "packaging/build.sh").read_text()
        self.assertIn("id=" + app, script)
        self.assertNotIn("--share=network", script)
        self.assertNotIn("--filesystem=home", script)
        extensions = {Path(p).suffix for p in release.manifest("data")} | {".snd"}
        preset = (game / "export_presets.cfg").read_text()
        for suffix in extensions:
            self.assertIn("*" + suffix, preset)

    def test_calendar_schedule(self):
        folder = ROOT / "assets/calendar"
        planned = {folder / f"{state:02}/{slot:03}.webp" for state, slot in daystrip.slots()}
        self.assertEqual(len(planned), 1320)
        self.assertEqual(planned, set(folder.glob("*/*.webp")))
        for path in planned:
            with path.open("rb") as handle:
                header = handle.read(12)
            self.assertEqual(header[:4] + header[8:], b"RIFFWEBP", path)
            self.assertEqual(int.from_bytes(header[4:8], "little") + 8, path.stat().st_size, path)

    def test_media(self):
        plates = {p.stem for p in (ROOT / "assets/plates").glob("*.webp")}
        recorded = {Path(p).stem for p in release.manifest("data") if p.startswith("plates/")}
        self.assertEqual(plates, recorded)
        self.assertEqual(len(plates), 104)
        bank = {p.name for p in release.SOUND.glob("*.snd")}
        self.assertEqual(bank, set(release.manifest("sound")))
        self.assertEqual(len(bank), 174)
        labels = release.REF / "osm-labels-2026.json"
        self.assertEqual(release.digest(labels), release.manifest("data")["today.json"])

    def test_circuit(self):
        path = ROOT / "assets/trail.json"
        reader = (ROOT / "game/scripts/walk.gd").read_text()
        self.assertIn(f'const CHECK="{release.digest(path)}"', reader)
        a, b = json.loads(path.read_text())
        self.assertEqual(a["order"], list(reversed(b["order"])))
        for route in (a, b):
            self.assertFalse(route["test"])
            self.assertEqual(sorted(route["order"][:-1]), list(range(104)))
            self.assertEqual((route["order"][0], route["order"][-1]), (0, 0))
            gates = route["stage"]
            self.assertEqual(len(gates), 105)
            self.assertEqual(gates[0], 0)
            self.assertTrue(all(t > s for s, t in zip(gates, gates[1:])))
            self.assertEqual(len(route["path"]), 4 * (gates[-1] + 1))
            self.assertEqual(len(route["jumps"]), 1)
            dist = route["path"][3::4]
            self.assertEqual(dist, sorted(dist))
            self.assertTrue(2_000_000 < dist[-1] < 2_500_000)

    def test_traversal_routes(self):
        walks = json.loads((ROOT / "checks/routes.json").read_text(encoding="utf-8"))
        self.assertEqual(len(walks), 340)
        self.assertEqual(sum(len(w) - 1 for w in walks.values()), 1666)
        for name, walk in walks.items():
            self.assertGreaterEqual(len(walk), 2, name)
            self.assertTrue(all(len(point) in (2, 3) for point in walk), name)


class MaintenanceTests(TestCase):
    def test_reject_incorrect_archive_before_unpacking(self):
        with TemporaryDirectory() as d:
            archive = Path(d) / "bad.tar.xz"
            archive.write_bytes(b"invalid")
            target = Path(d) / "output"
            with self.assertRaisesRegex(ValueError, "original"):
                release.restore(archive, target)
            self.assertFalse(target.exists())

    def test_reject_unsafe_manifest(self):
        with TemporaryDirectory() as d, mock.patch.object(release, "REF", Path(d)):
            file = Path(d) / "tests.sha256"
            for entry in ("../file", "data/../file", "/file", "data//file", "a\\\\b"):
                file.write_text("a" * 64 + "  " + entry + "\n")
                with self.assertRaises(ValueError):
                    release.manifest("tests")

    def test_install_rolls_back_when_receipt_cannot_land(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            data, stage = root / "data", root / "incoming"
            data.mkdir()
            stage.mkdir()
            (data / "original").touch()
            (stage / "new").touch()
            with (mock.patch.object(project, "DATA", data),
                  mock.patch.object(project, "BUILD", root),
                  mock.patch.object(project, "STAMP", root / "missing" / "receipt.json")):
                with self.assertRaises(OSError):
                    project.install(stage, {})
                self.assertTrue((data / "original").exists())
                self.assertTrue((stage / "new").exists())

    def test_lock_rejects_parallel_writers(self):
        with TemporaryDirectory() as d, mock.patch.object(project, "BUILD", Path(d)):
            with project.exclusive():
                with self.assertRaisesRegex(ValueError, "Another development command"):
                    with project.exclusive():
                        self.fail("lock was not held")
