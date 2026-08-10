#!/usr/bin/env python3
"""Validate Jimeng/Seedance prompt length and structural, motion, performance, dialogue, and lighting risks."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


ASSET_REF_RE = re.compile(r"@[\w\u4e00-\u9fff-]+")
ASSET_BINDING_RE = re.compile(
    r"^\s*(?P<name>[^=@｜|\n][^=\n]*?)\s*=\s*"
    r"(?P<ref>@[\w\u4e00-\u9fff-]+)\s*(?:[｜|].*)?$"
)
GENERIC_ASSET_NAME_RE = re.compile(
    r"^(?:图(?:片)?|视频|音频|素材|mixed)[\s_-]*\d+$", re.IGNORECASE
)
AUDIO_HINT_RE = re.compile(r"音频|音色|配音|声音|环境声|音乐|乐曲|BGM", re.IGNORECASE)
DYNAMIC_COVERAGE_RULES = (
    (
        "云雾",
        re.compile(r"云层|云朵|积云|流云|云雾|雾气|烟雾"),
        re.compile(r"漂|移|流动|翻涌|掠过|推移|卷动|遮挡变化|云影"),
    ),
    (
        "水体",
        re.compile(r"湖面|水面|水洼|河流|河面|溪流|波浪|浅水"),
        re.compile(r"波纹|涟漪|流动|流向|荡开|起伏|倒影.*(?:变|形)|反光.*(?:变|移)|水花"),
    ),
    (
        "植被与织物",
        re.compile(r"草地|草丛|草叶|树叶|枝叶|树枝|花朵|衣摆|衣物|发丝|头发|哈达|旗帜"),
        re.compile(r"受风|摆动|摇曳|起伏|飘动|抖动|掀动|倒伏|吹动|回落"),
    ),
    (
        "群众人物",
        re.compile(r"群众|人群|路人|食客|游客|摊贩|行人|藏民"),
        re.compile(r"走动|行走|穿行|停步|交谈|挑选|递接|转身|观察|张望|抬头|点头|移动|进出|忙碌|重心|眨眼|呼吸"),
    ),
    (
        "动物",
        re.compile(r"动物|鸟兽|飞鸟|鸟群|黑颈鹤|藏马熊|岩羊|藏原羊|羚羊|三趾马|牦牛|鱼群|鲲"),
        re.compile(r"迈步|行走|奔跑|游动|振翅|扇翅|低头|抬头|转头|摆尾|呼吸|落地|位移|起步|步态|飞行"),
    ),
)
EXECUTION_HEADER_RE = re.compile(
    r"^\s*\d+\s*｜[^｜\n]*｜(?P<scene>[^｜\n]+)｜", re.MULTILINE
)
EMOTION_LABEL_RE = re.compile(
    r"开心|高兴|快乐|难过|悲伤|伤心|兴奋|激动|吃惊|惊讶|震惊|紧张|害怕|恐惧|"
    r"愤怒|生气|委屈|失落|沮丧|焦虑|担忧|羞涩|尴尬|暗自神伤|开怀大笑|大笑|痛哭|哭泣"
)
PERFORMANCE_CUE_PATTERNS = (
    ("眼神", re.compile(r"眼神|视线|目光|眼睑|眨眼|瞳孔")),
    ("面部", re.compile(r"眉|嘴角|嘴唇|唇部|下颌|面部|鼻翼|咬肌|吞咽")),
    ("呼吸节奏", re.compile(r"呼吸|吸气|吐气|屏息|停顿|迟疑|节奏|回稳|余韵")),
    ("肢体", re.compile(r"肩|颈|胸腔|身体|重心|手势|手指|手掌|手臂|姿态|步伐|后退|前倾")),
)
SPEECH_CONTEXT_RE = re.compile(
    r"屏内对白|旁白|内心独白|画外音|多人对话|台词|"
    r"(?:说|说道|喊道|问道|回答)\s*[：:]?\s*[“\"]"
)
ONSCREEN_SPEECH_RE = re.compile(
    r"屏内对白|(?:说|说道|喊道|问道|回答)\s*[：:]?\s*[“\"]"
)
OFFSCREEN_SPEECH_RE = re.compile(r"旁白|内心独白|画外音")
PRE_RECORDED_LOCK_RE = re.compile(r"完整预录|预录台词|现成录音|录音[^\n。；]{0,12}锁定")
VOICE_PERFORMANCE_CUE_PATTERNS = (
    (
        "语气与发声",
        re.compile(r"语气|口吻|音量|低声|轻声|压低|提高|发声|吐字|共鸣|声音发虚"),
    ),
    (
        "语速与节奏",
        re.compile(r"语速|说话节奏|字间|偏慢|稍快|前快后慢|前慢后快|连续说完"),
    ),
    (
        "可听气息",
        re.compile(r"可听|气息|气声|吸气|呼气|吞咽声|笑息|气息支撑"),
    ),
    (
        "停顿与重音",
        re.compile(r"句内停顿|停顿|重音|加重|强调|停半拍"),
    ),
    (
        "音高句尾与转折",
        re.compile(r"音高|尾音|句尾|上扬|下沉|收住|放轻|截断|声音转折|情绪路径|收回"),
    ),
)
VOICE_SYNC_RE = re.compile(r"口型|嘴型|唇形|音画同步|声音同步|同步事件|时间对齐|对齐")
LIGHT_SECTION_TITLES = (
    "实景光源与图层融合控制",
    "物理实景光源控制",
    "光影与环境运动",
    "光影要求",
)
LIGHTING_CUE_PATTERNS = (
    (
        "主光来源",
        re.compile(r"主光|太阳|日光|天光|天空光|窗光|窗户|顶灯|台灯|灯具|灯光|火光|车灯|发光物"),
    ),
    (
        "世界方向",
        re.compile(r"世界(?:方向|方位|空间)|光向|来光|右上|左上|右侧|左侧|高位|低位|斜射|侧光|逆光|顺光"),
    ),
    (
        "投影与接触",
        re.compile(r"投影|接触阴影|阴影|暗面|自阴影|遮挡"),
    ),
    (
        "环境与材质响应",
        re.compile(r"漫射|反射|反光|高光|材质|曝光|空气透视|色温|地面贴合"),
    ),
)
SECOND_RANGE_RE = re.compile(
    r"(?P<start>\d+(?:\.\d+)?)\s*(?:秒|s)?\s*[-—–至]\s*"
    r"(?P<end>\d+(?:\.\d+)?)\s*(?:秒|s)",
    re.IGNORECASE,
)
TIMESTAMP_RANGE_RE = re.compile(
    r"(?P<sm>\d{1,2}):(?P<ss>\d{2})(?:\.\d+)?\s*[-—–至]\s*"
    r"(?P<em>\d{1,2}):(?P<es>\d{2})(?:\.\d+)?"
)


def read_text(source: str) -> str:
    if source == "-":
        return sys.stdin.read()
    return Path(source).read_text(encoding="utf-8")


def max_timeline_second(text: str) -> float:
    values: list[float] = []
    for match in SECOND_RANGE_RE.finditer(text):
        values.append(float(match.group("end")))
    for match in TIMESTAMP_RANGE_RE.finditer(text):
        end = int(match.group("em")) * 60 + int(match.group("es"))
        values.append(float(end))
    return max(values, default=0.0)


def section_text(text: str, title: str) -> str:
    marker = f"【{title}】"
    start = text.find(marker)
    if start < 0:
        return ""
    body_start = start + len(marker)
    next_heading = re.search(r"\n\s*【[^\n】]+】", text[body_start:])
    end = body_start + next_heading.start() if next_heading else len(text)
    return text[body_start:end].strip()


def parse_asset_bindings(asset_section: str) -> tuple[list[tuple[str, str]], list[str]]:
    bindings: list[tuple[str, str]] = []
    invalid_lines: list[str] = []
    for raw_line in asset_section.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        match = ASSET_BINDING_RE.match(line)
        if match:
            bindings.append((match.group("name").strip(), match.group("ref")))
        elif "@" in line and "=" in line:
            invalid_lines.append(line)
    return bindings, invalid_lines


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("source", help="UTF-8 prompt file, or - for stdin")
    parser.add_argument("--model", choices=("2.0", "2.5"), required=True)
    parser.add_argument(
        "--strict-dynamics",
        action="store_true",
        help="Treat missing motion for visible dynamic categories as an error",
    )
    parser.add_argument(
        "--strict-performance",
        action="store_true",
        help="Treat broad emotion labels without multi-layer performance cues as an error",
    )
    parser.add_argument(
        "--strict-dialogue",
        action="store_true",
        help="Require concrete dialogue delivery cues and on-screen speech synchronization",
    )
    parser.add_argument(
        "--strict-lighting",
        action="store_true",
        help="Require a physical scene-lighting section with source, direction, shadow, and response cues",
    )
    args = parser.parse_args()

    text = read_text(args.source).strip()
    char_count = len(text)
    non_whitespace_count = len(re.sub(r"\s+", "", text))
    max_second = max_timeline_second(text)

    refs = ASSET_REF_RE.findall(text)
    counts = {ref: refs.count(ref) for ref in sorted(set(refs))}
    repeated = {ref: count for ref, count in counts.items() if count > 2}

    errors: list[str] = []
    warnings: list[str] = []

    asset_section = section_text(text, "调用资产")
    execution_section = section_text(text, "镜头执行")
    sound_section = section_text(text, "声音设计")
    bindings, invalid_binding_lines = parse_asset_bindings(asset_section)
    bound_refs = {ref for _, ref in bindings}

    if not text:
        errors.append("提示词为空")
    if "【调用资产】" in text and not bindings:
        errors.append("【调用资产】未检测到‘语义资产名 = @素材编号｜职责’格式")
    if invalid_binding_lines:
        errors.append("资产绑定格式无效：" + "；".join(invalid_binding_lines))

    names_seen: set[str] = set()
    visual_names: list[str] = []
    for name, ref in bindings:
        normalized_name = re.sub(r"\s+", "", name)
        normalized_ref = re.sub(r"^@", "", ref)
        if name in names_seen:
            errors.append(f"资产语义名重复绑定：{name}")
        names_seen.add(name)
        if GENERIC_ASSET_NAME_RE.fullmatch(normalized_name) or normalized_name.casefold() == normalized_ref.casefold():
            errors.append(f"资产左侧缺少语义名称：{name} = {ref}")

        is_audio = bool(AUDIO_HINT_RE.search(name) or ref.startswith("@音频"))
        if not is_audio:
            visual_names.append(name)
        target_section = sound_section if is_audio else execution_section
        target_title = "【声音设计】" if is_audio else "【镜头执行】"
        if name not in target_section:
            errors.append(f"资产名称未在{target_title}逐字复用：{name}")

    execution_refs = set(ASSET_REF_RE.findall(execution_section))
    unbound_execution_refs = sorted(execution_refs - bound_refs)
    if unbound_execution_refs:
        errors.append("【镜头执行】出现未绑定的素材编号：" + "、".join(unbound_execution_refs))
    scene_names = [
        name for name in visual_names if re.search(r"场景|环境|空间|景$|构图$", name)
    ]
    allowed_header_names = scene_names or visual_names
    for header_match in EXECUTION_HEADER_RE.finditer(execution_section):
        scene_field = header_match.group("scene").strip()
        if allowed_header_names and not any(name in scene_field for name in allowed_header_names):
            errors.append(f"镜头执行首行场景字段未逐字复用已绑定资产名：{scene_field}")
    if args.model == "2.0" and char_count > 2000:
        errors.append(f"Seedance 2.0 超出 2000 字限制：{char_count}")
    if args.model == "2.0" and max_second > 15:
        errors.append(f"Seedance 2.0 时间轴超过 15 秒：{max_second:g}s")
    if args.model == "2.5" and 0 < max_second <= 30:
        pass
    if "【禁止项】" in text:
        warnings.append("检测到【禁止项】栏目；按用户偏好应把限制写入对应执行栏目")
    motion_text = text.replace(asset_section, "") if asset_section else text
    missing_dynamic_motion: list[str] = []
    for label, element_pattern, motion_pattern in DYNAMIC_COVERAGE_RULES:
        if element_pattern.search(motion_text) and not motion_pattern.search(motion_text):
            missing_dynamic_motion.append(label)
    if missing_dynamic_motion:
        message = "动态要素缺少明确运动：" + "、".join(missing_dynamic_motion)
        if args.strict_dynamics:
            errors.append(message)
        else:
            warnings.append(message)
    title_match = re.search(r"^【镜[^\n】]+】", text, re.MULTILINE)
    performance_scope = (title_match.group(0) if title_match else "") + "\n" + execution_section
    if EMOTION_LABEL_RE.search(performance_scope):
        cue_layers = [
            label for label, pattern in PERFORMANCE_CUE_PATTERNS if pattern.search(execution_section)
        ]
        if len(cue_layers) < 2:
            message = "宽泛情绪词未转换成至少两个可见表演层面"
            if args.strict_performance:
                errors.append(message)
            else:
                warnings.append(message)
    speech_scope = performance_scope + "\n" + sound_section
    if args.strict_dialogue and SPEECH_CONTEXT_RE.search(speech_scope):
        if not sound_section:
            errors.append("检测到台词声音，但缺少【声音设计】栏目")
        else:
            voice_cue_layers = [
                label
                for label, pattern in VOICE_PERFORMANCE_CUE_PATTERNS
                if pattern.search(sound_section)
            ]
            if not PRE_RECORDED_LOCK_RE.search(sound_section) and len(voice_cue_layers) < 2:
                errors.append("台词声音未转换成至少两个可听表演层面")
            onscreen_speech = "屏内对白" in sound_section or (
                not OFFSCREEN_SPEECH_RE.search(sound_section)
                and ONSCREEN_SPEECH_RE.search(speech_scope)
            )
            if onscreen_speech and not VOICE_SYNC_RE.search(speech_scope):
                errors.append("屏内对白缺少口型、动作与声音时间对齐")
    lighting_sections = [
        section_text(text, title) for title in LIGHT_SECTION_TITLES if section_text(text, title)
    ]
    lighting_text = "\n".join(lighting_sections)
    if args.strict_lighting and not lighting_text:
        errors.append("缺少物理实景光源栏目")
    elif lighting_text:
        missing_lighting_cues = [
            label for label, pattern in LIGHTING_CUE_PATTERNS if not pattern.search(lighting_text)
        ]
        if missing_lighting_cues:
            message = "物理实景光源缺少关键链路：" + "、".join(missing_lighting_cues)
            if args.strict_lighting:
                errors.append(message)
            else:
                warnings.append(message)
    if repeated:
        details = "、".join(f"{ref}×{count}" for ref, count in repeated.items())
        warnings.append(f"资产引用可能过于频繁：{details}")
    if args.model == "2.0" and char_count > 1950:
        warnings.append("已接近 2000 字上限，建议为后续微调预留余量")

    print(f"model={args.model}")
    print(f"characters={char_count}")
    print(f"characters_without_whitespace={non_whitespace_count}")
    print(f"timeline_max_seconds={max_second:g}")
    print(f"asset_references={len(refs)}")
    for item in warnings:
        print(f"WARNING: {item}")
    for item in errors:
        print(f"ERROR: {item}")

    if errors:
        print("result=FAIL")
        return 1
    print("result=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
