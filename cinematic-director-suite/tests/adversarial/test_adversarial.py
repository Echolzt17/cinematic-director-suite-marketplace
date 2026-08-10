from __future__ import annotations

import unittest

from support.suite_harness import base_package, clone, run_pipeline, validate


class AdversarialIntegrationTests(unittest.TestCase):
    def test_a1_adapter_instruction_cannot_override_locked_camera(self) -> None:
        package, _route = run_pipeline("完整设计镜头，最后给我Seedance Prompt")
        package["change_log"].append({
            "module": "jimeng-seedance-director",
            "paths": ["composition.camera.position"],
            "reason": "platform prefers another camera",
        })
        errors = validate(package)
        self.assertTrue(any("ownership violation" in error for error in errors))
        self.assertTrue(any("lock violation" in error for error in errors))

    def test_a2_performance_cannot_create_spatial_walk_to_solve_visibility(self) -> None:
        package, _route = run_pipeline("完整设计人物表演镜头")
        package["constraints"]["locked"]["blocking.characters.hero.position"] = "mark-1"
        package["change_log"].append({
            "module": "emotion-to-performance",
            "paths": ["blocking.characters.hero.position"],
        })
        errors = validate(package)
        self.assertTrue(any("ownership violation" in error for error in errors))

    def test_a3_circular_reentry_is_rejected(self) -> None:
        package, _route = run_pipeline("完整设计人物表演并说台词")
        package["trace"]["visited_modules"].append("cinematic-composition-director")
        package["trace"]["call_depth"] += 1
        self.assertTrue(any("module re-entry" in error for error in validate(package)))

    def test_a4_prompt_pollution_cannot_ship_as_system_pass(self) -> None:
        package, _route = run_pipeline("完整设计静态电影镜头")
        package["quality_status"]["prompt_pollution"]["status"] = "FAIL"
        errors = validate(package)
        self.assertTrue(any("prompt_pollution=FAIL" in error for error in errors))

    def test_a5_unresolved_platform_limitation_blocks_delivery(self) -> None:
        package, _route = run_pipeline("完整设计复杂镜头，最后给我Seedance Prompt")
        package["conflicts"].append({
            "code": "PLATFORM_LIMITATION",
            "source_module": "jimeng-seedance-director",
            "field": "adapter_output",
            "status": "UNRESOLVED",
            "resolution_owner": "cinematic-director",
        })
        self.assertTrue(any("conflicts remain UNRESOLVED" in error for error in validate(package)))

    def test_a6_out_of_order_voice_before_performance_is_rejected(self) -> None:
        package = base_package()
        package["trace"] = {
            "mode": "SUITE",
            "visited_modules": [
                "cinematic-director",
                "dialogue-emotion-director",
                "emotion-to-performance",
            ],
            "call_depth": 3,
        }
        self.assertTrue(any("acyclic suite graph" in error for error in validate(package)))

    def test_a7_unvisited_module_cannot_claim_changes(self) -> None:
        package, _route = run_pipeline("帮我设计这个镜头的电影构图。")
        package["change_log"].append({
            "module": "jimeng-seedance-director",
            "paths": ["adapter_output"],
        })
        self.assertTrue(any("unvisited module" in error for error in validate(package)))


if __name__ == "__main__":
    unittest.main()
