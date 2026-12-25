# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Tools to run vector and hybrid search against MongoDB collections."""

from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import math
from typing import Any
from typing import TYPE_CHECKING

try:
  from google.genai import types as genai_types
except ImportError:
  genai_types = None  # type: ignore

try:
  from ._settings import DEFAULT_MONGODB_TOOL_SETTINGS, MongoDbToolSettings
except ImportError:
  from memory._settings import DEFAULT_MONGODB_TOOL_SETTINGS, MongoDbToolSettings

from memory.database.mongodb_substrate import MONGODB_SUBSTRATE

if TYPE_CHECKING:
  from google.genai import Client

logger = logging.getLogger("google_adk." + __name__)

_SEARCH_SCORE_ALIAS = "search_score"
_VECTOR_PIPELINE_NAME = "vector"
_FULL_TEXT_PIPELINE_NAME = "full_text"

# $vectorSearch rejects a numCandidates above this.
_MAX_NUM_CANDIDATES = 10000

# How many documents each $rankFusion arm returns, as a multiple of the final
# limit. Rank fusion can only rank what the arms hand it, so an arm that stops
# at the final limit hides every document the other arm would have promoted.
_RANK_FUSION_ARM_OVERSAMPLE = 5

# The only operators allowed in a caller-supplied `filter`: the set
# $vectorSearch.filter accepts. The same dict also reaches $match in
# hybrid_search, which accepts all of MQL, so an allowlist is what keeps the
# two arms agreeing on what a filter may express. A denylist does not: it
# leaves the $match arm richer than the vector arm, so the same filter would
# mean one thing to vector_search and another to hybrid_search, and it lets
# through $where and $expr, which run server-side expressions the vector arm
# cannot express at all.
_ALLOWED_FILTER_OPERATORS = frozenset([
    "$eq",
    "$ne",
    "$gt",
    "$gte",
    "$lt",
    "$lte",
    "$in",
    "$nin",
    "$exists",
    "$and",
    "$or",
    "$not",
    "$nor",
])


def _json_safe(value: Any) -> Any:
  """Returns the value unchanged if JSON-serializable, else its string form."""
  try:
    json.dumps(value)
    return value
  except (TypeError, ValueError, OverflowError):
    return str(value)


def _check_filter(filter: Any) -> None:
  """Raises ValueError if the filter uses an operator outside the allowlist.

  The filter comes from the model, so every nesting level is checked, not just
  the top. Field names cannot start with `$` in a query predicate, so any
  `$`-prefixed key here is an operator.
  """
  if isinstance(filter, list):
    for item in filter:
      _check_filter(item)
    return
  if not isinstance(filter, dict):
    return
  for key, value in filter.items():
    if key.startswith("$") and key not in _ALLOWED_FILTER_OPERATORS:
      raise ValueError(f"Operator {key} is not allowed in a search filter.")
    _check_filter(value)


def _resolve_limits(
    limit: int | None, num_candidates: int | None, settings: MongoDbToolSettings
) -> tuple[int, int]:
  """Resolves the result limit and the candidate count for a search operation.

  Both arguments reach us from the model, so they are clamped to the range
  MongoDB accepts instead of being passed through into a pipeline the server
  would reject.
  """
  # A limit MongoDB would reject is treated as if it had not been given.
  resolved_limit = min(
      limit if limit and limit > 0 else settings.default_limit,
      settings.max_results,
      _MAX_NUM_CANDIDATES,
  )
  if num_candidates is None:
    resolved_num_candidates = max(
        resolved_limit * 10, settings.default_num_candidates
    )
  else:
    resolved_num_candidates = num_candidates
  # $vectorSearch requires numCandidates to be at least the limit, and rejects
  # anything above _MAX_NUM_CANDIDATES.
  resolved_num_candidates = min(
      max(resolved_num_candidates, resolved_limit), _MAX_NUM_CANDIDATES
  )
  return resolved_limit, resolved_num_candidates


def _resolve_weight(weight: float | None) -> float:
  """Resolves a $rankFusion combination weight.

  The weight reaches us from the model, and $rankFusion rejects a negative
  one, so it is clamped for the same reason the limits are.
  """
  if weight is None:
    return 1.0
  return max(float(weight), 0.0)


