from __future__ import annotations

import importlib.util
import json
import unittest
from pathlib import Path


SKILL_DIR = Path(__file__).resolve().parents[1]
VALIDATOR_PATH = SKILL_DIR / "scripts" / "validate_director_core.py"
SPEC = importlib.util.spec_from_file_location("validate_director_core", VALIDATOR_PATH)
VALIDATOR = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(VALIDATOR)


def base_core(duration: float = 8.0) -> dict:
    quality = {
        key: {"status": "PASS", "evidence": "fixture evidence"}
        for key in VALIDATOR.QUALITY_KEYS
    }
    return {
        "version": "2.0",
        "intent": {
            "primary_goal": "建立人物与空间的明确导演关系",
            "narrative_function": "揭示关系",
            "success_evidence": ["主体关系可见"],
        },
        "constraints": {
            "locked": {
                "camera_position": "原机位",
                "lens": "原焦段",
                "background": "原背景",
                "lighting": "原光向",
            },
            "variable": {"subject_scale": "放大"},
            "derived": {
                "contact_shadow": {
                    "source": "subject_scale",
                    "consequence": "接触面积随尺度增加",
                    "limit": "不改变主光方向",
                }
            },
            "forbidden": {"camera_drift": "摄影机不得移动"},
        },
        "composition_plan": {
            "narrative_purpose": "建立关系",
            "subject_hierarchy": "人物第一，环境第二",
            "spatial_relationship": "人物位于中景",
            "scale_relationship": "人物作为尺度锚点",
            "camera_position": "原机位",
            "lens_perspective": "原焦段与透视",
            "light_relationship": "原世界光向",
        },
        "shots": [
            {
                "id": "01",
                "narrative_function": "建立关系",
                "shot_size": "MS",
                "camera_position": "原机位",
                "camera_motion": "static",
            }
        ],
        "rhythm_plan": {
            "duration": duration,
            "beats": [
                {
                    "start": 0.0,
                    "end": duration / 2,
                    "change_signals": ["空间信息"],
                },
                {
                    "start": duration / 2,
                    "end": duration,
                    "change_signals": ["关系变化"],
                },
            ],
        },
        "continuity": {"axis_side": "A", "light_world_direction": "northwest"},
        "quality_gate": quality,
        "output": {
            "adapter": "director-plan",
            "operation": "PLAN",
            "artistic_core": ["primary_goal", "camera", "scale", "light"],
            "execution_variables": ["beat timing"],
            "non_negotiable_results": ["主体关系可见"],
        },
    }


