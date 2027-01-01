---
name: celestial-braille-codriver
description: Compute 4D 3-body orbital ephemeris time coordinates and 16-cell CIT Braille taxonomic labels for knowledge indexing, spatial-temporal memory retrieval, and architectural analysis. Use when working with Integra O/S notes, Celestial Time, Boot Geolocation Anamnesis, CIT coordinates, Braille taxonomic labels, or Heimdall-Phoenix-Rodin memory routing.
---
# Celestial Braille Codriver

Format and route spatial-temporal knowledge coordinates using the Celestial Time framework, 3-Body Ephemeris kinematics, and the 16-cell Coordinate Indexing Taxonomy (CIT) Braille labeling structure.

## When to Use

- Analyzing or indexing notes and architectural specifications within the Integra O/S workspace.
- Generating or auditing 16-cell CIT Braille taxonomic labels, Boot Geolocation Anamnesis locks, and 4D 3-body orbital partition keys.
- Routing memory lookups across epistemic depth zones (`Z1` to `Z5`) and thematic domain meridians (`M01` to `M12`).

## Steps

### 1. Compute the Celestial Time Header (`Cells 00..03`) & 3-Body Partition Key

Anchor the analysis in a deterministic temporal and WGS-84 geographic reference frame:

- Express the active UTC timestamp as a 4-byte big-endian unsigned integer (`>I`) mapped to the first 4 Unicode Braille cells (`Cells 00..03`, `U+2800 + byte`).
- Reference the baseline Sovereign Geolocation Seed (**Baton Rouge, Louisiana** `30.4515°N, 91.1871°W` / `30.4515°, -91.1871°`, `XY_16 = (16167, 43855)`, `XY_12 = (1010, 2740)`, `QUAD_⢱⣻⠤⣽` [`0xb1fb24fd`]) and reserved crosspoint `XPT_X02_Y06` within a `25.0 km` local tolerance (locking local hosts such as Baker `30.5888°N, 91.1673°W` at `15.40 km` and Zachary `30.6485°N, 91.1565°W` at `22.13 km` cleanly to `XPT_X02_Y06` without Zenkai snap-back).
- Enforce the **48-hour (`172,800 s` / `2.005476` sidereal rotations) boot-ping persistence hold** (`TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD`) in `hlc_boot_journal` before any external Tier-1 / Google Maps re-ping.
- Compute observer ECEF, ECI, and tangential rotational velocity strictly on the WGS-84 ellipsoid ($N(\phi) = a / \sqrt{1 - e^2 \sin^2 \phi}$; `1,444.642 km/h` at Baton Rouge, LA).
- Derive the canonical **Active Frame 3 (`baton_rouge_almanac_48h`, `-91.1871`) + Keplerian True Anomaly** partition key `ROT_xxx_LUN_xxx_ORB_xxx` from:
  - `ROT`: Active Frame 3 Earth rotation (`int(earth_rotation_deg) % 360`, 3 digits).
  - `LUN`: Active Frame 3 lunar cycle ratio (`int(lunar_cycle_ratio * 1000) % 1000`, 3 digits).
  - `ORB`: Keplerian solar/Earth true anomaly (`int(true_anomaly_deg) % 360`, 3 digits).
  (The pure 3-Body Ephemeris `LMST/Elongation/TrueAnom` key remains exposed alongside as diagnostic `celestial_partition_key_3body`.)
- Apply the **6-Stage First-Principles Trajectory Math** (`Look-Backward` & `Look-Forward`) using unrounded `float64` radians (`mean_anomaly_rad`, `eccentric_anomaly_rad`, `true_anomaly_rad`): recover exact Time & Point of Origin via closed-form inverse Kepler ($E \to M = E - e\sin E \to \hat{t}_{\text{origin}}$, $< 10^{-6}\,\text{s}$ error) and project future trajectories via Newton-Raphson propagation ($M(t+\Delta t) \to E \to \nu$), preserving immutable `Frame 1`/`Frame 2` (`-91.1673`) history alongside active `Frame 3` (`baton_rouge_almanac_48h`, `anchor_lon: -91.1871`).

### 2. Classify Task Scale and Archetype (`Cell 04`)

Evaluate task complexity and storage archetype using the 8-dot pattern cell (`Cell 04`):

