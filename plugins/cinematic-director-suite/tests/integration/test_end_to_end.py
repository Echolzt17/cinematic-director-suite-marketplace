from __future__ import annotations

import unittest

from support.suite_harness import run_pipeline, validate


SCENARIOS = [
    (
        "E1 single character no dialogue",
        "完整设计一个6秒电影镜头：单人无台词，人物表演克制地看向窗外。",
        {"cinematic-director", "cinematic-composition-director", "emotion-to-performance"},
    ),
    (
        "E2 two-person dialogue",
        "完整设计双人对话电影镜头，两人表演有克制反应并说台词。",
        {"cinematic-director", "cinematic-composition-director", "emotion-to-performance", "dialogue-emotion-director"},
    ),
    (
        "E3 giant scale",
        "完整设计巨物尺度电影镜头，强调低机位、空间和视觉节奏。",
        {"cinematic-director", "cinematic-composition-director"},
    ),
    (
        "E4 high-speed action",
        "完整设计高速动作镜头，摄影机跟拍并保持空间连续性。",
        {"cinematic-director", "cinematic-composition-director"},
    ),
    (
        "E5 emotional reaction",
        "完整设计人物看到事故后的情绪反应镜头和表演。",
        {"cinematic-director", "cinematic-composition-director", "emotion-to-performance"},
    ),
    (
        "E6 static atmosphere",
        "完整设计静态氛围镜头，摄影机固定，以光线和视觉节奏维持张力。",
        {"cinematic-director", "cinematic-composition-director"},
    ),
    (
        "E7 complex asset lock",
        "完整设计复杂资产锁定镜头，只调整构图，背景、机位和光线不变。",
        {"cinematic-director", "cinematic-composition-director"},
    ),
    (
        "E8 single variable",
        "只改变摄影机角度，人物表演保持完全不变。",
        {"cinematic-composition-director"},
    ),
    (
        "E9 continuous shots",
        "完整设计连续镜头组，保持轴线、光向和视觉节奏。",
        {"cinematic-director", "cinematic-composition-director"},
    ),
    (
        "E10 Seedance final",
        "完整设计8秒镜头：人物看到巨物后表演并说台词‘天啊’，最后给我Seedance Prompt。",
        {"cinematic-director", "cinematic-composition-director", "emotion-to-performance", "dialogue-emotion-director", "jimeng-seedance-director"},
    ),
]


class EndToEndIntegrationTests(unittest.TestCase):
    def test_ten_real_film_routes_and_packages(self) -> None:
        for name, request, expected in SCENARIOS:
            with self.subTest(name=name):
                package, route = run_pipeline(request)
                self.assertEqual(expected, set(route["skills"]))
                self.assertEqual([], validate(package))
                self.assertEqual("PASS", package["quality_status"]["system_status"])

    def test_router_skips_unneeded_modules(self) -> None:
        package, route = run_pipeline("完整设计静态氛围镜头，摄影机固定。")
        self.assertNotIn("emotion-to-performance", route["skills"])
        self.assertNotIn("dialogue-emotion-director", route["skills"])
        self.assertNotIn("jimeng-seedance-director", route["skills"])
        self.assertEqual("N/A", package["performance_core"]["status"])
        self.assertEqual("N/A", package["voice_core"]["status"])
        self.assertEqual("N/A", package["adapter_output"]["status"])


if __name__ == "__main__":
    unittest.main()
