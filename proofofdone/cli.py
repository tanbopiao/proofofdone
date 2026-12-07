# -*- coding: utf-8 -*-
"""proofofdone.cli — 验收判定接口脚手架（命令行形态）。

用法：
  proofofdone criteria "任务描述" -o criteria.json     # 判据前置：交互式生成判据骨架
  proofofdone accept criteria.json --file 产物路径      # 产物验收：输出 Markdown 报告
  proofofdone accept criteria.json --text "产物文本"    # 文本产物验收

MCP 封装与托管判定接口在 v0.2 提供；本 CLI 即判定接口的最小可运行形态。
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .criteria import CriteriaSet, Criterion
from .acceptance import ArtifactRef, accept


def _build_default_criteria(task: str) -> CriteriaSet:
    """判据骨架：给出任务后先落三条起步判据（存在/内容/可验），由使用者改成真实口径。"""
    cs = CriteriaSet(task=task)
    cs.add(Criterion("C1", "file_exists", "产物文件已落盘", {"path": "OUTPUT.md"}))
    cs.add(Criterion("C2", "file_contains", "产物包含任务关键词段落", {"path": "OUTPUT.md", "text": task[:12]}))
    cs.add(Criterion("C3", "cmd_ok", "验收命令通过（替换为真实口径）", {"command": ["python3", "-c", "pass"]}))
    return cs


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="proofofdone")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p1 = sub.add_parser("criteria", help="判据前置：生成判据集骨架")
    p1.add_argument("task")
    p1.add_argument("-o", "--out", default="criteria.json")

    p2 = sub.add_parser("accept", help="产物验收：判据集 × 产物 → 验收报告")
    p2.add_argument("criteria", help="判据集 JSON 路径")
    g = p2.add_mutually_exclusive_group(required=True)
    g.add_argument("--file", help="产物文件路径")
    g.add_argument("--text", help="产物文本")
    p2.add_argument("--name", default="", help="产物名称")

    args = ap.parse_args(argv)

    if args.cmd == "criteria":
        cs = _build_default_criteria(args.task)
        Path(args.out).write_text(cs.to_json(), encoding="utf-8")
        print("判据骨架已写入 %s（请把三条起步判据改成真实口径再开工）" % args.out)
        return 0

    cs = CriteriaSet.load(Path(args.criteria))
    artifact = ArtifactRef("file", args.file, args.name) if args.file else ArtifactRef("text", args.text, args.name)
    report = accept(cs, artifact)
    print(report.to_markdown())
    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
