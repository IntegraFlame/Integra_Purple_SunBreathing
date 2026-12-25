---
name: celestial-braille-codriver
description: Compute 4D orbital ephemeris time coordinates and 16-cell CIT Braille taxonomic labels for knowledge indexing, spatial-temporal memory retrieval, and architectural analysis. Use when working with Integra O/S notes, Celestial Time, CIT coordinates, Braille taxonomic labels, or Heimdall-Phoenix-Rodin memory routing.
---
# Celestial Braille Codriver

Format and route spatial-temporal knowledge coordinates using the Celestial Time framework and the 16-cell Coordinate Indexing Taxonomy (CIT) Braille labeling structure.

## When to Use

- Analyzing or indexing notes and architectural specifications within the Integra O/S workspace.
- Generating or auditing 16-cell CIT Braille taxonomic labels and 4D orbital partition keys.
- Routing memory lookups across epistemic depth zones (`Z1` to `Z5`) and thematic domain meridians (`M01` to `M12`).

## Steps

### 1. Compute the Celestial Time Header (`Cells 00..03`)

Anchor the analysis in a consistent temporal and geographic reference frame:

- Express the active UTC timestamp as a 4-byte big-endian unsigned integer mapped to the first 4 Braille cells (`Cells 00..03`).
- Reference the baseline geolocation anchor (Baker, Louisiana `30.5888 N, -91.1673 W` and crosspoint `XPT_X02_Y06` within a `25.0 km` local tolerance).
- Derive the rotational angle, lunar synodic phase fraction, and Keplerian solar true anomaly to format the partition key `ROT_xxx_LUN_xxx_ORB_xxx`.

### 2. Classify Task Scale and Archetype (`Cell 04`)

Evaluate task complexity and storage archetype using the 8-dot pattern cell (`Cell 04`):

- Distinguish constructive synthesis from forensic audit (`Dot 1`) and macro multi-step workflows from local lookups (`Dot 2`).
- Route high-complexity tasks (`Dot 3`) to multi-pass synthesis and source-grounded lookback checks, while resolving routine lookups directly.
- Tag the record archetype across Knowledge Documents (`Dot 4`), Save-State Checkpoints (`Dot 5`), Topological Inflections (`Dot 6`), MRL Compaction (`Dot 7`), or Anomaly Quarantine (`Dot 8`).

### 3. Project Cartographic Coordinates and Semantic Signature (`Cells 05..15`)

Map the topic onto the `12 x 10` CIT crosspoint grid and recursive quadtree:

- **Epistemic Latitude (`Y`-Axis):** Assign `Z5_NORTH_POLE` (core axioms), `Z4_N_TEMPERATE` (system models), `Z3_EQUATORIAL` (cross-domain synthesis), `Z2_S_TEMPERATE` (code and telemetry), or `Z1_SOUTH_POLE` (cold archive).
- **Domain Meridian (`X`-Axis):** Assign `M01` (Quant Macro), `M02` (Risk & Game Theory), `M03` (Execution), `M04` (Cybernetics/Systems), `M05` (Neural Topologies), `M06` (Bitmasks/Structures), `M07` (Epistemology/Logic), `M08` (Classical Canon), `M09` (Cognitive Science), `M10` (Visual Geometry & Neuroscience), `M11` (Physics/Thermodynamics), or `M12` (Archives).
- **Spatial & Semantic Cells:** Encode the interleaved 2D quadtree coordinates in `Cells 05..08` (`XPT_Xxx_Yyy`) and the 7-cell semantic fingerprint in `Cells 09..15`.

### 4. Format Compact Telemetry Without Boilerplate

- Reconcile retrieved sources across content similarity (`What`), taxonomic grid region (`Where`), and timestamp lineage (`When`) so older drafts do not override newer verified specifications.
- Keep telemetry concise by placing a single one-line coordinate stamp at the top of the response before delivering the full substantive answer:
  `[CIT <16-cell-label> | <ROT_xxx_LUN_xxx_ORB_xxx> | <Hem>/<Zone>/<Meridian> -> <XPT_Xxx_Yyy> | Gate: <System1|Bicameral>]`

## Gotchas

- **Single-File Markdown Only:** Do not bundle executable scripts into this skill so it remains compatible with chat environments.
- **Avoid Verbose Headers:** Keep the coordinate stamp to one line unless the user explicitly asks for a full diagnostic table.
