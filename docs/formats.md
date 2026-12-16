# Data contracts

[Runtime](architecture.md) · [World production](world.md) · [Testing](testing.md)

This is the 1.1.0 contract. The writer and reader links identify the authoritative code for each layout. Regenerate all coupled files together. Binary numeric fields below are little endian. Counts describe elements unless a byte length is specified. Most binary files have their own framing. Opening a `.dat` or `.art` file by extension alone is unreliable.

## Coordinate frames

| Quantity | Convention |
| --- | --- |
| World | Right-handed metres. X east, Y up, Z south. North points along −Z. The horizontal map stores X then Z. Heights use a local datum. |
| Plan helpers | Python complex numbers with X in the real part and Z in the imaginary part. `meshpack.v(p, h)` writes `(p.real, h, p.imag)`. |
| Origin | Near the modern Plaza de Armas at latitude −13.51631°, longitude −71.97878°. The local approximation and the far panorama use different projections. |
| Local comparison | [extract_today.py](../tools/extract_today.py) approximates X as `(longitude + 71.97878) × 108251` and Z as `(−13.51631 − latitude) × 110637`. See [Geography.txt](../game/legal/Geography.txt) for distant ridges. |
| Terrain grid | 2,881 samples on each axis including both boundaries, at 1 m spacing. Index Z by row and X by column after adding 1,440 to each. Shared edges give 30 × 30 cells of 96 m. Use floor division for negative coordinates. |
| Extent | Terrain to ±1,440 m. The map ruler reaches ±1,368 m. `runner.gd` confines the puma center to ±1,365.9 m on each axis. Local obstacles reduce the reachable area. |
| Angles | Radians in the runtime and guide, except Godot properties explicitly in degrees, such as camera field of view. `locations.add` computes yaw from the viewing direction. |

## Zone archives

[meshpack.py](../tools/meshpack.py) writes four archives in the fixed order `city`, `gardens`, `nature` and `streets`. [districts.gd](../game/scripts/districts.gd) authenticates file contents against local integrity records. [landscape.gd](../game/scripts/landscape.gd) reads ranges on demand.

For a basename `city` there are three inseparable files.

| File | On-disk layout |
| --- | --- |
| `city.zone` | Consecutive independent Zstandard frames. No global container header. |
| `city.json` | A list of `[tile_x, tile_z, layer, byte_offset, compressed_bytes, decoded_bytes]`. Each key triple is unique within the archive. Offsets are contiguous from zero to the file length. |
| `city-index.dat` | 80 bytes. ASCII `QDZ1`, three unsigned 32-bit integers for archive ID, zone bytes and table bytes, then raw SHA-256 of the table and raw SHA-256 of the zone, in that order. Written last. |

The reader limits a table to 4,096 entries and 1 MiB. Tile indices may range from −16 to 15 to accommodate edge vegetation. Layer is 0–3. A single range is bounded to 32 MiB compressed and 64 MiB decoded. The zone limit is 512 MiB. `emit_cell` checks Zstandard magic and exact decoded length before passing bytes to [catalog.gd](../game/scripts/catalog.gd). Keep these bounds and the enum order synchronized with any new writer.

### Record layouts

`Mesh` converts mathematical counterclockwise winding to Godot's clockwise order. `encode_mesh` writes three unsigned 32-bit words, then contiguous attribute blocks. It does not interleave vertex attributes. Numeric vertex arrays use float32.

| Header or field | Size |
| --- | ---: |
| kind, vertex count `n`, index count `k` | 12 bytes |
| positions, then normals | 12n bytes each |
| texture UV, then material layer and auxiliary scalar | 8n bytes each |
| vertex color | 16n bytes |
| unsigned 32-bit triangle indices | 4k bytes |

The usual mesh record length is `12 + 56n + 4k`. Other kinds reuse the header differently. Kind 10 carries collision vertices as xyz triples. Kind 11 gives height rows and columns followed by samples. Kind 12 gives instance count and model ID, then 16 floats per instance for a row-major 3 × 4 transform, RGB and one custom scalar. Check `catalog.streams` before adding a variant. Related formats include `QRL1` relief, `QSL1` slope data and `QAN2` distant mountain fans.

## Cast and animals

