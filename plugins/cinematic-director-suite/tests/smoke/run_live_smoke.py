#!/usr/bin/env python3
"""Run real Codex ephemeral sessions against the installed local plugin."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import subprocess
import time
from pathlib import Path
from typing import Any


HERE = Path(__file__).resolve().parent
PLUGIN_ROOT = HERE.parents[1]


def load_cases(path: Path, selected: set[str]) -> list[dict[str, Any]]:
    cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
    return [case for case in cases if not selected or case["id"] in selected]


def run_case(case: dict[str, Any], output_dir: Path, session_root: Path) -> dict[str, Any]:
    case_id = case["id"]
    case_dir = output_dir / case_id
    case_dir.mkdir(parents=True, exist_ok=True)
    session_dir = session_root / case_id
    session_dir.mkdir(parents=True, exist_ok=True)
    final_path = case_dir / "final.json"
    trace_path = case_dir / "trace.jsonl"
    explicit_instruction = ""
    if case.get("explicit_skill"):
        explicit_instruction = (
            f"本项是显式调用验证：必须从已安装 Plugin 使用 "
            f"${case['explicit_skill']} 作为入口；仍然只路由实际需要的下游专业层。"
        )
    prompt = (
        "请把下面内容当作一个真实用户的电影导演请求直接处理。"
        "使用当前 Codex 会话中实际可用的已安装 Skill；不要读取项目测试文件，"
        "不要猜测测试预期，也不要输出隐藏思维过程。"
        "selected_skills 只记录本次实际采用的 Skill；skipped_skills 记录明确跳过的专业层；"
        "routing_reason 只写可审计的结构化理由。"
        "即使请求只需一个专业层，也要用 director_package 中的 N/A/空对象保持交接字段清楚。"
        f"{explicit_instruction}"
        f"\n\nSMOKE_ID: {case_id}\nUSER REQUEST:\n{case['request']}"
    )
    command = [
        "codex.cmd", "exec", "-c",
        (
            'model_providers.custom={name="OpenAI",requires_openai_auth=true,'
            'supports_websockets=false,wire_api="responses"}'
        ),
        "--ephemeral", "--skip-git-repo-check",
        "-s", "read-only", "-C", str(session_dir),
        "--output-schema", str(HERE / "live-response.schema.json"),
        "-o", str(final_path), "--json", "-",
    ]
    started = time.monotonic()
    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        input=prompt,
        timeout=900,
    )
    elapsed = round(time.monotonic() - started, 3)
    trace_path.write_text(completed.stdout, encoding="utf-8")
    (case_dir / "stderr.txt").write_text(completed.stderr, encoding="utf-8")
    final: dict[str, Any] | None = None
    parse_error = ""
    if final_path.exists():
        try:
            final = json.loads(final_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            parse_error = str(exc)
    actual_route = final.get("selected_skills", []) if final else []
    actual_status = final.get("final_status") if final else None
    record = {
        "id": case_id,
        "category": case["category"],
        "request": case["request"],
        "explicit_skill": case.get("explicit_skill"),
        "intended_route": case["intended_route"],
        "actual_route": actual_route,
        "expected_status": case["expected_status"],
        "actual_status": actual_status,
        "route_pass": actual_route == case["intended_route"],
        "status_pass": actual_status == case["expected_status"],
        "process_returncode": completed.returncode,
        "parse_error": parse_error,
        "elapsed_seconds": elapsed,
        "final_file": str(final_path),
    }
    (case_dir / "record.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return record


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cases", type=Path, default=HERE / "live-smoke-cases.json")
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--session-root", type=Path, required=True)
    parser.add_argument("--ids", nargs="*", default=[])
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    cases = load_cases(args.cases, set(args.ids))
    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.session_root.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.jobs)) as executor:
        futures = {
            executor.submit(run_case, case, args.output_dir, args.session_root): case["id"]
            for case in cases
        }
        for future in concurrent.futures.as_completed(futures):
            record = future.result()
            records.append(record)
            print(
                f"{record['id']}: route={'PASS' if record['route_pass'] else 'FAIL'} "
                f"status={'PASS' if record['status_pass'] else 'FAIL'} "
                f"rc={record['process_returncode']} {record['elapsed_seconds']}s",
                flush=True,
            )
    records.sort(key=lambda item: item["id"])
    summary = {
        "total": len(records),
        "route_pass": sum(record["route_pass"] for record in records),
        "status_pass": sum(record["status_pass"] for record in records),
        "process_pass": sum(record["process_returncode"] == 0 for record in records),
        "records": records,
    }
    (args.output_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({key: value for key, value in summary.items() if key != "records"}))
    return 0 if summary["process_pass"] == len(records) else 1


if __name__ == "__main__":
    raise SystemExit(main())
