from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
from typing import Any


PLUGIN_ROOT = Path(__file__).resolve().parents[2]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


ROUTER = _load("suite_router", PLUGIN_ROOT / "shared" / "contracts" / "route_request.py")
VALIDATOR = _load(
    "suite_package_validator",
    PLUGIN_ROOT / "shared" / "schemas" / "validate_director_package.py",
)


def quality(status: str = "PENDING") -> dict[str, Any]:
    result = {key: {"status": status, "evidence": "test harness"} for key in VALIDATOR.QUALITY_KEYS}
    result["system_status"] = status
    return result


def base_package() -> dict[str, Any]:
    return {
        "schema_version": "1.0.0",
        "package_id": "test-package",
        "revision": 0,
        "project": {"id": "project-1", "title": "Contract Test"},
        "scene": {"id": "scene-1", "context": "film scene"},
        "shot": {"id": "shot-1", "duration_seconds": 8.0},
        "director_intent": {
            "primary_goal": "建立人物与环境的可信电影关系",
            "narrative_function": "揭示关系变化",
        },
        "narrative_function": "揭示关系变化",
        "success_evidence": ["关系变化在画面中可见"],
        "constraints": {
            "locked": {
                "composition.camera.position": "tripod-A",
                "lighting.world_direction": "northwest",
            },
            "variable": {"composition.subject_scale": "authorized"},
            "derived": {
                "lighting.contact_shadow": {
                    "source": "composition.subject_scale",
                    "consequence": "contact area updates",
                    "limit": "world light direction unchanged",
                }
            },
            "forbidden": {"composition.camera.drift": "forbidden"},
        },
        "assets": [],
        "composition": {"camera": {"position": "tripod-A"}},
        "shot_grammar": {},
        "rhythm": {},
        "lighting": {"world_direction": "northwest"},
        "spatial_continuity": {},
        "blocking": {},
        "character_state": {"spatial": {}, "performance": {}},
        "performance_core": {"status": "PENDING"},
        "dialogue": {"status": "N/A", "lines": []},
        "voice_core": {"status": "PENDING"},
        "platform_constraints": {},
        "output_target": {
            "type": "DIRECTOR_PLAN",
            "execution_variables": [],
            "artistic_core": ["director_intent", "composition", "lighting"],
            "non_negotiable_results": ["关系变化在画面中可见"],
        },
        "adapter_output": {"status": "PENDING"},
        "conflicts": [],
        "module_results": {},
        "change_log": [],
        "quality_status": quality(),
        "trace": {"mode": "SUITE", "visited_modules": [], "call_depth": 0},
    }


def run_pipeline(request: str) -> tuple[dict[str, Any], dict[str, Any]]:
    package = base_package()
    route = ROUTER.route_request(request)
    package["trace"] = {
        "mode": route["mode"],
        "visited_modules": route["skills"],
        "call_depth": len(route["skills"]),
    }
    package["output_target"]["type"] = route["output_target"]
    package["revision"] = 1
    package["constraints"]["locked"].update(
        {field: state for field, state in route["locks"].items()}
    )

    skills = set(route["skills"])
    # Dialogue is immutable user input registered during package intake, not a Voice module output.
    if "dialogue-emotion-director" in skills:
        package["dialogue"] = {
            "status": "READY",
            "lines": [{"speaker": "hero", "text": "天啊"}],
        }
    if "cinematic-composition-director" in skills:
        package["composition"].update({
            "subject_hierarchy": "primary subject over environment",
            "frame_balance": "intent-led",
        })
        package["shot_grammar"] = {
            "narrative_function": package["narrative_function"],
            "shot_size": "MS",
            "camera_motion": "static",
        }
        package["rhythm"] = {
            "visual_rhythm": "establish → trigger → response → residue",
            "duration_seconds": package["shot"]["duration_seconds"],
        }
        package["spatial_continuity"] = {"axis_side": "A"}
        package["blocking"] = {"characters": {"hero": {"position": "mark-1"}}}
        package["character_state"]["spatial"] = {"hero": {"position": "mark-1"}}
        package["module_results"]["composition"] = {"status": "READY"}
        package["change_log"].append({
            "module": "cinematic-composition-director",
            "paths": [
                "composition.subject_hierarchy", "composition.frame_balance",
                "shot_grammar", "rhythm", "spatial_continuity", "blocking",
                "character_state.spatial", "module_results.composition",
            ],
            "reason": "Director Core stage",
        })

    if "emotion-to-performance" in skills:
        package["performance_core"] = {
            "status": "READY",
            "micro_timing": "trigger → gaze → breath → residue",
            "visible_channels": ["gaze", "shoulders", "hands"],
        }
        package["character_state"]["performance"] = {"hero": {"residue": "held breath"}}
        package["module_results"]["performance"] = {"status": "READY"}
        package["change_log"].append({
            "module": "emotion-to-performance",
            "paths": [
                "performance_core", "character_state.performance",
                "module_results.performance",
            ],
            "reason": "Visible performance stage",
        })
    else:
        package["performance_core"] = {"status": "N/A"}

    if "dialogue-emotion-director" in skills:
        package["voice_core"] = {
            "status": "READY",
            "voice_pacing": "brief inhale → quiet line → falling ending",
        }
        package["module_results"]["dialogue"] = {"status": "READY"}
        package["change_log"].append({
            "module": "dialogue-emotion-director",
            "paths": ["voice_core", "module_results.dialogue"],
            "reason": "Voice stage",
        })
    else:
        package["voice_core"] = {"status": "N/A"}

    if "jimeng-seedance-director" in skills:
        package["platform_constraints"] = {"platform": "Seedance", "prompt_budget": 2000}
        package["adapter_output"] = {"status": "READY", "format": "seedance-prompt"}
        package["module_results"]["adapter"] = {"status": "READY"}
        package["change_log"].append({
            "module": "jimeng-seedance-director",
            "paths": ["platform_constraints", "adapter_output", "module_results.adapter"],
            "reason": "Platform adaptation stage",
        })
    else:
        package["adapter_output"] = {"status": "N/A"}

    routed = {
        "composition": "cinematic-composition-director" in skills,
        "performance": "emotion-to-performance" in skills,
        "dialogue": "dialogue-emotion-director" in skills,
        "adapter": "jimeng-seedance-director" in skills,
    }
    statuses = {
        "routing": "PASS",
        "intent": "PASS",
        "lock_integrity": "PASS",
        "ownership": "PASS",
        "composition": "PASS" if routed["composition"] else "N/A",
        "performance": "PASS" if routed["performance"] else "N/A",
        "dialogue": "PASS" if routed["dialogue"] else "N/A",
        "rhythm": "PASS" if routed["composition"] else "N/A",
        "continuity": "PASS" if routed["composition"] else "N/A",
        "adapter_fidelity": "PASS" if routed["adapter"] else "N/A",
        "circular_dependency": "PASS",
        "prompt_pollution": "PASS",
    }
    package["quality_status"] = {
        **{key: {"status": value, "evidence": "harness stage result"} for key, value in statuses.items()},
        "system_status": "PASS",
    }
    return package, route


def validate(package: dict[str, Any], previous: dict[str, Any] | None = None) -> list[str]:
    errors, _warnings = VALIDATOR.validate_package(package, previous=previous)
    return errors


def clone(package: dict[str, Any]) -> dict[str, Any]:
    return copy.deepcopy(package)
