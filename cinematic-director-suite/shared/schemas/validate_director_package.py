#!/usr/bin/env python3
"""Validate Director Package structure, ownership, lock integrity, and call order."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


REQUIRED_TOP_LEVEL = (
    "schema_version", "package_id", "revision", "project", "scene", "shot",
    "director_intent", "narrative_function", "success_evidence", "constraints",
    "assets", "composition", "shot_grammar", "rhythm", "lighting",
    "spatial_continuity", "blocking", "character_state", "performance_core",
    "dialogue", "voice_core", "platform_constraints", "output_target",
    "adapter_output", "conflicts", "module_results", "change_log", "quality_status", "trace",
)
CONSTRAINT_STATES = ("locked", "variable", "derived", "forbidden")
STAGE_VALUES = {"PENDING", "READY", "N/A", "CONFLICT"}
QUALITY_VALUES = {"PASS", "FAIL", "N/A", "PENDING"}
QUALITY_KEYS = (
    "routing", "intent", "lock_integrity", "ownership", "composition",
    "performance", "dialogue", "rhythm", "continuity", "adapter_fidelity",
    "circular_dependency", "prompt_pollution",
)
MODULE_ORDER = (
    "cinematic-director",
    "cinematic-composition-director",
    "emotion-to-performance",
    "dialogue-emotion-director",
    "jimeng-seedance-director",
)
UPSTREAM_PRESERVED_FIELDS = (
    "director_intent", "narrative_function", "success_evidence", "constraints",
    "assets", "composition", "shot_grammar", "rhythm", "lighting",
    "spatial_continuity", "blocking", "dialogue",
)
KNOWN_CONFLICT_CODES = {
    "DIRECTOR_CONFLICT", "PERFORMANCE_CONFLICT", "VOICE_TIMING_CONFLICT",
    "ADAPTER_CONFLICT", "PLATFORM_LIMITATION", "OWNERSHIP_CONFLICT",
    "LOCK_CONFLICT", "ROUTING_CONFLICT",
}


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _path_allowed(path: str, prefixes: list[str]) -> bool:
    return any(path == prefix or path.startswith(prefix + ".") for prefix in prefixes)


def _path_hits_lock(path: str, locked_path: str) -> bool:
    return (
        path == locked_path
        or path.startswith(locked_path + ".")
        or locked_path.startswith(path + ".")
    )


def validate_package(
    package: Any,
    previous: Any | None = None,
    ownership: dict[str, Any] | None = None,
) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(package, dict):
        return ["Director Package must be a JSON object"], warnings

    for key in REQUIRED_TOP_LEVEL:
        if key not in package:
            errors.append(f"missing top-level field: {key}")
    if package.get("schema_version") != "1.0.0":
        errors.append("schema_version must be 1.0.0")
    if not isinstance(package.get("revision"), int) or package.get("revision", -1) < 0:
        errors.append("revision must be a non-negative integer")

    intent = _mapping(package.get("director_intent"))
    for key in ("primary_goal", "narrative_function"):
        if not str(intent.get(key, "")).strip():
            errors.append(f"director_intent.{key} is required")
    if package.get("narrative_function") != intent.get("narrative_function"):
        errors.append("narrative_function must mirror director_intent.narrative_function")
    evidence = package.get("success_evidence")
    if not isinstance(evidence, list) or not evidence:
        errors.append("success_evidence must be a non-empty list")

    constraints = _mapping(package.get("constraints"))
    field_states: dict[str, str] = {}
    for state in CONSTRAINT_STATES:
        values = constraints.get(state)
        if not isinstance(values, dict):
            errors.append(f"constraints.{state} must be an object")
            continue
        for field, value in values.items():
            if field in field_states:
                errors.append(
                    f"constraint field appears in multiple states: {field} "
                    f"({field_states[field]}, {state})"
                )
            field_states[field] = state
            if state == "derived":
                rule = _mapping(value)
                missing = [name for name in ("source", "consequence", "limit") if not rule.get(name)]
                if missing:
                    errors.append(f"derived field {field} missing: {', '.join(missing)}")

    character_state = _mapping(package.get("character_state"))
    for key in ("spatial", "performance"):
        if not isinstance(character_state.get(key), dict):
            errors.append(f"character_state.{key} must be an object")

    for stage in ("performance_core", "voice_core"):
        status = _mapping(package.get(stage)).get("status")
        if status not in STAGE_VALUES:
            errors.append(f"{stage}.status must be one of {sorted(STAGE_VALUES)}")
    if "adapter_output" in package:
        status = _mapping(package.get("adapter_output")).get("status")
        if status not in STAGE_VALUES:
            errors.append(f"adapter_output.status must be one of {sorted(STAGE_VALUES)}")

    conflicts = package.get("conflicts")
    if not isinstance(conflicts, list):
        errors.append("conflicts must be an array")
        conflicts = []
    unresolved = False
    for index, conflict in enumerate(conflicts, start=1):
        item = _mapping(conflict)
        for key in ("code", "source_module", "field", "status", "resolution_owner"):
            if not item.get(key):
                errors.append(f"conflict {index}.{key} is required")
        if item.get("code") and item.get("code") not in KNOWN_CONFLICT_CODES:
            errors.append(f"conflict {index} has unknown code: {item.get('code')}")
        if item.get("status") == "UNRESOLVED":
            unresolved = True

    trace = _mapping(package.get("trace"))
    mode = trace.get("mode")
    visited = trace.get("visited_modules")
    depth = trace.get("call_depth")
    if mode not in {"SUITE", "STANDALONE"}:
        errors.append("trace.mode must be SUITE or STANDALONE")
    if not isinstance(visited, list):
        errors.append("trace.visited_modules must be an array")
        visited = []
    if len(visited) != len(set(visited)):
        errors.append("circular dependency or module re-entry detected")
    unknown_modules = [module for module in visited if module not in MODULE_ORDER]
    if unknown_modules:
        errors.append("trace contains unknown modules: " + ", ".join(unknown_modules))
    order_indexes = [MODULE_ORDER.index(module) for module in visited if module in MODULE_ORDER]
    if order_indexes != sorted(order_indexes):
        errors.append("module call order violates the acyclic suite graph")
    if mode == "SUITE" and visited and visited[0] != "cinematic-director":
        errors.append("Suite trace must start with cinematic-director")
    if mode == "STANDALONE" and len(visited) > 1:
        errors.append("Standalone trace may contain only one professional module")
    if not isinstance(depth, int) or depth < 0 or depth > 5:
        errors.append("trace.call_depth must be an integer from 0 to 5")
    elif depth != len(visited):
        errors.append("trace.call_depth must equal visited_modules length")

    stage_modules = {
        "performance_core": "emotion-to-performance",
        "voice_core": "dialogue-emotion-director",
        "adapter_output": "jimeng-seedance-director",
    }
    for stage, module in stage_modules.items():
        status = _mapping(package.get(stage)).get("status")
        if status in {"READY", "CONFLICT"} and module not in visited:
            errors.append(f"{stage}={status} without visiting {module}")
        if module in visited and status in {"PENDING", "N/A"}:
            errors.append(f"visited {module} but {stage}={status}")

    if ownership is None:
        ownership_path = Path(__file__).resolve().parents[1] / "contracts" / "ownership-matrix.json"
        ownership = _read(ownership_path)
    allowed_by_module = _mapping(ownership.get("module_write_prefixes"))
    change_log = package.get("change_log", [])
    if not isinstance(change_log, list):
        errors.append("change_log must be an array")
        change_log = []
    locked_paths = set(_mapping(constraints.get("locked")))
    for index, entry in enumerate(change_log, start=1):
        item = _mapping(entry)
        module = item.get("module")
        paths = item.get("paths")
        if module not in allowed_by_module:
            errors.append(f"change_log {index} has unknown module: {module}")
            continue
        if module not in visited:
            errors.append(f"change_log {index} names unvisited module: {module}")
        if not isinstance(paths, list):
            errors.append(f"change_log {index}.paths must be an array")
            continue
        prefixes = allowed_by_module[module]
        for path in paths:
            if not isinstance(path, str) or not _path_allowed(path, prefixes):
                errors.append(f"ownership violation: {module} cannot modify {path}")
            for locked_path in locked_paths:
                if _path_hits_lock(path, locked_path):
                    errors.append(f"lock violation: {module} changed locked field {locked_path}")

    if isinstance(previous, dict):
        previous_locked = _mapping(_mapping(previous.get("constraints")).get("locked"))
        current_locked = _mapping(constraints.get("locked"))
        if previous_locked != current_locked:
            errors.append("LOCK INTEGRITY failure: constraints.locked changed between revisions")
        if package.get("revision", 0) <= previous.get("revision", -1):
            errors.append("revision must increase when validating against a previous package")
        for field in UPSTREAM_PRESERVED_FIELDS:
            if previous.get(field) != package.get(field):
                errors.append(f"upstream fidelity failure: {field} changed between revisions")
        for field in ("performance_core", "voice_core"):
            previous_stage = _mapping(previous.get(field))
            if previous_stage.get("status") == "READY" and previous_stage != _mapping(package.get(field)):
                errors.append(f"upstream fidelity failure: READY {field} changed between revisions")

    quality = _mapping(package.get("quality_status"))
    for key in QUALITY_KEYS:
        value = quality.get(key)
        status = value.get("status") if isinstance(value, dict) else value
        if status not in QUALITY_VALUES:
            errors.append(f"quality_status.{key} must be PASS, FAIL, N/A, or PENDING")
    system_status = quality.get("system_status")
    if system_status not in {"PASS", "FAIL", "PENDING"}:
        errors.append("quality_status.system_status must be PASS, FAIL, or PENDING")
    if system_status == "PASS":
        if unresolved:
            errors.append("system PASS is invalid while conflicts remain UNRESOLVED")
        for key in QUALITY_KEYS:
            value = quality.get(key)
            status = value.get("status") if isinstance(value, dict) else value
            if status in {"FAIL", "PENDING"}:
                errors.append(f"system PASS is invalid while {key}={status}")
        for stage in stage_modules:
            status = _mapping(package.get(stage)).get("status")
            if status == "PENDING":
                errors.append(f"system PASS is invalid while {stage}=PENDING")
        target_type = _mapping(package.get("output_target")).get("type")
        if target_type == "SEEDANCE_PROMPT":
            if "jimeng-seedance-director" not in visited:
                errors.append("SEEDANCE_PROMPT system PASS requires adapter visit")
            if _mapping(package.get("adapter_output")).get("status") != "READY":
                errors.append("SEEDANCE_PROMPT system PASS requires READY adapter_output")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", help="Director Package JSON file")
    parser.add_argument("--previous", help="Previous revision for lock-integrity comparison")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable result")
    args = parser.parse_args()
    try:
        package = _read(Path(args.source))
        previous = _read(Path(args.previous)) if args.previous else None
        errors, warnings = validate_package(package, previous=previous)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        return 2
    result = "PASS" if not errors else "FAIL"
    if args.json:
        print(json.dumps({"result": result, "errors": errors, "warnings": warnings}, ensure_ascii=False))
    else:
        for warning in warnings:
            print(f"WARNING: {warning}")
        for error in errors:
            print(f"ERROR: {error}")
        print(f"result={result}")
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