def _build_result_stages(
    embedding_field: str, output_fields: list[str] | None, score_meta: str
) -> list[dict[str, Any]]:
  """Builds the stages that shape search results.

  The raw embedding vector is excluded by default to keep results compact;
  callers can opt into exact fields via `output_fields`. The search score is
  always added under the `search_score` field.

  The score gets its own `$addFields` stage because `$project` rejects a
  computed field alongside an exclusion, which is what the default case needs.
  """
  stages: list[dict[str, Any]] = [
      {"$addFields": {_SEARCH_SCORE_ALIAS: {"$meta": score_meta}}}
  ]
  if output_fields:
    projection: dict[str, Any] = {field: 1 for field in output_fields}
    projection[_SEARCH_SCORE_ALIAS] = 1
  else:
    projection = {embedding_field: 0}
  stages.append({"$project": projection})
  return stages


def _deterministic_embed(text: str, dim: int = 768) -> list[float]:
  """Deterministic unit-norm fallback vector when live Vertex AI client is offline."""
  raw: list[float] = []
  idx = 0
  while len(raw) < dim:
    digest = hashlib.sha256(f"{text}|{idx}".encode("utf-8")).digest()
    for b in digest:
      if len(raw) >= dim:
        break
      raw.append((b / 127.5) - 1.0)
    idx += 1
  norm = math.sqrt(sum(v * v for v in raw)) or 1.0
  return [round(v / norm, 6) for v in raw]


def _cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
  if not vec_a or not vec_b:
    return 0.0
  n = min(len(vec_a), len(vec_b))
  dot = sum(float(vec_a[i]) * float(vec_b[i]) for i in range(n))
  norm_a = math.sqrt(sum(float(vec_a[i]) ** 2 for i in range(n))) or 1.0
  norm_b = math.sqrt(sum(float(vec_b[i]) ** 2 for i in range(n))) or 1.0
  return dot / (norm_a * norm_b)


def _get_field_value(doc: dict[str, Any], dotted_key: str) -> tuple[bool, Any]:
  """Resolves top-level or dotted field path inside a document."""
  cur: Any = doc
  for part in dotted_key.split("."):
    if isinstance(cur, dict) and part in cur:
      cur = cur[part]
    else:
      return False, None
  return True, cur


def _matches_mql_filter(doc: dict[str, Any], filter_spec: Any) -> bool:
  """Evaluates allowlisted MQL filter operators against an in-memory document."""
  if not filter_spec:
    return True
  if not isinstance(filter_spec, dict):
    return True

  for key, cond in filter_spec.items():
    if key == "$and":
      if not all(_matches_mql_filter(doc, sub) for sub in (cond or [])):
        return False
    elif key == "$or":
      if not any(_matches_mql_filter(doc, sub) for sub in (cond or [])):
        return False
    elif key == "$nor":
      if any(_matches_mql_filter(doc, sub) for sub in (cond or [])):
        return False
    else:
      exists, val = _get_field_value(doc, key)
      if isinstance(cond, dict) and any(k.startswith("$") for k in cond):
        for op, expected in cond.items():
          if op == "$eq" and not (exists and val == expected):
            return False
          elif op == "$ne" and (exists and val == expected):
            return False
          elif op == "$gt" and not (exists and val is not None and val > expected):
            return False
          elif op == "$gte" and not (exists and val is not None and val >= expected):
            return False
          elif op == "$lt" and not (exists and val is not None and val < expected):
            return False
          elif op == "$lte" and not (exists and val is not None and val <= expected):
            return False
          elif op == "$in":
            seq = expected if isinstance(expected, (list, tuple, set)) else []
            if not exists:
              return False
            if isinstance(val, list):
              if not any(item in seq for item in val):
                return False
            elif val not in seq:
              return False
          elif op == "$nin":
            seq = expected if isinstance(expected, (list, tuple, set)) else []
            if exists:
              if isinstance(val, list) and any(item in seq for item in val):
                return False
              if not isinstance(val, list) and val in seq:
                return False
          elif op == "$exists":
            if bool(expected) != exists:
              return False
          elif op == "$not":
            if _matches_mql_filter(doc, {key: expected}):
              return False
      else:
        if not exists:
          return False
        if isinstance(val, list) and not isinstance(cond, list):
          if cond not in val:
            return False
        elif val != cond:
          return False
  return True


