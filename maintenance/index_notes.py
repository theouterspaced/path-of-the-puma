"""Refresh the GitHub-readable guide index and bibliography from a built world."""
import argparse
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "game/data"
BASIS = ("remains", "accounts", "interpretation", "landscape")


def literal(s):
    return re.sub(r"([\[\]<>|])", r"\\\1", s)


def pages():
    guide = json.loads((DATA / "guide.json").read_text(encoding="utf-8"))
    books = json.loads((DATA / "readings.json").read_text(encoding="utf-8"))
    table = ["# Places in the field guide", "",
             "Each link in the first column opens the in-game photograph. Search for the short ID in "
             "[locations.py](../tools/locations.py) or [plateplan.py](../studio/plateplan.py). "
             "The index is zero-based and follows the in-game guide. Coordinates give a safe camera and "
             "arrival point in metres east and south of the origin. They have no survey precision.", "",
             "The last column links to the [bibliography](references.md). Numbers following N2 refer "
             "to entries in that survey. The evidence label describes the subject of each note. "
             "It does not date a building to 1450.", "",
             "Generated from the prepared game by `python3 maintenance/index_notes.py`.", ""]
    refs = ["# Historical references", "",
            "These entries reproduce the bibliography authored for the in-game field guide. "
            "Follow a source link to consult the work. Links may move. The short IDs after each "
            "entry refer to the [place index](places.md). The game and the compiler do not fetch "
            "these references.", "",
            "Edit [readings.py](../tools/readings.py), then rebuild and run "
            "`python3 maintenance/index_notes.py` to refresh both indexes.", ""]
    for i, row in enumerate(guide):
        if i % 8 == 0:
            table.extend([f"## Chapter {1 + row['group']}", "",
                          "| Plate | Index | Place | East | South | Evidence | References |",
                          "| --- | ---: | --- | ---: | ---: | --- | --- |"])
        names = " / ".join(dict.fromkeys(row["names"]))
        codes = []
        for code in row["refs"].split(" · "):
            if code in books:
                codes.append(f"[{code}](references.md#{code.lower()})")
            elif re.fullmatch("[0-9]+-[0-9]+", code):
                codes.append(code)
            else:
                raise ValueError(f"Unknown reference {code}")
        x, z = row["pos"]
        key = row["id"]
        if not (ROOT / "assets/plates" / (key + ".webp")).is_file():
            raise ValueError("Missing tracked plate " + key)
        table.append(f"| [{key}](../assets/plates/{key}.webp) | {i} | {literal(names)} | "
                     f"{x:.1f} | {z:.1f} | {BASIS[row['evidence']]} | {' · '.join(codes)} |")
        if i % 8 == 7:
            table.append("")
    for key, book in books.items():
        sites = ", ".join("`" + guide[idx]["id"] + "`" for idx in book["examples"])
        links = " · ".join(f"[source {i}](<{url}>)" for i, url in enumerate(book["links"], 1))
        refs.extend([f"### {key}", "", literal(book["entry"]), "", links, "",
                     f"Guide entries include {sites}." if sites else "General reference.", ""])
    return {"places.md": "\n".join(table), "references.md": "\n".join(refs)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail on drift without modifying the docs")
    options = parser.parse_args()
    if not (DATA / "guide.json").is_file():
        parser.error("First run python3 dev.py build.")
    for name, content in pages().items():
        path = ROOT / "docs" / name
        if options.check:
            if not path.is_file() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Out of date: {path}")
        else:
            path.write_text(content, encoding="utf-8")
        print("Checked" if options.check else "Wrote", name)


if __name__ == "__main__":
    main()