* [actor_index.py](../tools/actor_index.py) seals the 12 files in `NAMES` order. `actors-index.dat` is ASCII `QAC1` plus twelve pairs of unsigned 32-bit byte count and 32 raw SHA-256 bytes. The result is 436 bytes. The runtime validates the group before constructing residents. `--check` is read-only. Only regenerate after reviewing every changed producer.
* [cougar.py](../tools/cougar.py) emits the three `light`, `swift` and `puma` pairs. Each JSON sidecar describes the rig and contains the SHA-256 of the complete `.puma` file. A 32-bit decoded size precedes a Zstandard frame. The decoded header gives vertex, index and bone counts. Mesh arrays and indices follow, then four signed 32-bit bone IDs and four float weights per vertex in separate blocks. Expected length is `12 + 88n + 4k`. [skin.gd](../game/scripts/skin.gd) requires 37 bones. All three JSON rigs must agree after the hash field is removed.
* `fibers.dat` supplies a 1,024 × 1,024 byte luminance image for the coat. The animated cast uses other `.art` files with structured motion and model data. Read [actor_library.gd](../game/scripts/actor_library.gd) before changing them.
* `daylight.dat` has 4,096 padded records of 16 floats. [room_light.gd](../game/scripts/room_light.gd) checks shape and values. Entries begin with X, Z, horizontal axis X/Z, width, depth and floor height. Door count and spacing are slots 9 and 10, and slot 14 distinguishes incomplete structures. Both entrance tests consume these same records.

## Field guide and imagery

[locations.py](../tools/locations.py) builds `guide.json`. The 104 entries live in 13 chapters of eight. `id` is the stable key for visits and illustrations. `group` is the zero-based index divided by eight and rounded down. `names`, `caption` and `body` hold English and Spanish pairs. `pos` is X/Z. `yaw` and `pitch` set arrival orientation. `radius` controls the discovery area. `evidence` indexes surviving traces, accounts, interpretation and landscape in that order. `refs` joins citation keys with ` · `. [readings.py](../tools/readings.py) records the reverse links in `examples`. The short numeric codes following N2 identify survey entries.

* Cover and guide images are WebP files. The builder copies them to `cover.art` and `plates/<id>.art` without recompression. The catalogue keeps a small cache of recent guide images.
* `daystrip.dat` begins with 20 × 144 pairs of unsigned 32-bit absolute offset and byte count, for a 23,040-byte header. State is `season × 5 + weather`. A slot is ten solar minutes. A zero pair means interpolation. The other 1,320 entries point to contiguous 948 × 232 WebP frames. [daystrip.py](../tools/daystrip.py) is the schedule and writer.
* `game/sound/*.snd` is Ogg Vorbis. Stream identifiers may differ after resynthesis. Compare decoded samples with [compare_audio.py](../checks/compare_audio.py).

## Recorded trail

[assets/trail.json](../assets/trail.json) contains two independently recorded circuits. Its exact byte digest is pinned as `CHECK` in [walk.gd](../game/scripts/walk.gd). Whitespace or a changed line ending can break that check. Git preserves its raw bytes.

| Field | Meaning |
| --- | --- |
| `path` | Flat groups of four integers giving X, Z, height and cumulative horizontal distance, all in centimetres. Multiply by 0.01. |
| `order` | 105 zero-based guide indices. Each stop occurs once, followed by the return to stop zero. The other direction reverses the stop order. |
| `stage` | Vertex indices for the 105 stops. The first is zero. The last points to the final vertex. These are vertex numbers, not offsets into the flat array. |
| `jumps` | One vertex marking the stream jump in each direction. |
| `test` | Must be false for shipped recordings. |

The two paths have 7,458 and 7,621 vertices, spanning 21,334.61 m and 21,402.98 m. The loader checks section order, lengths, closure, a 2.1 m horizontal tolerance at stops and the complete digest. Route completion compares actual horizontal and vertical position. The matching search uses the current leg so a nearby parallel lane does not complete a different section. An invalid file leaves free movement available.

## Journey and photographs

[journey.gd](../game/scripts/journey.gd) uses edition **1**. The usual Linux paths are `~/.local/share/qosqo/` for the editor or native game and `~/.var/app/org.qosqo.Puma/data/qosqo/` for Flatpak. An overridden `XDG_DATA_HOME` or portable editor can change the path. See the startup log for the actual directory.

`journey.json` starts with a line of 64 hexadecimal SHA-256 characters for the remaining UTF-8 JSON text. The limit is 65,536 bytes. The file includes settings, input bindings, visited IDs, played time and metres, solar and weather clocks, map target, guide position and optional tour. Important arrays are

* `at = [x, y, z, player_yaw, camera_yaw, camera_pitch]` for the last usable position.
* `target = [x, z]` for a free pin. A tracked site uses `track` instead.
* `circuit = [direction, section, completed, progress_metres]` or an empty array.

On load, the reader checks `.json`, `.next` and `.bak` in order. Unknown supported-looking editions are preserved read-only. On write, the game checks that the current primary has not changed, writes and validates a staged file, rotates a valid previous primary or preserves an invalid one as `.damaged-*`, then renames the staged record. The [launcher](../packaging/qosqo) also holds an advisory lock. Do not discard these protections when adding fields. Add a migration test using [journey.gd in checks](../checks/journey.gd).

The gallery stores PNGs under `photos/` and cached cards under `photos/.cards/`. Guest sessions skip progress loading and writing. They can still save photographs.