def _text_match_score(doc: dict[str, Any], query_text: str, text_paths: str | list[str]) -> float:
  """Computes normalized lexical overlap score for placeholder `$search` arm."""
  q_tokens = [t for t in query_text.lower().split() if t]
  if not q_tokens:
    return 0.0
  paths = [text_paths] if isinstance(text_paths, str) else list(text_paths or [])
  corpus_parts: list[str] = []
  for p in paths:
    exists, val = _get_field_value(doc, p)
    if exists and val is not None:
      corpus_parts.append(str(val).lower())
  if not corpus_parts:
    return 0.0
  joined = " ".join(corpus_parts)
  hits = sum(1 for tok in q_tokens if tok in joined)
  if hits == 0:
    return 0.0
  exact_phrase_bonus = 0.25 if query_text.lower().strip() in joined else 0.0
  return (hits / len(q_tokens)) + exact_phrase_bonus


def _apply_projection(
    rows: list[dict[str, Any]],
    projection: dict[str, Any] | None,
    embedding_path: str,
) -> list[dict[str, Any]]:
  if not projection:
    for r in rows:
      r.pop(embedding_path, None)
    return rows
  include_keys = [k for k, v in projection.items() if v]
  exclude_keys = [k for k, v in projection.items() if not v]
  if include_keys:
    keep = set(include_keys) | {"_id", _SEARCH_SCORE_ALIAS}
    return [{k: v for k, v in r.items() if k in keep} for r in rows]
  for r in rows:
    for ek in exclude_keys:
      r.pop(ek, None)
  return rows