- Distinguish constructive synthesis from forensic audit (`Dot 1`, `0x01`) and macro multi-step workflows from local lookups (`Dot 2`, `0x02`).
- Route high-complexity tasks (`Dot 3`, `0x04`) to multi-pass synthesis and source-grounded lookback checks, while resolving routine lookups directly.
- Tag the record archetype across Knowledge Documents (`Dot 4`, `0x08`), Save-State Checkpoints (`Dot 5`, `0x10`), Topological Inflections (`Dot 6`, `0x20`), Holographic/MRL Compaction (`Dot 7`, `0x40`), or Kintsugi Anomaly Quarantine (`Dot 8`, `0x80`).

### 3. Project Cartographic Coordinates and Semantic Signature (`Cells 05..15`)

Map the topic onto the `12 x 10` CIT crosspoint grid (`120` crosspoints for `<= 72` chunks; scales dynamically to `16 x 15` / `240` crosspoints for `Phase C-1` corpora with `> 72` chunks, always keeping `XPT_X02_Y06` strictly reserved for Baton Rouge, LA boot anamnesis; `Y=0` South Pole `-90°` to North Pole `+90°`; `X = Longitude`, `Y = Latitude`) and recursive quadtree:

- **Epistemic Latitude (`Y`-Axis):** Assign `Z5_NORTH_POLE` (`+66.5°..+90°`, core axioms), `Z4_N_TEMPERATE` (`+23.5°..+66.5°`, system models), `Z3_EQUATORIAL` (`-23.5°..+23.5°`, cross-domain synthesis), `Z2_S_TEMPERATE` (`-66.5°..-23.5°`, code and telemetry), or `Z1_SOUTH_POLE` (`-90°..-66.5°`, cold archive).
- **Domain Meridian (`X`-Axis):** Assign `M01`..`M12` (`30°` bands from `-180°` to `+180°`: `M01` Quant Macro, `M02` Risk & Game Theory / Thermodynamics, `M03` Execution / Celestial Temporal, `M04` Cybernetics / Heimdall Sensory, `M05` Neural Topologies / Cheshire Thalamus, `M06` Bitmasks / Rodin Topology, `M07` Epistemology / Y789 Analytical, `M08` Classical Canon / Nexus Synthetic, `M09` Cognitive Science / Shiva Deconstruction, `M10` Visual Geometry / Phoenix Neuroevolution, `M11` Physics / Friday Fortress, `M12` Archives / Kintsugi Defense).
- **Spatial & Semantic Cells:** Encode the 32-bit Morton Z-Order quadtree coordinates in `Cells 05..08` using the single canonical per-byte MSB-to-dot0 bit layout (`bits 0,2,4,6 = Y/Lat`, `bits 1,3,5,7 = X/Lon`) and round-trip verify `(X_16, Y_16)` (never hand-transcribe Braille quads). Encode the 56-bit full-entropy SimHash semantic fingerprint in `Cells 09..15` with full-entropy 64D/768D MRL unfolding (zero 24-bit tail cloning or 11x periodic repetition).
- **ChromaDB 4D Metadata Filtering:** When filtering spatial-temporal retrieval queries in ChromaDB, pass `where` metadata keys `celestial_partition_key`, `grid_bucket`, `cit_crosspoint_id`, and `latitudinal_zone`.

### 4. Format Compact Telemetry Without Boilerplate

- Reconcile retrieved sources across content similarity (`What`), taxonomic grid region (`Where`), and timestamp lineage (`When`) so older drafts do not override newer verified specifications.
- Format coordinates cleanly (`30.4515°N, 91.1871°W` or signed `30.4515°, -91.1871°` — never combine `-` with `W`/`S`) and derive `CST`/`CDT` dynamically.
- Keep telemetry concise by placing a single one-line coordinate stamp at the top of the response before delivering the full substantive answer:
  `[CIT <16-cell-label> | <ROT_xxx_LUN_xxx_ORB_xxx> | <Hem>/<Zone>/<Meridian> -> <XPT_Xxx_Yyy> | Gate: <System1|Bicameral>]`

## Gotchas

- **Single-File Markdown Only:** Do not bundle executable scripts into this skill so it remains compatible with chat environments.
- **Avoid Verbose Headers:** Keep the coordinate stamp to one line unless the user explicitly asks for a full diagnostic table.
- **Active Frame 3 + True Anomaly Switchover Complete:** `TODO_EOD_SWDS_FRAME2_TRUE_ANOMALY_SWITCH` is active (`active_frame: 3`, `baton_rouge_almanac_48h`, `anchor_lon: -91.1871`); existing plotted CIT crosspoints and historical `ROT_xxx_LUN_xxx_ORB_xxx` metadata require zero remapping.
