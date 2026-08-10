#!/usr/bin/env python3
"""Validate the public, structured Movie Director Skill v2 Director Core artifact."""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path
from typing import Any


PIPELINE_KEYS = (
    "intent",
    "constraints",
    "composition_plan",
    "shots",
    "rhythm_plan",
    "continuity",
    "quality_gate",
    "output",
)
CONSTRAINT_STATES = ("locked", "variable", "derived", "forbidden")
QUALITY_KEYS = (
    "intent_fidelity",
    "lock_integrity",
    "composition_integrity",
    "spatial_continuity",
    "scale_logic",
    "camera_logic",
    "light_logic",
    "rhythm",
    "prompt_pollution",
    "output_fidelity",
    "performance_readability",
)
QUALITY_VALUES = {"PASS", "FAIL", "N/A"}
OUTPUT_OPERATIONS = {"PLAN", "GENERATE", "EDIT", "RECOMPOSE", "VIDEO_ADAPT"}
EDIT_RECOMPOSE_FIELDS = {
    "camera_position",
    "camera_height",
    "camera_angle",
    "camera_direction",
    "lens",
    "fov",
    "shot_size",
    "environment_geometry",
}
PERFORMANCE_VISIBILITY_KEYS = (
    "dramatic_action",
    "beat_trigger",
    "required_visible_change",
    "visibility_channel",
    "reaction_priority",
    "continuity_residue",
)
NON_STATIC_CAMERA_RE = re.compile(
    r"push|pull|pan|tilt|track|follow|orbit|dolly|crane|推进|后拉|摇摄|俯仰|跟拍|环绕|升降",
    re.IGNORECASE,
)
STATIC_CAMERA_RE = re.compile(r"static|locked[- ]?off|fixed|固定|不动", re.IGNORECASE)


def _mapping(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)) and math.isfinite(float(value)):
        return float(value)
    return None


def validate_core(core: Any) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    if not isinstance(core, dict):
        return ["Director Core must be a JSON object"], warnings

    for key in PIPELINE_KEYS:
        if key not in core:
            errors.append(f"missing pipeline module: {key}")

    intent = _mapping(core.get("intent"))
    if not str(intent.get("primary_goal", "")).strip():
        errors.append("intent.primary_goal is required")
    success_evidence = intent.get("success_evidence")
    if not isinstance(success_evidence, list) or not success_evidence:
        errors.append("intent.success_evidence must be a non-empty list")

    constraints = _mapping(core.get("constraints"))
    field_states: dict[str, str] = {}
    for state in CONSTRAINT_STATES:
        fields = constraints.get(state)
        if not isinstance(fields, dict):
            errors.append(f"constraints.{state} must be an object")
            continue
        for field, value in fields.items():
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
                    errors.append(
                        f"derived field {field} missing: {', '.join(missing)}"
                    )

    composition = _mapping(core.get("composition_plan"))
    required_composition = (
        "narrative_purpose",
        "subject_hierarchy",
        "spatial_relationship",
        "camera_position",
        "lens_perspective",
        "light_relationship",
    )
    for key in required_composition:
        if not composition.get(key):
            errors.append(f"composition_plan.{key} is required")

    performance_visibility = _mapping(core.get("performance_visibility"))
    if performance_visibility:
        for key in PERFORMANCE_VISIBILITY_KEYS:
            if not str(performance_visibility.get(key, "")).strip():
                errors.append(f"performance_visibility.{key} is required")

    shots = core.get("shots")
    if not isinstance(shots, list) or not shots:
        errors.append("shots must be a non-empty list")
        shots = []
    locked_camera_motion = str(_mapping(constraints.get("locked")).get("camera_motion", ""))
    for index, shot in enumerate(shots, start=1):
        if not isinstance(shot, dict):
            errors.append(f"shot {index} must be an object")
            continue
        for key in ("narrative_function", "shot_size", "camera_position", "camera_motion"):
            if not str(shot.get(key, "")).strip():
                errors.append(f"shot {index}.{key} is required")
        motion = str(shot.get("camera_motion", ""))
        if STATIC_CAMERA_RE.search(motion) and NON_STATIC_CAMERA_RE.search(motion):
            errors.append(f"shot {index} has conflicting camera motion: {motion}")
        if STATIC_CAMERA_RE.search(locked_camera_motion) and NON_STATIC_CAMERA_RE.search(motion):
            errors.append(
                f"shot {index} violates locked camera_motion={locked_camera_motion}: {motion}"
            )

    rhythm = _mapping(core.get("rhythm_plan"))
    duration = _number(rhythm.get("duration"))
    beats = rhythm.get("beats")
    if duration is not None and 5 <= duration <= 15 and not isinstance(beats, list):
        errors.append("5–15 second shots require rhythm_plan.beats")
    if isinstance(beats, list) and beats:
        previous_end = 0.0
        for index, beat in enumerate(beats, start=1):
            if not isinstance(beat, dict):
                errors.append(f"rhythm beat {index} must be an object")
                continue
            start = _number(beat.get("start"))
            end = _number(beat.get("end"))
            if start is None or end is None or end <= start:
                errors.append(f"rhythm beat {index} has invalid time range")
                continue
            if abs(start - previous_end) > 1e-6:
                errors.append(
                    f"rhythm beat {index} is not contiguous: expected {previous_end:g}, got {start:g}"
                )
            previous_end = end
            change_signals = beat.get("change_signals", [])
            intentional_hold = bool(beat.get("intentional_hold"))
            if not change_signals and not intentional_hold:
                errors.append(f"rhythm beat {index} is a visual stall")
        if duration is not None and abs(previous_end - duration) > 1e-6:
            errors.append(
                f"rhythm beats end at {previous_end:g}s, expected duration {duration:g}s"
            )
    elif duration is not None and duration > 0:
        warnings.append("rhythm_plan has duration but no beats")

    quality = _mapping(core.get("quality_gate"))
    for key in QUALITY_KEYS:
        value = quality.get(key)
        status = value.get("status") if isinstance(value, dict) else value
        if status not in QUALITY_VALUES:
            errors.append(f"quality_gate.{key} must be PASS, FAIL, or N/A")
    if any(
        (value.get("status") if isinstance(value, dict) else value) == "FAIL"
        for value in quality.values()
    ):
        errors.append("quality gate contains FAIL")

    output = _mapping(core.get("output"))
    if not str(output.get("adapter", "")).strip():
        errors.append("output.adapter is required")
    operation = str(output.get("operation", "")).strip().upper()
    if operation not in OUTPUT_OPERATIONS:
        errors.append(
            "output.operation must be PLAN, GENERATE, EDIT, RECOMPOSE, or VIDEO_ADAPT"
        )
    if operation == "EDIT":
        variable_fields = set(_mapping(constraints.get("variable")))
        recompose_changes = sorted(variable_fields & EDIT_RECOMPOSE_FIELDS)
        if recompose_changes:
            errors.append(
                "EDIT cannot change recomposition fields: " + ", ".join(recompose_changes)
            )
    for key in ("artistic_core", "execution_variables", "non_negotiable_results"):
        if not isinstance(output.get(key), list):
            errors.append(f"output.{key} must be a list")

    return errors, warnings


def read_json(source: str) -> Any:
    if source == "-":
        return json.load(sys.stdin)
    return json.loads(Path(source).read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", help="Director Core JSON file, or - for stdin")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable results")
    args = parser.parse_args()

    try:
        core = read_json(args.source)
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        return 2

    errors, warnings = validate_core(core)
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