def _aggregate_documents(
    client: Any,  # pymongo.MongoClient or None/MONGODB_SUBSTRATE
    database_name: str,
    collection_name: str,
    pipeline: list[dict[str, Any]],
    timeout_ms: int,
) -> dict[str, Any]:
  """Runs an aggregation pipeline against live MongoDB or MONGODB_SUBSTRATE placeholder."""
  if client is not None and hasattr(client, "__getitem__"):
    cursor = client[database_name][collection_name].aggregate(
        pipeline, maxTimeMS=timeout_ms
    )
    rows = [
        {key: _json_safe(value) for key, value in document.items()}
        for document in cursor
    ]
    return {"status": "SUCCESS", "rows": rows, "mode": "MONGODB_LIVE_TRUE"}

  # Persistent placeholder fallback via MONGODB_SUBSTRATE
  substrate = client if hasattr(client, "get_collection") else MONGODB_SUBSTRATE
  col = substrate.get_collection(collection_name)
  docs = col.find()

  limit = 10
  projection: dict[str, Any] | None = None
  embedding_path = "embedding_768d"
  rank_fusion_stage: dict[str, Any] | None = None
  vector_search_stage: dict[str, Any] | None = None

  for stage in pipeline:
    if "$rankFusion" in stage:
      rank_fusion_stage = stage["$rankFusion"]
    elif "$vectorSearch" in stage:
      vector_search_stage = stage["$vectorSearch"]
      embedding_path = vector_search_stage.get("path", "embedding_768d")
      limit = int(vector_search_stage.get("limit", limit))
    elif "$limit" in stage:
      limit = int(stage["$limit"])
    elif "$project" in stage and isinstance(stage["$project"], dict):
      projection = stage["$project"]

  if rank_fusion_stage is not None:
    sub_pipes = (rank_fusion_stage.get("input") or {}).get("pipelines") or {}
    weights = ((rank_fusion_stage.get("combination") or {}).get("weights")) or {}
    w_vec = float(weights.get(_VECTOR_PIPELINE_NAME, 1.0))
    w_txt = float(weights.get(_FULL_TEXT_PIPELINE_NAME, 1.0))

    vec_arm = (sub_pipes.get(_VECTOR_PIPELINE_NAME) or [{}])[0].get("$vectorSearch", {})
    query_vector = vec_arm.get("queryVector") or []
    embedding_path = vec_arm.get("path", "embedding_768d")
    arm_limit = int(vec_arm.get("limit", limit))
    vec_filter = vec_arm.get("filter")

    txt_stages = sub_pipes.get(_FULL_TEXT_PIPELINE_NAME) or []
    query_text = ""
    text_paths: str | list[str] = ""
    txt_filter: Any = None
    for ts in txt_stages:
      if "$search" in ts:
        t_cfg = (ts["$search"] or {}).get("text") or {}
        query_text = str(t_cfg.get("query", ""))
        text_paths = t_cfg.get("path", "")
      elif "$match" in ts:
        txt_filter = ts["$match"]

    vec_candidates: list[tuple[int, float]] = []
    txt_candidates: list[tuple[int, float]] = []
    safe_docs = [{key: _json_safe(value) for key, value in doc.items()} for doc in docs]

    for idx, row in enumerate(safe_docs):
      if _matches_mql_filter(row, vec_filter):
        dvec = row.get(embedding_path)
        if isinstance(dvec, list) and query_vector:
          vec_candidates.append((idx, _cosine_similarity(query_vector, dvec)))
      if _matches_mql_filter(row, txt_filter):
        tscore = _text_match_score(row, query_text, text_paths)
        if tscore > 0.0:
          txt_candidates.append((idx, tscore))

    vec_candidates.sort(key=lambda x: x[1], reverse=True)
    txt_candidates.sort(key=lambda x: x[1], reverse=True)
    vec_ranked = vec_candidates[:arm_limit]
    txt_ranked = txt_candidates[:arm_limit]

    k_rrf = 60.0
    fused_scores: dict[int, float] = {}
    for rank_i, (doc_idx, _) in enumerate(vec_ranked, start=1):
      fused_scores[doc_idx] = fused_scores.get(doc_idx, 0.0) + (w_vec / (k_rrf + rank_i))
    for rank_i, (doc_idx, _) in enumerate(txt_ranked, start=1):
      fused_scores[doc_idx] = fused_scores.get(doc_idx, 0.0) + (w_txt / (k_rrf + rank_i))

    ordered_indices = sorted(fused_scores.keys(), key=lambda i: fused_scores[i], reverse=True)[:limit]
    out_rows: list[dict[str, Any]] = []
    for doc_idx in ordered_indices:
      r_copy = dict(safe_docs[doc_idx])
      r_copy[_SEARCH_SCORE_ALIAS] = round(fused_scores[doc_idx], 6)
      out_rows.append(r_copy)
    return {
        "status": "SUCCESS",
        "rows": _apply_projection(out_rows, projection, embedding_path),
        "mode": "PERSISTENT_PLACEHOLDER_UNTIL_MONGODB_TRUE",
    }

  query_vector = (vector_search_stage or {}).get("queryVector") or []
  vs_filter = (vector_search_stage or {}).get("filter")
  scored_rows: list[dict[str, Any]] = []
  for doc in docs:
    row = {key: _json_safe(value) for key, value in doc.items()}
    if not _matches_mql_filter(row, vs_filter):
      continue
    doc_vec = row.get(embedding_path)
    if isinstance(doc_vec, list) and query_vector:
      score = _cosine_similarity(query_vector, doc_vec)
    else:
      score = 0.0
    row[_SEARCH_SCORE_ALIAS] = round(float(score), 6)
    scored_rows.append(row)

  scored_rows.sort(key=lambda r: r.get(_SEARCH_SCORE_ALIAS, 0.0), reverse=True)
  return {
      "status": "SUCCESS",
      "rows": _apply_projection(scored_rows[:limit], projection, embedding_path),
      "mode": "PERSISTENT_PLACEHOLDER_UNTIL_MONGODB_TRUE",
  }


