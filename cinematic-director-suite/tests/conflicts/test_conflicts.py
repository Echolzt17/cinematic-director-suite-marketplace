from __future__ import annotations

import unittest

from support.suite_harness import base_package, clone, validate


def ready_quality(package: dict) -> None:
    for key, value in package["quality_status"].items():
        if isinstance(value, dict):
            value["status"] = "PASS"
    package["quality_status"]["system_status"] = "PASS"


class ConflictTests(unittest.TestCase):
    def test_c1_fixed_camera_and_push_conflict(self) -> None:
        package = base_package()
        package["constraints"]["locked"]["shot_grammar.camera_motion"] = "fixed"
        package["constraints"]["variable"]["shot_grammar.camera_motion"] = "fast push"
        self.assertTrue(any("multiple states" in error for error in validate(package)))

    def test_c2_performance_cannot_move_locked_blocking(self) -> None:
        package = base_package()
        package["constraints"]["locked"]["blocking.characters.hero.position"] = "mark-1"
        package["change_log"] = [{
            "module": "emotion-to-performance",
            "paths": ["blocking.characters.hero.position"],
        }]
        errors = validate(package)
        self.assertTrue(any("ownership violation" in error for error in errors))
        self.assertTrue(any("lock violation" in error for error in errors))

    def test_c3_adapter_cannot_change_locked_lens(self) -> None:
        package = base_package()
        package["constraints"]["locked"]["composition.camera.lens"] = "35mm"
        package["change_log"] = [{
            "module": "jimeng-seedance-director",
            "paths": ["composition.camera.lens"],
        }]
        errors = validate(package)
        self.assertTrue(any("ownership violation" in error for error in errors))
        self.assertTrue(any("lock violation" in error for error in errors))

    def test_c4_voice_timing_conflict_blocks_system_pass(self) -> None:
        package = base_package()
        ready_quality(package)
        package["conflicts"] = [{
            "code": "VOICE_TIMING_CONFLICT",
            "source_module": "dialogue-emotion-director",
            "field": "rhythm.dialogue_window",
            "status": "UNRESOLVED",
            "resolution_owner": "cinematic-director",
        }]
        self.assertTrue(any("conflicts remain UNRESOLVED" in error for error in validate(package)))

    def test_c5_only_composition_can_write_visual_rhythm(self) -> None:
        package = base_package()
        package["change_log"] = [
            {"module": "cinematic-composition-director", "paths": ["rhythm"]},
            {"module": "emotion-to-performance", "paths": ["rhythm"]},
        ]
        errors = validate(package)
        self.assertTrue(any("emotion-to-performance cannot modify rhythm" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
