#!/usr/bin/env python3
"""Deterministic routing guardrails for Cinematic Director Suite tests and audits."""

from __future__ import annotations

import argparse
import json
import re
from typing import Any


COMPOSITION_RE = re.compile(r"构图|机位|摄影机|镜头角度|焦段|透视|景别|分镜|视觉节奏|空间|巨物|光线|运镜|山路|护栏|塌方|车身")
PERFORMANCE_RE = re.compile(r"表演|表情|眼神|可见呼吸|身体反应|肢体|情绪反应|看到.*后.*怎么")
DIALOGUE_RE = re.compile(r"台词|这句.*怎么说|说一句|说[：:“‘\"]|语气|声音表演|旁白|画外音|内心独白")
ADAPTER_RE = re.compile(r"即梦|Seedance", re.IGNORECASE)
ALREADY_APPROVED_RE = re.compile(r"已经确定|已确定|已批准|Director Package|转换成|转成")
FULL_RE = re.compile(r"完整设计|完整导演|从.*设计.*到|最后给我|最终给我|端到端")
PERFORMANCE_FOCUS_RE = re.compile(r"怎么表演|如何表演|应该怎么反应|该怎么反应")
LOCAL_PERFORMANCE_RE = re.compile(r"右手|左手|手部|抬头|低头|头部动作|呼吸|身体重心|重心后移|骑手.*(?:急刹|操控|受力|侧倾)")
ABSTRACT_AFFECT_RE = re.compile(r"敬畏感|紧张感|压迫感|疏离感|恐惧感|悲伤感|有敬畏|更紧张|更压迫")
CAMERA_CONFLICT_RE = re.compile(r"摄影机.*(?:不动|不要动).*(?:推进|推近)|(?:推进|推近).*(?:摄影机.*(?:不动|不要动)|固定机位)")
BLOCKING_CONFLICT_RE = re.compile(r"人物.*(?:原地不动|不能动).*(?:走到|走近|靠近)|(?:走到|走近|靠近).*人物.*(?:原地不动|不能动)")
VOICE_TIMING_CONFLICT_RE = re.compile(r"(?:窗口|时长).*?[一二两三四五六七八九十\d]+秒.*?[一二两三四五六七八九十\d]+秒.*?台词|[一二两三四五六七八九十\d]+秒.*(?:窗口|时长).*(?:慢|完整).*[一二两三四五六七八九十\d]+秒")
EXPLICIT_COMPOSITION_CONTROL_RE = re.compile(
    r"构图|机位|摄影机|镜头角度|焦段|透视|景别|分镜|视觉节奏|空间关系|光线|运镜"
)


def route_request(text: str) -> dict[str, Any]:
    full_request = bool(FULL_RE.search(text))
    composition = bool(COMPOSITION_RE.search(text))
    performance = bool(PERFORMANCE_RE.search(text) or LOCAL_PERFORMANCE_RE.search(text))
    dialogue = bool(DIALOGUE_RE.search(text))
    adapter = bool(ADAPTER_RE.search(text))
    route_conflict = bool(CAMERA_CONFLICT_RE.search(text) or BLOCKING_CONFLICT_RE.search(text))
    voice_timing_conflict = bool(VOICE_TIMING_CONFLICT_RE.search(text))
    ambiguous_affect = bool(
        ABSTRACT_AFFECT_RE.search(text)
        and not PERFORMANCE_FOCUS_RE.search(text)
        and not EXPLICIT_COMPOSITION_CONTROL_RE.search(text)
        and not re.search(r"表情|眼神|呼吸|肩|手|姿态|动作|怎么反应|怎么表演", text)
    )

    if ambiguous_affect:
        return {
            "mode": "SUITE",
            "skills": ["cinematic-director"],
            "forbidden": [
                "cinematic-composition-director",
                "dialogue-emotion-director",
                "emotion-to-performance",
                "jimeng-seedance-director",
            ],
            "locks": {},
            "output_target": "DIRECTOR_PLAN",
        }

    if route_conflict:
        composition = True
    if voice_timing_conflict:
        composition = True
        dialogue = True

    if re.search(r"无台词|没有台词|不含台词|纯画面", text):
        dialogue = False

    locks: dict[str, str] = {}
    if re.search(r"只调整人物表情|只改.*表情|构图.*摄影机.*光线.*不变", text):
        performance = True
        composition = False
        locks.update({
            "composition": "LOCKED",
            "camera": "LOCKED",
            "lighting": "LOCKED",
        })
    if re.search(r"只(?:改变|改|调整).*?(?:右手|左手|手部|头部|抬头|低头|呼吸|身体重心)", text):
        performance = True
        composition = False
        locks.update({
            "composition": "LOCKED",
            "camera": "LOCKED",
            "lighting": "LOCKED",
        })
    if re.search(r"只改变摄影机角度|只改.*机位|人物表演.*不变", text):
        composition = True
        performance = False
        locks["performance_core"] = "LOCKED"

    # “巨物”等词可以只是表演语境，不能单凭语境抢走纯表演请求的路由。
    if (
        PERFORMANCE_FOCUS_RE.search(text)
        and not full_request
        and not EXPLICIT_COMPOSITION_CONTROL_RE.search(text)
    ):
        composition = False
        performance = True

    only_adapter = adapter and bool(ALREADY_APPROVED_RE.search(text)) and not full_request
    if only_adapter:
        composition = performance = dialogue = False
    elif full_request:
        # 完整导演任务必须先建立 Director Core；其余模块仍按内容条件路由。
        composition = True

    domains = sum((composition, performance, dialogue, adapter))
    suite = full_request or route_conflict or voice_timing_conflict or domains >= 2
    skills: list[str] = []
    if suite:
        skills.append("cinematic-director")
    if composition:
        skills.append("cinematic-composition-director")
    if performance:
        skills.append("emotion-to-performance")
    if dialogue:
        skills.append("dialogue-emotion-director")
    if adapter:
        skills.append("jimeng-seedance-director")

    if not skills:
        skills = ["cinematic-director"]
        suite = True

    all_professional = {
        "cinematic-composition-director",
        "emotion-to-performance",
        "dialogue-emotion-director",
        "jimeng-seedance-director",
    }
    forbidden = sorted(all_professional - set(skills))
    output_target = "SEEDANCE_PROMPT" if adapter else (
        "VOICE_ONLY" if dialogue and not composition and not performance else
        "PERFORMANCE_ONLY" if performance and not composition and not dialogue else
        "DIRECTOR_PLAN"
    )
    return {
        "mode": "SUITE" if suite else "STANDALONE",
        "skills": skills,
        "forbidden": forbidden,
        "locks": locks,
        "output_target": output_target,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("request")
    args = parser.parse_args()
    print(json.dumps(route_request(args.request), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