def _embed_query_sync_with_provenance(
    query: str,
    dim: int = 768,
    embedder: Any = None,
) -> tuple[list[float], dict[str, Any]]:
  """
  Routes query embedding through `EmbeddingService` (`gemini-embedding-2`) first.
  Whenever the live model is unavailable or offline, falls back to `_deterministic_embed`
  LOUDLY with explicit `embedding_degraded=True` and `fallback_reason`.
  """
  reason: str = "EMBEDDING_SERVICE_UNAVAILABLE"
  try:
    from memory.embedding_service import (  # pylint: disable=import-outside-toplevel
        EmbeddingUnavailable,
        get_default_embedding_service,
    )

    service = embedder if embedder is not None else get_default_embedding_service()
    if getattr(getattr(service, "space", None), "dim", dim) == dim:
      res = service.embed_query(query)
      if res and getattr(res, "vector", None):
        return (
            [float(v) for v in res.vector],
            {
                "embedding_degraded": False,
                "embedding_source": "EMBEDDING_SERVICE_LIVE",
                "embedding_space": getattr(getattr(res, "space", None), "id", f"gemini-embedding-2|{dim}"),
                "fallback_reason": None,
            },
        )
      reason = "EMBEDDING_SERVICE_EMPTY_VECTOR"
    else:
      reason = f"EMBEDDING_SERVICE_DIM_MISMATCH:{getattr(getattr(service, 'space', None), 'dim', None)}!={dim}"
  except Exception as exc:  # noqa: BLE001
    code = getattr(exc, "code", None)
    reason = f"EMBEDDING_UNAVAILABLE:{code}" if code else f"EMBEDDING_ERROR:{type(exc).__name__}"

  return (
      _deterministic_embed(query, dim=dim),
      {
          "embedding_degraded": True,
          "embedding_source": "DETERMINISTIC_SHA256_FALLBACK",
          "embedding_space": f"deterministic-sha256|{dim}",
          "fallback_reason": reason,
      },
  )


async def _embed_query_with_provenance(
    query: str,
    model_name: str,
    output_dimensionality: int | None = None,
    genai_client: Client | None = None,
    embedder: Any = None,
) -> tuple[list[float], dict[str, Any]]:
  """
  Async query embedder prioritizing Integra's `EmbeddingService` (when `genai_client` is None)
  or explicit `genai_client`, surfacing loud `embedding_degraded` provenance on offline fallback.
  """
  dim = output_dimensionality or 768
  if genai_client is None:
    return await asyncio.to_thread(
        _embed_query_sync_with_provenance, query, dim, embedder
    )

  if genai_types is None:
    return (
        _deterministic_embed(query, dim=dim),
        {
            "embedding_degraded": True,
            "embedding_source": "DETERMINISTIC_SHA256_FALLBACK",
            "embedding_space": f"deterministic-sha256|{dim}",
            "fallback_reason": "GENAI_TYPES_UNAVAILABLE",
        },
    )

  try:
    config = genai_types.EmbedContentConfig()
    if output_dimensionality:
      config.output_dimensionality = output_dimensionality
    contents: list[Any] = [query]
    response = await genai_client.aio.models.embed_content(
        model=model_name,
        contents=contents,
        config=config,
    )
    values = response.embeddings[0].values if response.embeddings else None
    if values:
      return (
          [float(v) for v in values],
          {
              "embedding_degraded": False,
              "embedding_source": "GENAI_CLIENT_LIVE",
              "embedding_space": f"{model_name}|{len(values)}",
              "fallback_reason": None,
          },
      )
    fallback_reason = "GENAI_CLIENT_EMPTY_EMBEDDING"
  except Exception as exc:  # noqa: BLE001
    fallback_reason = f"GENAI_CLIENT_ERROR:{type(exc).__name__}"

  return (
      _deterministic_embed(query, dim=dim),
      {
          "embedding_degraded": True,
          "embedding_source": "DETERMINISTIC_SHA256_FALLBACK",
          "embedding_space": f"deterministic-sha256|{dim}",
          "fallback_reason": fallback_reason,
      },
  )


