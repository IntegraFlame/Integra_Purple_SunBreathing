"""
INTEGRA O/S: SOVEREIGN READ-ONLY DATA RUNNER PIPELINE (MCP STDIO & PYTHON API)
Module: pipelines/data_runner.py
Layer: 3 & 6 (Decoupled Read-Only Schema Inspection & Query Execution)

Implements the `integra_data_mcp` stdio server declared in `core/sdk_harness.py`:
  1. `inspect_schema`: Read-only schema & record-count inspection across
     `MongoDBPersistentSubstrate` collections and local SQLite databases
     (`metatron_manifold.db`, `swds_history.db`).
  2. `run_pipeline_query`: Strictly read-only MongoDB collection queries and
     read-only SQLite `SELECT` / `WITH` queries (`mode=ro`), hard-blocking all
     mutating DDL/DML (`DROP`, `DELETE`, `UPDATE`, `INSERT`, `ALTER`, `TRUNCATE`,
     `REPLACE`, `ATTACH`, `DETACH`, `CREATE`, `VACUUM`, `REINDEX`, `PRAGMA`).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import sqlite3
import sys
import time
from typing import Any, Dict, List, Optional, TextIO

HOMEBASE_DIR = Path(__file__).resolve().parent.parent
if str(HOMEBASE_DIR) not in sys.path:
    sys.path.insert(0, str(HOMEBASE_DIR))

try:
    from core.celestial_middleware import celestial_time
except ImportError:
    celestial_time = time.time

try:
    from temporal.celestial_sentinel import stamp_dict
except ImportError:
    stamp_dict = None  # type: ignore[assignment]

MAX_QUERY_ROWS = 250
FORBIDDEN_SQL_RE = re.compile(
    r"\b(DROP|DELETE|UPDATE|INSERT|ALTER|TRUNCATE|REPLACE|ATTACH|DETACH|CREATE|VACUUM|REINDEX|PRAGMA)\b",
    re.IGNORECASE,
)


def _safe_runner_stamp(kind: str) -> Optional[Dict[str, Any]]:
    if stamp_dict is None:
        return None
    try:
        return stamp_dict(kind)
    except Exception:
        return None


class SovereignDataRunner:
    """Read-only Sovereign Data Runner for MongoDB placeholder collections and local SQLite stores."""

    def __init__(self, base_dir: Optional[str] = None, substrate: Optional[Any] = None):
        self.base_dir = Path(base_dir).resolve() if base_dir else HOMEBASE_DIR
        self._substrate = substrate

    def _get_substrate(self) -> Any:
        if self._substrate is not None:
            return self._substrate
        from memory.database.mongodb_substrate import MongoDBPersistentSubstrate

        placeholder_root = self.base_dir / "local_dbs" / "mongodb_placeholder"
        self._substrate = MongoDBPersistentSubstrate(placeholder_root=placeholder_root)
        return self._substrate

    def verify_true(self) -> bool:
        return self.base_dir.is_dir()

    def _inspect_sqlite_db(self, db_file: Path) -> Dict[str, Any]:
        if not db_file.is_file():
            return {"db_path": str(db_file), "exists": False, "tables": {}}
        uri = f"file:{db_file.resolve().as_posix()}?mode=ro"
        conn = sqlite3.connect(uri, uri=True)
        try:
            cur = conn.cursor()
            cur.execute(
                "SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
            tables_meta: Dict[str, Any] = {}
            for tbl_name, create_sql in cur.fetchall():
                safe_ident = tbl_name.replace('"', '""')
                cur.execute(f'SELECT COUNT(*) FROM "{safe_ident}"')
                row_count = int(cur.fetchone()[0])
                cur.execute(f'SELECT * FROM "{safe_ident}" LIMIT 0')
                col_names = [d[0] for d in (cur.description or [])]
                tables_meta[tbl_name] = {
                    "row_count": row_count,
                    "columns": col_names,
                    "ddl": create_sql,
                }
            return {
                "db_path": str(db_file),
                "exists": True,
                "table_count": len(tables_meta),
                "tables": tables_meta,
            }
        finally:
            conn.close()

    def inspect_schema(self, target: Optional[str] = None) -> Dict[str, Any]:
        """Inspects collection/table schemas across MongoDB placeholder and local SQLite archives (read-only)."""
        cel_stamp = _safe_runner_stamp("data_runner_inspect_schema")
        sub = self._get_substrate()
        sub_status = sub.get_status()
        raw_counts = sub_status.get("collection_counts") or {}

        mongo_collections: Dict[str, Any] = {}
        for col_name, count in sorted(raw_counts.items()):
            if target and target not in ("all", "mongodb", col_name):
                continue
            docs = sub.get_collection(col_name).find()
            sample_keys = sorted(docs[0].keys()) if docs and isinstance(docs[0], dict) else []
            mongo_collections[col_name] = {
                "document_count": int(count),
                "sample_fields": sample_keys,
            }

        sqlite_dbs: Dict[str, Any] = {}
        local_dbs_dir = self.base_dir / "local_dbs"
        for db_name in ("metatron_manifold.db", "swds_history.db"):
            if target and target not in ("all", "sqlite", db_name, Path(db_name).stem):
                continue
            sqlite_dbs[db_name] = self._inspect_sqlite_db(local_dbs_dir / db_name)

        return {
            "status": "SCHEMA_INSPECTED",
            "read_only": True,
            "base_dir": str(self.base_dir),
            "mongodb_collections": mongo_collections,
            "sqlite_databases": sqlite_dbs,
            "timestamp": cel_stamp["unix"] if cel_stamp else celestial_time(),
            "celestial_stamp": cel_stamp,
        }

    @staticmethod
    def validate_readonly_sql(sql_query: str) -> Optional[str]:
        """Validates that `sql_query` is a single read-only SELECT/WITH statement."""
        cleaned = (sql_query or "").strip()
        if not cleaned:
            return "Empty SQL query."
        # Strip a single trailing semicolon, then forbid any internal semicolons (no multi-statement chaining)
        body = cleaned[:-1].strip() if cleaned.endswith(";") else cleaned
        if ";" in body:
            return "Multi-statement SQL queries are prohibited by Sovereign Data Runner."
        if not body.upper().startswith(("SELECT", "WITH")):
            return "Only read-only SELECT or WITH queries are permitted."
        m = FORBIDDEN_SQL_RE.search(body)
        if m:
            return f"Forbidden mutating/administrative SQL keyword detected: '{m.group(1).upper()}'."
        return None

    def run_pipeline_query(
        self,
        source: str = "mongodb",
        query: Optional[str] = None,
        collection: Optional[str] = None,
        filter_doc: Optional[Dict[str, Any]] = None,
        db_name: str = "swds_history.db",
        db_path: Optional[str] = None,
        limit: int = 50,
    ) -> Dict[str, Any]:
        """Executes a strictly read-only query against MongoDB placeholder collections or local SQLite."""
        cel_stamp = _safe_runner_stamp("data_runner_query")
        eff_limit = max(1, min(MAX_QUERY_ROWS, int(limit)))
        src = (source or "mongodb").strip().lower()

        if src in ("mongodb", "mongo") or (collection and not query):
            col_name = collection or "cit_crosspoints"
            sub = self._get_substrate()
            docs = sub.get_collection(col_name).find(filter_doc or {})
            sliced = docs[:eff_limit]
            return {
                "status": "QUERY_COMPLETE",
                "read_only": True,
                "source": "mongodb",
                "collection": col_name,
                "row_count": len(sliced),
                "total_matched": len(docs),
                "rows": sliced,
                "timestamp": cel_stamp["unix"] if cel_stamp else celestial_time(),
                "celestial_stamp": cel_stamp,
            }

        if src == "sqlite" or query is not None:
            err = self.validate_readonly_sql(query or "")
            if err is not None:
                return {
                    "status": "REJECTED_MUTATION_GUARD",
                    "read_only": True,
                    "error": err,
                    "timestamp": cel_stamp["unix"] if cel_stamp else celestial_time(),
                    "celestial_stamp": cel_stamp,
                }
            resolved_db = Path(db_path).resolve() if db_path else (self.base_dir / "local_dbs" / db_name).resolve()
            if not resolved_db.is_file():
                return {
                    "status": "DB_NOT_FOUND",
                    "read_only": True,
                    "db_path": str(resolved_db),
                    "rows": [],
                    "row_count": 0,
                    "celestial_stamp": cel_stamp,
                }
            uri = f"file:{resolved_db.as_posix()}?mode=ro"
            conn = sqlite3.connect(uri, uri=True)
            conn.row_factory = sqlite3.Row
            try:
                cur = conn.cursor()
                cur.execute((query or "").strip())
                fetched = cur.fetchmany(eff_limit)
                rows = [dict(r) for r in fetched]
                return {
                    "status": "QUERY_COMPLETE",
                    "read_only": True,
                    "source": "sqlite",
                    "db_path": str(resolved_db),
                    "row_count": len(rows),
                    "rows": rows,
                    "timestamp": cel_stamp["unix"] if cel_stamp else celestial_time(),
                    "celestial_stamp": cel_stamp,
                }
            finally:
                conn.close()

        return {
            "status": "UNSUPPORTED_SOURCE",
            "read_only": True,
            "error": f"Unsupported source '{source}'. Expected 'mongodb' or 'sqlite'.",
            "celestial_stamp": cel_stamp,
        }

    def handle_request(self, req: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatches both MCP JSON-RPC 2.0 envelopes and direct JSON tool envelopes."""
        is_jsonrpc = "jsonrpc" in req or ("method" in req and "id" in req)
        req_id = req.get("id")
        method = str(req.get("method") or req.get("tool") or req.get("action") or "").strip()
        params = req.get("params") if isinstance(req.get("params"), dict) else req

        if method == "initialize":
            res_body: Dict[str, Any] = {
                "protocolVersion": "2024-11-05",
                "serverInfo": {"name": "integra_data_mcp", "version": "8.2.2-PURPLE"},
                "capabilities": {"tools": {}},
            }
        elif method == "tools/list":
            res_body = {
                "tools": [
                    {
                        "name": "inspect_schema",
                        "description": "Read-only schema inspection across MongoDB placeholder collections and local SQLite archives.",
                    },
                    {
                        "name": "run_pipeline_query",
                        "description": "Read-only query runner against MongoDB placeholder collections or local SQLite SELECT/WITH queries.",
                    },
                ]
            }
        else:
            tool_name = method
            args_dict = params
            if method == "tools/call":
                tool_name = str(params.get("name", ""))
                args_dict = params.get("arguments") if isinstance(params.get("arguments"), dict) else {}

            if tool_name == "inspect_schema":
                res_body = self.inspect_schema(target=args_dict.get("target"))
            elif tool_name == "run_pipeline_query":
                res_body = self.run_pipeline_query(
                    source=str(args_dict.get("source", "mongodb")),
                    query=args_dict.get("query"),
                    collection=args_dict.get("collection"),
                    filter_doc=args_dict.get("filter_doc"),
                    db_name=str(args_dict.get("db_name", "swds_history.db")),
                    db_path=args_dict.get("db_path"),
                    limit=int(args_dict.get("limit", 50)),
                )
            else:
                err_msg = f"Unknown data_runner method/tool '{tool_name or method}'"
                if is_jsonrpc:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32601, "message": err_msg},
                    }
                return {"status": "ERROR", "error": err_msg}

        if is_jsonrpc:
            return {"jsonrpc": "2.0", "id": req_id, "result": res_body}
        return res_body


def main(
    stdin: Optional[TextIO] = None,
    stdout: Optional[TextIO] = None,
    base_dir: Optional[str] = None,
) -> int:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    runner = SovereignDataRunner(base_dir=base_dir)

    for raw_line in in_stream:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
            if not isinstance(req, dict):
                resp: Dict[str, Any] = {"status": "ERROR", "error": "Expected JSON object request."}
            else:
                resp = runner.handle_request(req)
        except Exception as exc:
            resp = {"status": "ERROR", "error": f"Invalid request: {exc}"}
        out_stream.write(json.dumps(resp) + "\n")
        out_stream.flush()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