class MovieDirectorV2Tests(unittest.TestCase):
    def assert_core_passes(self, core: dict) -> None:
        errors, _warnings = VALIDATOR.validate_core(core)
        self.assertEqual([], errors)

    def test_a_single_variable_change_has_no_composition_drift(self) -> None:
        core = base_core()
        self.assertEqual({"subject_scale"}, set(core["constraints"]["variable"]))
        self.assertEqual("原机位", core["composition_plan"]["camera_position"])
        self.assertEqual("原焦段与透视", core["composition_plan"]["lens_perspective"])
        self.assert_core_passes(core)

    def test_b_strict_asset_lock_only_replaces_identity(self) -> None:
        core = base_core()
        core["constraints"]["variable"] = {"identity": "替换人物"}
        core["constraints"]["locked"]["blocking"] = "原站位与动作"
        self.assertIn("background", core["constraints"]["locked"])
        self.assertIn("lighting", core["constraints"]["locked"])
        self.assertIn("camera_position", core["constraints"]["locked"])
        self.assert_core_passes(core)

    def test_c_complex_intent_compression_extracts_four_states(self) -> None:
        core = base_core()
        self.assertEqual("放大", core["constraints"]["variable"]["subject_scale"])
        self.assertIn("camera_position", core["constraints"]["locked"])
        self.assertIn("contact_shadow", core["constraints"]["derived"])
        self.assertIn("camera_drift", core["constraints"]["forbidden"])
        self.assert_core_passes(core)

    def test_d_giant_composition_has_scale_evidence(self) -> None:
        core = base_core()
        core["intent"]["primary_goal"] = "建立巨物压迫与人物亲密接触并存的尺度关系"
        core["intent"]["success_evidence"] = [
            "人物只到巨物踝部",
            "巨物头部局部出画",
            "低机位保留地面与接触阴影",
        ]
        core["composition_plan"]["scale_relationship"] = (
            "人物参照 + 低机位 + 局部出画 + 落点与空气透视"
        )
        evidence = " ".join(core["intent"]["success_evidence"])
        for token in ("人物", "出画", "低机位", "接触阴影"):
            self.assertIn(token, evidence)
        self.assert_core_passes(core)

    def test_e_visual_rhythm_accepts_5_to_15_seconds_and_rejects_stall(self) -> None:
        for duration in (5.0, 8.0, 15.0):
            self.assert_core_passes(base_core(duration))
        stalled = base_core(8.0)
        stalled["rhythm_plan"]["beats"][1]["change_signals"] = []
        errors, _warnings = VALIDATOR.validate_core(stalled)
        self.assertTrue(any("visual stall" in error for error in errors))

    def test_f_conflicting_static_camera_and_push_is_rejected(self) -> None:
        core = base_core()
        core["constraints"]["locked"]["camera_motion"] = "摄影机完全不动"
        core["shots"][0]["camera_motion"] = "push forward"
        errors, _warnings = VALIDATOR.validate_core(core)
        self.assertTrue(any("violates locked camera_motion" in error for error in errors))

    def test_g_old_capability_regression(self) -> None:
        expected = {
            "references/composition-systems.md": ("物理光场", "横竖屏重构"),
            "references/motion-and-handoff.md": ("摄影机与主体双轨", "统一连续性接口"),
            "references/scene-patterns.md": ("巨物与尺度奇观", "多资产重构"),
            "references/storyboard-scoring.md": ("分镜评分", "硬伤"),
        }
        for relative, tokens in expected.items():
            text = (SKILL_DIR / relative).read_text(encoding="utf-8")
            for token in tokens:
                self.assertIn(token, text, f"missing regression capability {token}")

        mapping = json.loads((SKILL_DIR / "tests" / "capability_mapping.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(mapping), 10)
        self.assertTrue(all(item["decision"] in {"KEEP", "IMPROVE", "MERGE", "MOVE", "REMOVE"} for item in mapping))
        self.assertTrue(all(item["new_module"] and item["reason"] for item in mapping))

    def test_h_performance_visibility_contract_is_filmable(self) -> None:
        core = base_core()
        core["performance_visibility"] = {
            "dramatic_action": "人物试图让对方留下",
            "pressure_obstacle": "对方已经走向门口",
            "beat_trigger": "对方的手碰到门把",
            "required_visible_change": "人物原有手上动作停止，注意力转向门口",
            "visibility_channel": "手与道具 + 肩颈与视线",
            "reaction_priority": "先看留下者的动作中断，再切离开者",
            "continuity_residue": "手保持停住，双方距离未复位",
        }
        self.assert_core_passes(core)
        del core["performance_visibility"]["reaction_priority"]
        errors, _warnings = VALIDATOR.validate_core(core)
        self.assertTrue(any("performance_visibility.reaction_priority" in error for error in errors))

    def test_i_edit_cannot_hide_a_camera_recomposition(self) -> None:
        core = base_core()
        del core["constraints"]["locked"]["camera_position"]
        core["constraints"]["variable"]["camera_position"] = "反打机位"
        core["output"]["operation"] = "EDIT"
        errors, _warnings = VALIDATOR.validate_core(core)
        self.assertTrue(any("EDIT cannot change recomposition fields" in error for error in errors))

        core["output"]["operation"] = "RECOMPOSE"
        self.assert_core_passes(core)

    def test_j_incremental_references_are_wired_without_platform_takeover(self) -> None:
        skill_text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        adapter_text = (SKILL_DIR / "references" / "director-core-output-adapters.md").read_text(
            encoding="utf-8"
        )
        performance_text = (SKILL_DIR / "references" / "performance-visibility.md").read_text(
            encoding="utf-8"
        )
        self.assertIn("performance-visibility.md", skill_text)
        self.assertIn("PRESERVE EXACTLY", adapter_text)
        self.assertIn("PLATFORM SETTINGS", adapter_text)
        self.assertIn("Dramatic Action", performance_text)
        self.assertNotIn("rule of thirds to every", performance_text + adapter_text)

    def test_seven_layer_workflow_is_wired_from_skill(self) -> None:
        text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        for token in (
            "DIRECTOR INTENT COMPRESSION",
            "CONSTRAINT / ASSET LOCK",
            "COMPOSITION REASONING",
            "SHOT GRAMMAR",
            "VISUAL RHYTHM",
            "CINEMATIC KNOWLEDGE",
            "OUTPUT ADAPTER",
        ):
            self.assertIn(token, text)

    def test_no_social_or_advertising_capability_routes(self) -> None:
        routed_files = [SKILL_DIR / "SKILL.md", *sorted((SKILL_DIR / "references").glob("*.md"))]
        combined = "\n".join(path.read_text(encoding="utf-8") for path in routed_files)
        self.assertNotIn("露霏环境人物叙事方法", combined)
        self.assertNotIn("## 宣传片与风景", combined)
        self.assertNotIn("## 产品广告", combined)


if __name__ == "__main__":
    unittest.main()