async def _embed_query(
    query: str,
    model_name: str,
    output_dimensionality: int | None = None,
    genai_client: Client | None = None,
    embedder: Any = None,
) -> list[float]:
  """Backward-compatible vector accessor delegating to `_embed_query_with_provenance`."""
  vec, _ = await _embed_query_with_provenance(
      query=query,
      model_name=model_name,
      output_dimensionality=output_dimensionality,
      genai_client=genai_client,
      embedder=embedder,
  )
  return vec


async def vector_search(
    collection_name: str,
    query: str,
    client: Any,  # pymongo.MongoClient; kept as Any so pymongo stays optional.
    database_name: str,
    settings: MongoDbToolSettings,
    # google.genai.Client; kept as Any because the tool declaration resolves
    # annotations at run time and Client is only imported lazily.
    genai_client: Any = None,
    filter: dict[str, Any] | None = None,
    limit: int | None = None,
    num_candidates: int | None = None,
    index_name: str | None = None,
    embedding_field: str | None = None,
    output_fields: list[str] | None = None,
    embedder: Any = None,
) -> dict[str, Any]:
  """Runs an Atlas Vector Search query against a MongoDB collection.

  Finds documents whose embedding is most similar to the query text using the
  `$vectorSearch` aggregation stage. Requires a vector search index on the
  collection, and a deployment that supports `$vectorSearch` (MongoDB Atlas
  6.0.11+/7.0.2+, or self-managed MongoDB 8.2+).

  Args:
      collection_name (str): The name of the collection to search.
      query (str): The search query text to find similar documents for.
      filter (dict): An optional MongoDB query filter to pre-filter documents
        before searching, e.g. {"category": "kitchen"}. Only fields indexed as
        filter fields in the vector search index can be used, and only the
        operators $eq, $ne, $gt, $gte, $lt, $lte, $in, $nin, $exists, $and,
        $or, $not and $nor are accepted.
      limit (int): The maximum number of documents to return. Capped by the
        toolset settings.
      num_candidates (int): The number of nearest neighbors to consider during
        the search. Higher values improve recall at the cost of latency.
      index_name (str): The name of the vector search index to query. Defaults
        to the toolset settings.
      embedding_field (str): The document field that stores the embedding
        vectors. Defaults to the toolset settings.
      output_fields (list[str]): The document fields to return in the results.
        By default all fields except the embedding vector are returned. The
        `_id` and the `search_score` are always included.

  Returns:
      dict: A dictionary with the search results.
        On success: {"status": "SUCCESS", "rows": [...]}, where each row is a
        matching document with a "search_score" field.
        On error: {"status": "ERROR", "error_details": "..."}.

  Examples:
      Find the two products most similar to a query, restricted to
      a category:
        >>> await vector_search(
        ...   collection_name="products",
        ...   query="cordless vacuum cleaner",
        ...   filter={"category": "kitchen"},
        ...   limit=2,
        ... )
        {
          "status": "SUCCESS",
          "rows": [
            {"_id": "...", "name": "Robot Vacuum", "search_score": 0.93},
            {"_id": "...", "name": "Steam Mop", "search_score": 0.88},
          ],
        }
  """
  try:
    _check_filter(filter)
    query_embedding, embed_prov = await _embed_query_with_provenance(
        query=query,
        model_name=settings.vertex_ai_embedding_model_name,
        output_dimensionality=(
            settings.vertex_ai_embedding_output_dimensionality
        ),
        genai_client=genai_client,
        embedder=embedder,
    )
    resolved_index_name = index_name or settings.default_vector_index_name
    resolved_embedding_field = (
        embedding_field or settings.default_embedding_field
    )
    resolved_limit, resolved_num_candidates = _resolve_limits(
        limit, num_candidates, settings
    )

    vector_search_stage: dict[str, Any] = {
        "index": resolved_index_name,
        "path": resolved_embedding_field,
        "queryVector": query_embedding,
        "numCandidates": resolved_num_candidates,
        "limit": resolved_limit,
    }
    if filter:
      vector_search_stage["filter"] = filter

    pipeline: list[dict[str, Any]] = [
        {"$vectorSearch": vector_search_stage},
        *_build_result_stages(
            resolved_embedding_field, output_fields, "vectorSearchScore"
        ),
    ]

    result = await asyncio.to_thread(
        _aggregate_documents,
        client,
        database_name,
        collection_name,
        pipeline,
        settings.timeout_ms,
    )
    result.update(embed_prov)
    return result
  except Exception as ex:
    logger.exception("MongoDB vector search failed")
    return {
        "status": "ERROR",
        "error_details": str(ex),
    }


