# Working on Qosqo

Read [the handoff](docs/handoff.md) for the tested baseline and [the build guide](docs/build.md) for prerequisites. All command examples start at the repository root. Check `git status --short` and preserve local work. There may already be a prepared `game/data/` in a working checkout.

* The engine is standard Godot 4.7.2, using GL Compatibility and Jolt. `game/scenes/Valley.tscn` holds one node. Read `game/scripts/valley.gd` for the scene lifecycle. See [architecture](docs/architecture.md) for subsystem ownership.
* Work in `tools/`, `research/` or `assets/` for changes to world data. Edit `game/scripts/`, `game/ui/` or `game/materials/` for runtime behavior. Keep the existing indentation of each file. Preserve `.uid` and `.import` sidecars.
* `python3 dev.py build` prepares the root project. `python3 dev.py test` runs five headless checks and the cast check. For physical navigation use `python3 dev.py test --paths`. For a loading, save or UI change also use `python3 dev.py test --tour 8` and a graphical guest walk. See [test guidance](docs/testing.md) for what these checks miss.
* Use `godot --path game -- --guest --plaza` during development. Photographs can still write to the user folder. Never use an existing player's save for destructive tests.
* Keep route and guide indices stable. Update both languages together. Map evidence labels and attributed sources belong with every new historical claim. See [the place index](docs/places.md) and [the reference index](docs/references.md).
* Keep README.md entirely lowercase, including its links and code blocks. Use the other documents for case-sensitive commands. Keep historical release manifests under `releases/1.1.0/` as a baseline. A deliberate source edit can make `dev.py verify` report a difference.
* Keep generated data, Python environments, exports and credentials out of Git. Use [the release procedure](docs/release.md) for a new version. Original rights and third-party notices are described in [credits](docs/credits.md).
