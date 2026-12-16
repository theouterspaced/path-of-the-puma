# Producing the world

[Build commands](build.md) · [Data contracts](formats.md) · [Runtime](architecture.md) · [Place index](places.md)

The editable plan is Python geometry and authored data. The city is assembled by reproducible procedures. A place may involve several builders that share the ground, close off a boundary, lay paving, set out roofs and then populate a court. Looking for a separate Godot scene for each building will miss these relationships.

## Two build modes

`python3 dev.py build` is the normal path. It installs validated data into `game/data/` in this checkout. For investigation, build a separate working model and retain all intermediates, logs, generated assets, compiler sources, packaging and checks.

```sh
python3 tools/worldbuild.py build/study
godot --path build/study/game -- --guest --plaza
```

The output directory must be new. The study is a snapshot. Edits made in `build/study/tools/` stay there. Move intentional edits back into the tracked source and repeat the standard build. Run raw compiler commands only inside an independent working model. Several write files relative to their working directory.

## Stage order and ownership

[worldbuild.py](../tools/worldbuild.py) defines `HEAD`, `WORLD` and `SOUND`. It sets one thread for common numerical backends, fixes `PYTHONHASHSEED`, prepares a private Python import path, and launches each stage with a log. Read these lists when changing the order. [bake.py](../tools/bake.py) is the authoritative assembly sequence inside the longest stage.

| Pass | Main files in `tools/` | Outputs and dependencies |
| --- | --- | --- |
| Plan and relief | `plan.py`, `dem.py`, `relief.py`, `highlands.py`, `outlying.py` | River stations, transforms, slopes, platforms, near and far terrain. Source tiles live in `research/`. The base arrays feed the city. |
| Puma | `cougar.py --sculpt`, `stride_fit.py`, `rig_samples.gd`, `fiber.py` | Sculpt, mesh resolutions, poses, fitted skin weights and coat. The pose capture calls Godot headlessly. |
| Surfaces and vegetation | `texturec.py`, `dressing.py`, `ceramic.py`, `plant_atlas.py`, `scree.py`, `strata.py` | Sampled CC0 surfaces combined with procedural masonry, thatch, textiles, plant art and ground detail. The material order is shared with `meshpack.py` and the shaders. |
| People and animals | `people.py`, `generations.py`, `gaits.py`, `wild.py`, `distant.py`, `allqu.py`, `cavy.py`, `dyes.py` | Body, clothing, motion, animal and distance assets. The MakeHuman base and 18 shape targets are included. |
| Guide and environment | `locations.py`, `readings.py`, `weather.py`, `cumulus.py`, `calendar_sky.py`, `today.py` | Guide entries, bibliography, sky tables and modern comparison. The modern map uses the adapted `today.json`. |
| City assembly | `bake.py --all`, `city.py`, `architecture.py`, `precincts.py`, `sanctuaries.py`, `neighbourhoods.py` | Courts, houses, civic and sacred spaces, walls, channels, terraces, paths, crops, stairs, rooms, residents and collision. Writes the archives and related tables. |
| Detail and contacts | `underfoot.py`, `earthen.py`, `occlusion.cpp`, `shallows.py`, `spills.py`, `longview.py`, `roofline.py`, `slant.py`, `contours.py` | Surface contact, indoor and outdoor shadow detail, runoff, distance representations and ground detail. These run during the city bake. |
| Dependent content | `housedogs.py`, `colibri.py`, `actor_index.py`, `cartography.py`, `levels.gd` | Complete the cast, seal its related files, draw the historical map and generate shared-model levels of detail. |
| Mountain views and lighting | `cordillera.py`, `skyline.py`, `relight.py`, `rayfield.cpp` | Far ridges and solar and lunar horizon visibility. The lighting pass reads the finished skyline. |

The preferred source for each change is the tracked producer. Keep generated outputs and caches out of the commit. Local `bake.py --stage` snapshots use Python pickle. Load only snapshots you made from trusted inputs on that development machine. They are sensitive to code, random state and stage order.

## Worked examples

### Revise a stop without changing its identity

1. Find the stop and its citation keys in [places.md](places.md). The photograph for `drum` is `assets/plates/drum.webp`. The stable guide index is 19. Its plan uses the current authored coordinate system.
2. Update the paired texts in [locations.py](../tools/locations.py). Check both languages and the evidence category. Add or revise the source in [readings.py](../tools/readings.py). Numeric survey references after N2 remain in the note.
3. Rebuild the world. Refresh the indexes with `python3 maintenance/index_notes.py` and review the diff. `python3 maintenance/index_notes.py --check` reports drift.
4. Check the stop on the map, field guide and circuit in both languages. For any changed position, verify arrival, ground clearance, return travel and the recorded paths. The citation and picture must still describe the visible subject.

### Change a doorway, court or street

