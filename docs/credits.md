# Credits, evidence and distribution

[Project notice](../LICENSE.md) · [Original notices](../game/legal/) · [Places](places.md) · [Bibliography](references.md)

The original game material has no public reuse licence selected. Its application metadata uses `LicenseRef-Qosqo`. This source package keeps the original terms. Making a repository visible to the public does not by itself grant a general licence to reuse its contents. Review the intended audience and all component terms before publishing. The licence of the AppStream metadata is separate from the licence of the game.

## Component notices

| Component | Included files and attribution |
| --- | --- |
| Original game | [Qosqo.txt](../game/legal/Qosqo.txt) and the [project notice](../LICENSE.md). |
| Godot | [Engine licence](../game/legal/Godot-LICENSE.txt) and [third-party copyright notices](../game/legal/Godot-COPYRIGHT.txt). Install Godot and the export template separately. |
| Type | [Cinzel](../game/legal/Cinzel-OFL.txt) and [Manrope](../game/legal/Manrope-OFL.txt), under the SIL Open Font License. Both font files are in [game/ui](../game/ui/). |
| Figure inputs | [Figures.txt](../game/legal/Figures.txt) credits the CC0 MakeHuman base and shape targets. Source geometry is in [research](../research/). No MakeHuman application is required. |
| Surface inputs | [Surfaces.txt](../game/legal/Surfaces.txt) lists the Poly Haven contributors and CC0 sources. The compiler reads [selected JPEGs](../assets/cc0/) and [credit metadata](../research/poly.json). |
| Terrain | [Geography.txt](../game/legal/Geography.txt) covers SRTM, NASA, NGA, USGS and the Mapzen terrain tiles. The two compressed elevation inputs live under [research](../research/). |
| Modern map | © OpenStreetMap contributors. The [adapted way data](../tools/today.json) and [release label data](../releases/1.1.0/osm-labels-2026.json) are under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). See [Geography.txt](../game/legal/Geography.txt) for attribution, file layout and the Geofabrik snapshot. |
| Astronomy | [Sky.txt](../game/legal/Sky.txt) identifies the catalogues, image producers, lunar and eclipse data, astronomical software and modelling conventions. [night.py](../tools/night.py) pins the optional external inputs. |

The normal build recreates `game/data/today.json` from the adapted database. The label snapshot here lets a reader inspect that output without building. The package script installs both adapted databases and the notices under `/app/share/doc/org.qosqo.Puma/`. Retain the notices with the corresponding work when distributing a modified copy.

## Editorial guidance

The year 1450 sets the model's time and astronomical reference. It does not fix a verified construction date for every site. A surviving foundation constrains a plan more strongly than it constrains a roof, a room's use or a person's appearance. A modern contour line can inform a slope without giving the ground level of an earlier street. A later written description may preserve important information while describing a different stage of construction.

Keep the four guide categories meaningful. Distinguish surviving traces, written accounts, interpretive proposals and landscape. Record the evidence, which feature it supports, what remains conjectural and how to find the passage. Preserve disagreement between sources where it matters. The modern layer is for orientation and is unsuitable for present-day navigation or property surveys.

The [reference index](references.md) includes the bibliography and links for consultation. The game contains original summaries. The cited publications, external downloads and third-party institutions do not endorse this reconstruction.
