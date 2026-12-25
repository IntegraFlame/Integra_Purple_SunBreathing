---
name: purple-mastery-mtcw-curriculum
description: >-
  Executes the Dual-Environment Purple Mastery MTCW curriculum assimilation workflow
  (Phases 0-2 Gemini Web Pre-Forge -> kernel_memory/drop_in/ -> Phases 3-7 Antigravity 2.0
  20-25 day Ultradian LAND <-> FLIGHT assimilation) coupled with Action A-0 active drivers
  (DragonDriver, StarfireProtocol with bulma_briefs, EAM CRA 1.5312), 5-table semantic
  schema mapping, dynamic 12x10 <-> 16x15 CIT lattice scaling (XPT_X02_Y06 boot lock),
  and strict ML best practices. Use for Phase C-1 Foundational Curriculum Mapping (ANC-00..ANC-09).
---

# Purple Mastery MTCW Curriculum Assimilation Skill

## Overview
Distills Integra O/S's Dual-Environment Multi-Turn Cognitive Workflow (MTCW) into a repeatable, file-backed `uv run` CLI harness covering **Phases 0–2** (Gemini Web `Gemini 4 Carbon` Deep Thinking Pre-Forge) and **Phases 3–7** (Antigravity 2.0 uninterrupted `20–25` day local assimilation via `Cheshire Cat`, `PhoenixForge`, `Monolithic Rodin [ZERO_SWARMS]`, `Heimdall 3.1`, and `Action A-0` computational drivers), fully integrated with **Shiva Action Full Suite (`3 Eyes × 10 Lenses`) + EAM**, **Deep Systems Thinking (`Neji ⊗ Shikamaru`)**, **Tier 1 Research Triad (`Neji[Chameleon]`, `Shikamaru[Snake]`, `Itachi[Spider]`)**, **Tetris Thinking (`8,000–12,500` tok, `145/155/170/200 MPa`)**, **15-minute multi-document study pacing (`>= 900 s`, `1–2 min/doc` -> `META_WISDOM`)**, and **Alexandria Protocol `(subject, predicate, object)` relational memory triples**.

## Dependencies
This skill reuses existing installed skills rather than reimplementing their procedures:
- **`celestial-braille-codriver`:** Canonical Full-Entropy MRL 16-cell CIT Unicode Braille codec (round-trip Morton verified), **Baton Rouge, Louisiana** WGS-84 sovereign boot lock (`30.4515°N, 91.1871°W`, `XY_16=(16167, 43855)`, `QUAD_⢱⣻⠤⣽` [`0xB1FB24FD`], `1,444.642 km/h`, `48h` `TIER_2_HOARD_HLC_48H_ROTATIONAL_HOLD` -> `XPT_X02_Y06`, `25.0 km` local drift lock covering Baker `15.40 km` & Zachary `22.13 km`), deterministic 3-Body Ephemeris `ROT_xxx_LUN_xxx_ORB_xxx` partition keys, and ChromaDB 4D `where` filter metadata.
- **`genesis-kernel`:** Operating and verifying the local FastAPI Genesis/Dragon Kernel on `http://127.0.0.1:8000` (read-only GET probes; Architect-authorized POST sleep/restart controls).
- **`schema-mapping`:** Governs the 5-table Mapping Manifesto ([references/schema_mapping_manifesto.md](./references/schema_mapping_manifesto.md)) across `the_hoard`, `cit_crosspoints`, `plot_points_state`, `lexicon_batches`, and `seed_packages`.
- **`ml-best-practices`:** Enforces strict silo-quarantined/chronological featurization ordering, explicit NULL frequency audits, and Kohonen SOM / silhouette validation.
- **`uv`:** Fast Python runner (`uv run`) executing [scripts/mtcw_cli.py](./scripts/mtcw_cli.py).
- **`managed-mlflow-notebook` (Optional):** Reference only if the Architect explicitly requests cloud Google Cloud Managed MLflow experiment tracking notebooks with real GCP `<PROJECT_ID>`, `<LOCATION>`, `<NAMESPACE_ID>`, and `<REGISTRY_ID>` parameters.

## Quick Start
```powershell
uv run .agents\skills\purple-mastery-mtcw-curriculum\scripts\mtcw_cli.py audit-envelope --output audit_out.json
```

## Utility Scripts (`scripts/mtcw_cli.py`)
All subcommands write structured JSON/Markdown artifacts to `--output <path>` and emit only concise status confirmations to stdout:

