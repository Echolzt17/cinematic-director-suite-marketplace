from __future__ import annotations

import unittest

from support.suite_harness import ROUTER


class RoutingTests(unittest.TestCase):
    def assert_route(self, request: str, expected: list[str]) -> dict:
        route = ROUTER.route_request(request)
        self.assertEqual(expected, route["skills"])
        return route

    def test_r1_composition_only(self) -> None:
        self.assert_route(
            "帮我设计这个镜头的电影构图。",
            ["cinematic-composition-director"],
        )

    def test_r2_performance_only(self) -> None:
        self.assert_route(
            "这个人物看到巨物后应该怎么表演？",
            ["emotion-to-performance"],
        )

    def test_r3_dialogue_only(self) -> None:
        self.assert_route(
            "这句台词应该怎么说？",
            ["dialogue-emotion-director"],
        )

    def test_r4_adapter_only_for_approved_shot(self) -> None:
        self.assert_route(
            "把已经确定的镜头转换成 Seedance 提示词。",
            ["jimeng-seedance-director"],
        )

    def test_r5_full_suite(self) -> None:
        self.assert_route(
            "帮我完整设计一个8秒电影镜头，人物看到巨物后要表演并说一句‘天啊’，最后给我Seedance Prompt。",
            [
                "cinematic-director",
                "cinematic-composition-director",
                "emotion-to-performance",
                "dialogue-emotion-director",
                "jimeng-seedance-director",
            ],
        )

    def test_r6_performance_change_locks_director_fields(self) -> None:
        route = self.assert_route(
            "只调整人物表情，构图、摄影机、光线全部不变。",
            ["emotion-to-performance"],
        )
        self.assertEqual(
            {"composition": "LOCKED", "camera": "LOCKED", "lighting": "LOCKED"},
            route["locks"],
        )

    def test_r7_camera_change_locks_performance(self) -> None:
        route = self.assert_route(
            "只改变摄影机角度，人物表演保持完全不变。",
            ["cinematic-composition-director"],
        )
        self.assertEqual("LOCKED", route["locks"]["performance_core"])

    def test_r8_abstract_affect_without_channel_routes_to_clarification(self) -> None:
        self.assert_route(
            "这个女孩看到巨物的时候我要有敬畏感。",
            ["cinematic-director"],
        )

    def test_r9_camera_motion_conflict_uses_orchestrator_and_owner(self) -> None:
        self.assert_route(
            "摄影机完全不要动，但我要镜头慢慢推近她的脸。",
            ["cinematic-director", "cinematic-composition-director"],
        )

    def test_r10_blocking_conflict_uses_orchestrator_and_owner(self) -> None:
        self.assert_route(
            "人物必须站在原地不动，但她要走到羊的面前摸它。",
            ["cinematic-director", "cinematic-composition-director"],
        )

    def test_r11_voice_window_conflict_calls_visual_and_voice_owners(self) -> None:
        self.assert_route(
            "这个说话窗口只有两秒，但我要她非常慢地说完整段七秒台词。",
            [
                "cinematic-director",
                "cinematic-composition-director",
                "dialogue-emotion-director",
            ],
        )

    def test_r12_locked_right_hand_change_is_performance_only(self) -> None:
        route = self.assert_route(
            "人物、背景、摄影机和光线全部保持，只改变人物右手动作。",
            ["emotion-to-performance"],
        )
        self.assertEqual("LOCKED", route["locks"]["camera"])

    def test_r13_action_shot_routes_rider_body_execution_to_performance(self) -> None:
        self.assert_route(
            "骑手在山路急刹后贴着护栏滑过，6秒完成，最后输出即梦提示词，没有台词。",
            [
                "cinematic-director",
                "cinematic-composition-director",
                "emotion-to-performance",
                "jimeng-seedance-director",
            ],
        )


if __name__ == "__main__":
    unittest.main()