async def hybrid_search(
    collection_name: str,
    query: str,
    text_search_field: str,
    client: Any,  # pymongo.MongoClient; kept as Any so pymongo stays optional.
    database_name: str,
    settings: MongoDbToolSettings,
    # google.genai.Client; kept as Any because the tool declaration resolves
    # annotations at run time and Client is only imported lazily.
    genai_client: Any = None,
    filter: dict[str, Any] | None = None,
    limit: int | None = None,
    num_candidates: int | None = None,
    vector_index_name: str | None = None,
    search_index_name: str | None = None,
    embedding_field: str | None = None,
    vector_weight: float | None = None,
    text_weight: float | None = None,
    output_fields: list[str] | None = None,
    embedder: Any = None,
) -> dict[str, Any]:
  """Runs a hybrid (full-text + vector) search against a MongoDB collection.

  Combines full-text search and vector search with reciprocal rank fusion
  using the `$rankFusion` aggregation stage, so documents matching either the
  text query or the embedding similarity are ranked together. Requires a
  full-text search index and a vector search index on the collection, and a
  deployment that supports both `$search`/`$vectorSearch` and `$rankFusion`
  (MongoDB Atlas 8.0+).

  Args:
      collection_name (str): The name of the collection to search.
      query (str): The text query for full-text search and vector search.
      text_search_field (str): The document field to run the full-text search
        against.
      filter (dict): An optional MongoDB query filter to filter documents,
        e.g. {"category": "kitchen"}. In vector search, only fields indexed as
        filter fields in the vector search index can be used. Both arms accept
        only the operators $eq, $ne, $gt, $gte, $lt, $lte, $in, $nin, $exists,
        $and, $or, $not and $nor.
      limit (int): The maximum number of documents to return. Capped by the
        toolset settings.
      num_candidates (int): The number of nearest neighbors to consider during
        the vector search. Higher values improve recall at the cost of
        latency.
      vector_index_name (str): The name of the vector search index to query.
        Defaults to the toolset settings.
      search_index_name (str): The name of the full-text search index to
        query. Defaults to the toolset settings.
      embedding_field (str): The document field that stores the embedding
        vectors. Defaults to the toolset settings.
      vector_weight (float): The weight of the vector search ranking in the
        fused score. Defaults to 1.0. Must not be negative.
      text_weight (float): The weight of the full-text search ranking in the
        fused score. Defaults to 1.0. Must not be negative.
      output_fields (list[str]): The document fields to return in the results.
        By default all fields except the embedding vector are returned. The
        `_id` and the `search_score` are always included.

  Returns:
      dict: A dictionary with the search results.
        On success: {"status": "SUCCESS", "rows": [...]}, where each row is a
        matching document with a "search_score" field holding the fused
        reciprocal rank fusion score.
        On error: {"status": "ERROR", "error_details": "..."}.

  Examples:
      Find products relevant to "cordless vacuum for pet hair", weighing
      vector matches twice as much as text matches:
        >>> await hybrid_search(
        ...   collection_name="products",
        ...   query="cordless vacuum for pet hair",
        ...   text_search_field="description",
        ...   vector_weight=2.0,
        ...   limit=3,
        ... )
        {
          "status": "SUCCESS",
          "rows": [
            {"_id": "...", "name": "Pet Hair Vacuum", "search_score": 0.032},
            ...
          ],
        }
  """
  try:
    _check_filter(filter)
    query_embedding, embed_prov = await _embed_query_with_provenance(
        query=query,
        model_name=settings.vertex_ai_embedding_model_name,
        output_dimensionality=(
            settings.vertex_ai_embedding_output_dimensionality
        ),
        genai_client=genai_client,
        embedder=embedder,
    )
    resolved_vector_index_name = (
        vector_index_name or settings.default_vector_index_name
    )
    resolved_search_index_name = (
        search_index_name or settings.default_search_index_name
    )
    resolved_embedding_field = (
        embedding_field or settings.default_embedding_field
    )
    resolved_limit, resolved_num_candidates = _resolve_limits(
        limit, num_candidates, settings
    )
    # Each arm feeds $rankFusion a ranked list this long, and both arms use the
    # same length so neither is favored by depth alone. It stays above the
    # final limit, because a document the fusion should promote has to be in
    # the arm's list to be promoted, and below numCandidates, which is the
    # $vectorSearch ceiling on how much the ANN search actually looked at.
    arm_limit = min(
        resolved_limit * _RANK_FUSION_ARM_OVERSAMPLE, resolved_num_candidates
    )

    vector_search_stage: dict[str, Any] = {
        "index": resolved_vector_index_name,
        "path": resolved_embedding_field,
        "queryVector": query_embedding,
        "numCandidates": resolved_num_candidates,
        "limit": arm_limit,
    }
    if filter:
      vector_search_stage["filter"] = filter

    full_text_pipeline: list[dict[str, Any]] = [
        {
            "$search": {
                "index": resolved_search_index_name,
                "text": {
                    "query": query,
                    "path": text_search_field,
                },
            }
        },
    ]
    if filter:
      full_text_pipeline.append({"$match": filter})
    full_text_pipeline.append({"$limit": arm_limit})

    pipeline: list[dict[str, Any]] = [
        {
            "$rankFusion": {
                "input": {
                    "pipelines": {
                        _VECTOR_PIPELINE_NAME: [
                            {"$vectorSearch": vector_search_stage}
                        ],
                        _FULL_TEXT_PIPELINE_NAME: full_text_pipeline,
                    }
                },
                "combination": {
                    "weights": {
                        _VECTOR_PIPELINE_NAME: _resolve_weight(vector_weight),
                        _FULL_TEXT_PIPELINE_NAME: _resolve_weight(text_weight),
                    }
                },
                "scoreDetails": False,
            }
        },
        {"$limit": resolved_limit},
        *_build_result_stages(resolved_embedding_field, output_fields, "score"),
    ]

    result = await asyncio.to_thread(
        _aggregate_documents,
        client,
        database_name,
        collection_name,
        pipeline,
        settings.timeout_ms,
    )
    result.update(embed_prov)
    return result
  except Exception as ex:
    logger.exception("MongoDB hybrid search failed")
    return {
        "status": "ERROR",
        "error_details": str(ex),
    }


