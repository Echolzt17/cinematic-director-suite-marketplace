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


if __name__ == "__main__":
    unittest.main()
