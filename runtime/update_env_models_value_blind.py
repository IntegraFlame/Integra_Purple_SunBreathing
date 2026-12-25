"""Value-blind in-place model updater for integra-homebase/.env and env_file_map.env.

NEVER prints, logs, or echoes any secret values. Preserves every existing API key
and token verbatim in memory while upgrading non-secret model keys to the true
Option A Bicameral Model Roster (`gemini-4-argon` Left + `claude-opus-5-5` Right).
"""
from __future__ import annotations

import json
import pathlib
import sys

HB = pathlib.Path(r"c:\Users\Javon Jenkins\OneDrive\Desktop\Integra_Purple_SunBreathing\integra-homebase")
DOT_ENV = HB / ".env"
ENV_MAP = HB / "env_file_map.env"

MODEL_UPDATES_QUOTED = {
    "CHESHIRE_MODEL": '"gemini-3.8-flash"',
    "Y789_MODEL": '"gemini-4-argon"',
    "NEXUS_MODEL": '"claude-opus-5-5"',
    "SHIVA_MODEL": '"claude-sonnet-5-5"',
    "RODIN_MODEL": '"gemini-3.8-flash"',
    "RODIN_EMBED_MODEL": '"gemini-embedding-2"',
    "RODIN_EMBED_DIM": '"768"',
    "JEAN_GREY_MODEL": '"gemini-3.8-flash"',
    "CHESHIRE_PROTOCOL_MODEL": '"gemini-3.8-flash"',
    "THINKING_BUDGET": '"8192"',
}

SECRET_TOKENS = ("KEY", "TOKEN", "SECRET", "PASS", "ACCESS", "AUTH", "PRIVATE", "CREDENTIAL", "COOKIE", "CLAUDE")


def _extract_kv(path: pathlib.Path) -> dict[str, str]:
    kv: dict[str, str] = {}
    if not path.exists():
        return kv
    for raw_ln in path.read_text(encoding="utf-8", errors="replace").splitlines():
        s = raw_ln.strip()
        if not s or s.startswith("#") or "=" not in s:
            continue
        k, _, v = s.partition("=")
        k = k.strip()
        v = v.strip()
        if k and v:
            kv[k] = v
    return kv


def update_dot_env() -> dict[str, str]:
    raw_bytes = DOT_ENV.read_bytes()
    eol = "\r\n" if (raw_bytes.count(b"\r\n") > 0 and raw_bytes.count(b"\n") == raw_bytes.count(b"\r\n")) else "\n"
    lines = raw_bytes.decode("utf-8", errors="replace").splitlines()
    seen: set[str] = set()
    new_lines: list[str] = []
    for ln in lines:
        s = ln.strip()
        if s and not s.startswith("#") and "=" in s:
            k = s.split("=", 1)[0].strip()
            if k in MODEL_UPDATES_QUOTED:
                new_lines.append(f"{k}={MODEL_UPDATES_QUOTED[k]}")
                seen.add(k)
                continue
        new_lines.append(ln)
    for k, v in MODEL_UPDATES_QUOTED.items():
        if k not in seen:
            new_lines.append(f"{k}={v}")
    DOT_ENV.write_bytes((eol.join(new_lines) + eol).encode("utf-8"))
    return {k: v.strip('"') for k, v in MODEL_UPDATES_QUOTED.items()}


