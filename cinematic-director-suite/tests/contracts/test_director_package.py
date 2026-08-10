from __future__ import annotations

import json
import unittest
from pathlib import Path

from support.suite_harness import PLUGIN_ROOT, VALIDATOR, clone, run_pipeline, validate


class DirectorPackageContractTests(unittest.TestCase):
    def test_schema_required_fields_survive(self) -> None:
        package, _route = run_pipeline(
            "完整设计8秒人物表演和台词镜头，最后给我Seedance Prompt"
        )
        self.assertEqual([], validate(package))
        for field in VALIDATOR.REQUIRED_TOP_LEVEL:
            broken = clone(package)
            del broken[field]
            self.assertTrue(
                any(f"missing top-level field: {field}" in error for error in validate(broken)),
                field,
            )

    def test_lock_integrity_across_downstream_revision(self) -> None:
        previous, _route = run_pipeline("完整设计8秒巨物镜头")
        current = clone(previous)
        current["revision"] += 1
        current["platform_constraints"] = {"platform": "Seedance"}
        current["adapter_output"] = {"status": "READY", "format": "seedance-prompt"}
        current["output_target"]["type"] = "SEEDANCE_PROMPT"
        current["trace"]["visited_modules"].append("jimeng-seedance-director")
        current["trace"]["call_depth"] += 1
        current["change_log"].append({
            "module": "jimeng-seedance-director",
            "paths": ["platform_constraints", "adapter_output"],
        })
        self.assertEqual([], validate(current, previous=previous))

        leaked = clone(current)
        leaked["revision"] += 1
        leaked["constraints"]["locked"]["composition.camera.position"] = "tripod-B"
        errors = validate(leaked, previous=current)
        self.assertTrue(any("LOCK INTEGRITY" in error for error in errors))

    def test_downstream_cannot_rewrite_director_performance_or_voice_core(self) -> None:
        previous, _route = run_pipeline(
            "完整设计8秒镜头，人物要表演并说台词，最后给我Seedance Prompt"
        )
        for field in ("director_intent", "composition", "rhythm", "performance_core", "voice_core"):
            current = clone(previous)
            current["revision"] += 1
            if field in {"performance_core", "voice_core"}:
                current[field]["tampered"] = True
            else:
                current[field]["tampered"] = True
            errors = validate(current, previous=previous)
            self.assertTrue(any(field in error for error in errors), field)

    def test_dialogue_text_is_immutable_across_adapter(self) -> None:
        previous, _route = run_pipeline("完整设计人物说一句台词，最后给我Seedance Prompt")
        current = clone(previous)
        current["revision"] += 1
        current["dialogue"]["lines"][0]["text"] = "被偷偷改写"
        self.assertTrue(any("dialogue changed" in error for error in validate(current, previous=previous)))

    def test_ownership_matrix_has_one_owner_per_variable(self) -> None:
        matrix = json.loads(
            (PLUGIN_ROOT / "shared" / "contracts" / "ownership-matrix.json").read_text(encoding="utf-8")
        )
        fields = [item["field"] for item in matrix["variables"]]
        self.assertEqual(len(fields), len(set(fields)))
        self.assertTrue(all(item["owner"] for item in matrix["variables"]))

    def test_ready_stage_requires_its_module_visit(self) -> None:
        package, _route = run_pipeline("帮我设计这个镜头的电影构图。")
        package["voice_core"] = {"status": "READY", "voice_pacing": "forged"}
        errors = validate(package)
        self.assertTrue(any("voice_core=READY without visiting" in error for error in errors))

    def test_seedance_delivery_requires_ready_adapter(self) -> None:
        package, _route = run_pipeline("完整设计静态电影镜头")
        package["output_target"]["type"] = "SEEDANCE_PROMPT"
        errors = validate(package)
        self.assertTrue(any("requires adapter visit" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
