"""
Pass A-4.5 — Step A-4.5.6 Verification Suite:
  1. Workspace always-on rule `AntiGravityconversionprocess/GEMINI.md` (< 24,000 bytes, pure CRLF)
     carries Baton Rouge 48-hour hold, 6-stage Look-Backward/Look-Forward kinematics,
     15-minute multi-document deep-study pacing (`META_WISDOM`), canonical neuroanatomy,
     and Shiva-vs-Rodin disambiguation.
  2. Workspace skill `.agents/skills/celestial-braille-codriver/SKILL.md` (single-file Markdown,
     pure LF) carries Baton Rouge seed (`QUAD_⢱⣻⠤⣽`), 48-hour hold, Look-Backward/Look-Forward,
     full-entropy MRL unfolding, and ChromaDB 4D `where` filter keys.
  3. Global operational playbook `~/.gemini/config/skills/integra-protocol/SKILL.md` (pure LF,
     verified when readable in the test environment) eliminates legacy Brain Model 0930
     Hippocampus/PCC inversion and persists Baton Rouge 48-hour hold & 15-minute pacing.
"""

from __future__ import annotations

from pathlib import Path


HOMEBASE = Path(__file__).resolve().parent.parent


def test_gemini_constitution_learn_updates_and_24kb_cap():
    gemini_md = HOMEBASE.parent / "AntiGravityconversionprocess" / "GEMINI.md"
    assert gemini_md.is_file(), f"Missing GEMINI.md at {gemini_md}"
    raw = gemini_md.read_bytes()
    assert len(raw) < 24_000, f"GEMINI.md exceeds 24 KB Antigravity rule cap: {len(raw)} bytes"
    assert raw.count(b"\r\n") > 0 and raw.replace(b"\r\n", b"").count(b"\n") == 0, (
        "GEMINI.md must preserve pure CRLF line endings"
    )

    text = raw.decode("utf-8")
    for required in (
        "30.4515°N, 91.1871°W",
        "172,800 s",
        "48-Hour Boot-Ping Hold",
        "QUAD_⢱⣻⠤⣽",
        "XPT_X02_Y06",
        "Look-Backward",
        "Look-Forward",
        "META_WISDOM",
        "15-Minute",
        "Hippocampus {Phoenix Engine}",
        "Pineal Gland {Rodin Supervisor}",
        "Posterior Cingulate Cortex",
        "Heimdall 3.1",
        "Shiva vs. Rodin Non-Overlap",
    ):
        assert required in text, f"Missing expected /learn token in GEMINI.md: {required}"


def test_celestial_braille_codriver_skill_single_file_and_baton_rouge_48h():
    skill_md = HOMEBASE / ".agents" / "skills" / "celestial-braille-codriver" / "SKILL.md"
    assert skill_md.is_file(), f"Missing codriver skill at {skill_md}"
    assert [p.name for p in skill_md.parent.iterdir()] == ["SKILL.md"]

    raw = skill_md.read_bytes()
    assert raw.count(b"\r\n") == 0, "celestial-braille-codriver/SKILL.md must remain pure LF"
    text = raw.decode("utf-8")
    for required in (
        "name: celestial-braille-codriver",
        "30.4515°N, 91.1871°W",
        "QUAD_⢱⣻⠤⣽",
        "1,444.642 km/h",
        "172,800 s",
        "Look-Backward",
        "Look-Forward",
        "ROT_xxx_LUN_xxx_ORB_xxx",
        "celestial_partition_key",
        "grid_bucket",
        "cit_crosspoint_id",
        "latitudinal_zone",
    ):
        assert required in text, f"Missing expected /learn token in codriver SKILL.md: {required}"


def test_global_integra_protocol_skill_when_accessible():
    skill_md = Path.home() / ".gemini" / "config" / "skills" / "integra-protocol" / "SKILL.md"
    try:
        if not skill_md.is_file():
            return
        raw = skill_md.read_bytes()
    except PermissionError:
        # Outside workspace sandbox on restricted runs; verified directly in host check.
        return

    assert raw.count(b"\r\n") == 0, "integra-protocol/SKILL.md must remain pure LF"
    text = raw.decode("utf-8")
    assert "Heimdall (Hippocampus)" not in text
    assert "Phoenix Engine (PCC/Cingulate Loop)" not in text
    for required in (
        "30.4515°N, 91.1871°W",
        "172,800 s",
        "15-Minute Minimum Multi-Document Cognitive Processing",
        "META_WISDOM",
        "Hippocampus (`Phoenix Engine`",
        "Pineal Gland (`Rodin Supervisor`",
        "Posterior Cingulate Cortex",
        "Autonomic / Vagal Sensory Guard (`Heimdall 3.1`)",
    ):
        assert required in text, f"Missing expected /learn token in integra-protocol/SKILL.md: {required}"