Start with the relevant district. For example, `kusikancha.py` and `aqllawasi.py` each have finishing and grade adjustments called from `bake.py`. `canals.py` and `gutters.py` depend on the final ground, and `bedrock.py` trims contact points.

Inspect the main and distant mesh, collision, threshold height, roof light volume and crowd clearance. A passable door needs both the physical opening and an indoor transition at the right position. Rebuild, then run `python3 dev.py test --paths`. Walk through in both directions, jump under its lintel, turn against the wall and leave the cell far enough to unload it. Return from another direction.

### Change the puma or its animation

Read `tools/cougar.py` for proportions and mesh construction, `tools/stride_fit.py` for fitting and [puma.gd](../game/scripts/puma.gd) for the runtime solver. The fitter launches [rig_samples.gd](../tools/rig_samples.gd) to sample the game poses. Preserve shoulder, paw, tail and facial landmarks across all three mesh resolutions. Check walking, turning, sprinting, climbing a stair, resting, wading and landing at each rendering detail. Changing the appearance does not automatically resize the collision capsule.

### Change the recorded circuit

The recordings in `assets/trail.json` are original inputs from continuous game walks. One run used simulated stick input and the other keyboard and mouse. Their section lines differ. The discarded exploratory routing caches are unnecessary to build the game. There is no automatic re-routing command for a changed city.

When a building or crossing moves, walk the affected legs in both directions. Replace recorded points from measured player positions, recalculate cumulative planar distance and section offsets, and check the [trail contract](formats.md#recorded-trail). Review the route before updating `CHECK` in [walk.gd](../game/scripts/walk.gd) with the new exact `sha256sum assets/trail.json`. A checksum cannot establish walkability. Run the guide tests, play each changed leg and exercise saving halfway through it. If order or meaning changes, plan how an older save should resume.

## Audio

The normal build uses 174 checked-in Ogg recordings under `game/sound/`. Regenerate the bank from the synth and score with FFmpeg and a compiler environment.

```sh
ffmpeg -hide_banner -encoders | grep libvorbis
python3 tools/worldbuild.py build/listening --audio
python3 checks/compare_audio.py build/listening/game/sound
```

`acoustic.py` contains shared synthesis and encoding. `effects.py`, `wetvoice.py`, `plot_audio.py`, `yard_audio.py`, `footfalls.py`, `stone_audio.py`, `thatch.py` and `score.py` supply the recordings. An independent render may have different Ogg serial numbers. The comparison checks decoded float32 PCM, sample rate and shape. For an intentional audio change, audition the new mix in context and copy only approved recordings into the tracked bank.

## Sky and cartography

The normal build uses the prepared Moon and star maps and seasonal table under `assets/sky/`. It generates the yearly ephemeris locally. [night.py](../tools/night.py) contains the original URLs and SHA-256 values for the optional new render. It uses `heasarc_bsc5p.tdat.gz`, `gaia2020.exr` and `lunarmap`. The last one is a TIFF stored under that exact name. Use either command with a new output directory.

```sh
python3 tools/worldbuild.py build/new-sky --sky
python3 tools/worldbuild.py build/local-sky --sky-inputs /path/to/verified/sky-sources
```

Only the first option downloads data. For a changed upstream file, inspect its provenance and contents before updating the expected digest. Preserve attribution. Read [Sky.txt](../game/legal/Sky.txt) for Julian time, the local solar clock, eclipse timing and the distinction between geometric and visible horizons.

The optional modern comparison uses [tools/today.json](../tools/today.json). Rendering it needs no external map service. For a new extract, review [extract_today.py](../tools/extract_today.py), the snapshot timestamp and attribution. The optional extraction step uses pyosmium 4.4.0, distributed as `osmium`, and expects `research/osm.pbf`. A current Geofabrik download will not reproduce the original snapshot. Reissue both adapted databases, update their notices and check map alignment. Keep the historical plan independent of that overlay.

## Art and camera plans

A graphical display, working OpenGL driver, prepared game and Python environment are required. Use a new output directory when the scene changes because the calendar reuses existing frames.

```sh
python3 studio/render.py --output build/one-view --guide --only drum --aa 2
python3 studio/render.py --output build/session --cover --guide --calendar --aa 2
```

Inspect the raw images in `build/one-view/qa/` and the packed WebP in `build/one-view/game/data/plates/drum.art`. The camera locations are in [plateplan.py](../studio/plateplan.py), [portrait.py](../studio/portrait.py) and [calendar.gd](../studio/calendar.gd). The terrain sampler reads the finished relief data.

For a permanent replacement, copy the approved WebP bytes from `drum.art` to `assets/plates/drum.webp` or from `cover.art` to `assets/cover.webp`. Calendar captures named `SS-TTT.webp` in `qa/year/` correspond to `assets/calendar/SS/TTT.webp`. Rebuild and review the changes. The renderer's optional `--install` switch writes into the current generated `game/data/` for preview only. Capture intended edits in `assets/` first. A new build needs `--force` if it detects those local generated-file changes.