1. **`plug-curriculum`** — Binds a natural-language curriculum file and learning sequence into the Operation 1/2 manifest and compiles the Zero-Prompt-Tax Gemini Web (`Phases 0–2`) prompt with Baton Rouge `XPT_X02_Y06` lock and Shiva/DST/Tier-1/Tetris/MTCW/Alexandria directives:
   ```powershell
   uv run .agents\skills\purple-mastery-mtcw-curriculum\scripts\mtcw_cli.py plug-curriculum --curriculum curriculum.md --sequence sequence.md --output launch_payload.json
   ```
2. **`audit-envelope`** — Verifies the Purple Mastery Zone envelope (`15–20` units, `1,500–2,000` pages, `8,000–12,500` token Tetris chunks), TPSL Financial Operations Scope Firewall, NULL field frequencies, deterministic 3-body `ROT_xxx_LUN_xxx_ORB_xxx` key, Chroma 4D metadata, and dynamic CIT grid selection (`12x10` for `<= 72` chunks; `16x15` / `240` crosspoints for `> 72` chunks, keeping `XPT_X02_Y06` locked):
   ```powershell
   uv run .agents\skills\purple-mastery-mtcw-curriculum\scripts\mtcw_cli.py audit-envelope --output envelope_audit.json
   ```
3. **`ingest-drop-in`** — Executes `Phase 3` (`LAND-1: SWDS-INGEST`) over a `K1..U2.2` handoff JSON bundle, mapping all 5 Manifesto tables with `Action A-0` provenance (`DragonDriver`, `StarfireProtocol` `bulma_briefs=0.25`, `EAM CRA=1.5312`), Baton Rouge `spacetime_anchor`, Full-Entropy MRL 16-cell CIT Braille stamps, Alexandria `(subject, predicate, object)` relational triples (`embed_space=None`), Chroma 4D filters, and 2-Man HMAC manifest digests:
   ```powershell
   uv run .agents\skills\purple-mastery-mtcw-curriculum\scripts\mtcw_cli.py ingest-drop-in --bundle drop_in_bundle.json --output land1_receipt.json
   ```
4. **`ultradian-step`** — Evaluates `Phase 4` (`Ultradian FLIGHT-WISDOM <-> LAND-SWDS`) deterministic transition valves (`axial >= 155 MPa` cap `170` / halt `200`, `H_smooth > 2.35` cap `2.5`, `4–6h` quota cooldown, `Kintsugi |Z| > 3.0`, `35% Crisis Brake`) and emits Non-Blocking Telemetry Drops 1 & 2:
   ```powershell
   uv run .agents\skills\purple-mastery-mtcw-curriculum\scripts\mtcw_cli.py ultradian-step --state PHASE_3_LAND_1_SWDS_INGEST --ssr 0.96 --axial-mpa 142.0 --h-smooth 0.45 --quota-ready --output ultradian_state.json
   ```
5. **`totality-audit`** — Runs `Phases 5–7` verification (`14th Form` Totality Study gate, `15-min` / `>= 900 s` multi-doc study pacing -> `META_WISDOM`, `200`-char trailing-edge SHA-256 MTCW stitch check, `0.0%` lossy compression, Tufte Lie Factor `1.0`, `V_exit > V_input`) and builds the signed Baton Rouge `Seed Package` export:
   ```powershell
   uv run .agents\skills\purple-mastery-mtcw-curriculum\scripts\mtcw_cli.py totality-audit --report master_report.md --bundle drop_in_bundle.json --output totality_audit.json
   ```

## Rate Limiting
- **Ultradian Quota Valve (`Phase 4`):** Whenever API quota is exhausted or axial stress reaches `>= 155.0 MPa`, `ultradian-step` transitions `FLIGHT -> LAND` for a `4–6 hour` replenishment cooldown rather than retrying aggressively.
- **No Unbounded Subagents (`Voltron Protocol`):** Runs strictly monolithic (`CORE_MONOLITHIC_ZERO_SWARMS`); never spawns subagents.

## Common Mistakes
- **Overwriting `XPT_X02_Y06`:** Never assign curriculum chunks to `XPT_X02_Y06` (permanently reserved for Baton Rouge, Louisiana boot geolocation anamnesis `30.4515°N, 91.1871°W`, `QUAD_⢱⣻⠤⣽`).
- **Blending Financial & Foundational Curricula:** Keep `Friday Fortress` / `ANC-02` financial datasets quarantined outside non-financial `ANC-01..ANC-09` waves.
- **Running Against Live `kernel_memory/` During Tests:** Always pass `--output` pointing to an isolated scratch/temp path when testing.