def search_mongodb_substrate_sync(
    collection_name: str,
    query: str,
    limit: int = 10,
    settings: MongoDbToolSettings | None = None,
    embedder: Any = None,
    filter: dict[str, Any] | None = None,
    client: Any = None,
) -> dict[str, Any]:
  """
  Synchronous bridge for RodinSupervisor and PhoenixForge to query MONGODB_SUBSTRATE.
  Routes through `EmbeddingService` first and reports loud `embedding_degraded` provenance
  whenever offline deterministic fallback is used.
  """
  cfg = settings or DEFAULT_MONGODB_TOOL_SETTINGS
  if filter is not None:
    _check_filter(filter)
  dim = cfg.vertex_ai_embedding_output_dimensionality or 768
  query_vec, embed_prov = _embed_query_sync_with_provenance(
      query=query, dim=dim, embedder=embedder
  )
  vs_stage: dict[str, Any] = {
      "index": cfg.default_vector_index_name,
      "path": cfg.default_embedding_field,
      "queryVector": query_vec,
      "numCandidates": max(limit * 10, cfg.default_num_candidates),
      "limit": limit,
  }
  if filter:
    vs_stage["filter"] = filter
  pipeline: list[dict[str, Any]] = [{"$vectorSearch": vs_stage}]
  result = _aggregate_documents(
      client=client if client is not None else MONGODB_SUBSTRATE,
      database_name=cfg.database_name,
      collection_name=collection_name,
      pipeline=pipeline,
      timeout_ms=cfg.timeout_ms,
  )
  result.update(embed_prov)
  return result