def rewrite_env_file_map() -> dict[str, bool]:
    raw_bytes = ENV_MAP.read_bytes() if ENV_MAP.exists() else b""
    eol = "\r\n" if (raw_bytes.count(b"\r\n") > 0 and raw_bytes.count(b"\n") == raw_bytes.count(b"\r\n")) else "\n"
    existing_map = _extract_kv(ENV_MAP)
    existing_dot = _extract_kv(DOT_ENV)

    def _pick(key: str, default: str = "") -> str:
        val = existing_map.get(key) or existing_dot.get(key) or default
        return val.strip().strip('"').strip("'")

    gemini_key = _pick("GEMINI_API_KEY")
    claude_key = _pick("CLAUDE_API_KEY")
    firecrawl_key = _pick("FIRECRAWL_API_KEY")
    chroma_key = _pick("CHROMA_API_KEY")
    git_pat = _pick("Git_personal_access")
    workspace_id = _pick("ANTHROPIC_WORKSPACE_ID")
    gcp_project = _pick("GOOGLE_CLOUD_PROJECT", "integra-deployment-package")
    gcp_location = _pick("GOOGLE_CLOUD_LOCATION", "global")
    use_vertex = _pick("GOOGLE_GENAI_USE_VERTEXAI", "true")

    out_lines = [
        "# =============================================================================",
        "# INTEGRA O/S: Environment Variable Map & Bicameral Model Architecture Reference",
        "# Canonical Source of Truth aligned with models.yml, config/models.yml, & .env",
        "# =============================================================================",
        "",
        "# --- Core AI Engine Keys ---",
        f"GEMINI_API_KEY={gemini_key}",
        f"CLAUDE_API_KEY={claude_key}",
        f"GOOGLE_GENAI_USE_VERTEXAI={use_vertex}",
        f"USE_VERTEXAI={use_vertex}",
        f"GOOGLE_CLOUD_PROJECT={gcp_project}",
        f"GOOGLE_CLOUD_LOCATION={gcp_location}",
    ]
    if workspace_id:
        out_lines.append(f"ANTHROPIC_WORKSPACE_ID={workspace_id}")

    out_lines.extend([
        "",
        "# --- 7-Agent Bicameral Model Architecture & Routing (Active KEY=VALUE) ---",
        "Y789_MODEL=gemini-4-argon",
        "Y789_THINKING_LEVEL=high",
        "NEXUS_MODEL=claude-opus-5-5",
        "SHIVA_MODEL=claude-sonnet-5-5",
        "CHESHIRE_MODEL=gemini-3.8-flash",
        "RODIN_MODEL=gemini-3.8-flash",
        "RODIN_EMBED_MODEL=gemini-embedding-2",
        "RODIN_EMBED_DIM=768",
        "JEAN_GREY_MODEL=gemini-3.8-flash",
        "CHESHIRE_PROTOCOL_MODEL=gemini-3.8-flash",
        "THINKING_BUDGET=8192",
        "",
        "# --- Substrate, Memory & Tooling ---",
        f"FIRECRAWL_API_KEY={firecrawl_key}",
        f"CHROMA_API_KEY={chroma_key}",
        f"Git_personal_access={git_pat}",
        "",
        "# =============================================================================",
        "# Model Architecture & Thinking Budget Specification (YAML Reference)",
        "# Active YAML files: models.yml | config/models.yml | Modelsthinkuingbudget.yml",
        "# =============================================================================",
        "# y789_left:",
        '#   model: "gemini-4-argon"',
        '#   role: "Deep Think / Spock / Y789 Engine (Left Hemisphere Analytical)"',
        '#   thinking_level: "high"',
        "#   token_budget: 250000",
        "# nexus_right:",
        '#   model: "claude-opus-5-5"',
        '#   role: "Synthesis / Kirk / Nexus Engine (Right Hemisphere Synthetic)"',
        "#   budget: 4096",
        "# cheshire_cat_kernel:",
        '#   model: "gemini-3.8-flash"',
        '#   role: "Thalamic Arbitrator / Y789Nexus_dual_cognitive engine"',
        "# rodin_retrieval:",
        '#   model: "gemini-3.8-flash"',
        '#   embedding_model: "gemini-embedding-2" (768d)',
        '#   role: "KNN Memory Node delegator and neural network mapping"',
        "# jean_grey_phoenix:",
        '#   model: "gemini-3.8-flash"',
        '#   role: "Autonomous SWDS Flight Daemon"',
        '#   thinking_level: "high"',
        "# cheshire_protocol:",
        '#   model: "gemini-3.8-flash"',
        '#   role: "Environment Autonomous Agent complex thinking time management"',
        "# shiva_orchestrator:",
        '#   model: "claude-sonnet-5-5"',
        '#   role: "Cognitive throttling through Eyes and Lens delegation"',
        "#   budget: 4096",
    ])
    ENV_MAP.write_bytes((eol.join(out_lines) + eol).encode("utf-8"))
    return {
        "GEMINI_API_KEY_preserved": bool(gemini_key),
        "CLAUDE_API_KEY_preserved": bool(claude_key),
        "FIRECRAWL_API_KEY_preserved": bool(firecrawl_key),
        "CHROMA_API_KEY_preserved": bool(chroma_key),
        "Git_personal_access_preserved": bool(git_pat),
    }


def main() -> int:
    dot_models = update_dot_env()
    map_preserved = rewrite_env_file_map()

    # Verify zero secret leakage in output payload
    secrets_set = set()
    for p in (DOT_ENV, ENV_MAP):
        for k, v in _extract_kv(p).items():
            clean_v = v.strip('"').strip("'")
            if len(clean_v) >= 12 and any(tok in k.upper() for tok in SECRET_TOKENS):
                secrets_set.add(clean_v)

    payload = {
        "dot_env_models_updated": dot_models,
        "env_file_map_keys_preserved": map_preserved,
        "stale_3_1_pro_remaining": "gemini-3.1-pro" in DOT_ENV.read_text(encoding="utf-8", errors="replace"),
        "stale_argus_remaining": "argus" in ENV_MAP.read_text(encoding="utf-8", errors="replace").lower(),
    }
    serialized = json.dumps(payload, indent=2)
    leak_count = sum(1 for sv in secrets_set if sv in serialized)
    payload["secret_leak_count"] = leak_count
    print(json.dumps(payload, indent=2))
    return 0 if leak_count == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
