# -*- coding: utf-8 -*-
"""proofofdone.acceptance — 产物验收：产物对拍引擎。

输入：判据集（criteria.py 产出）＋ 产物引用（本地文件 / 纯文本 / URL）。
输出：可解释验收报告——逐条判据核对、证据、结论，随交付走。
fail-closed：任何判据未通过或执行异常，结论一律 REJECT，不虚报完成。
"""
from __future__ import annotations

import tempfile
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional

from .criteria import CriteriaSet, CriterionResult

VERDICT_ACCEPT = "ACCEPT"
VERDICT_REJECT = "REJECT"


@dataclass
class ArtifactRef:
    """通用产物接口：本地文件路径、纯文本或 URL。"""
    kind: str            # "file" | "text" | "url"
    value: str           # 路径 / 文本内容 / URL
    name: str = ""       # 产物名称（可选，进报告）

    def __post_init__(self):
        if self.kind not in ("file", "text", "url"):
            raise ValueError("artifact kind must be file|text|url")


@dataclass
class AcceptanceReport:
    """可解释验收报告：结论、逐条核对、证据。只读不记账。"""
    task: str
    artifact: str
    verdict: str
    results: List[CriterionResult] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return self.verdict == VERDICT_ACCEPT

    def to_markdown(self) -> str:
        lines = [
            "# 验收报告",
            "- 任务：%s" % self.task,
            "- 产物：%s" % self.artifact,
            "- 结论：**%s**" % self.verdict,
            "",
            "| 判据 | 结果 | 证据 | 依据 |",
            "|---|---|---|---|",
        ]
        for r in self.results:
            lines.append("| %s | %s | %s | %s |" % (
                r.id, "PASS" if r.passed else "FAIL",
                r.evidence.replace("|", "\\|"), r.why))
        return "\n".join(lines) + "\n"


def _materialize(artifact: ArtifactRef, workdir: Path) -> Path:
    """把产物落成 workspace 内真实文件——验收对拍以落盘产物为准。"""
    if artifact.kind == "file":
        p = Path(artifact.value)
        if not p.is_file():
            raise FileNotFoundError("artifact file missing: %s" % p)
        return p.parent
    if artifact.kind == "url":
        target = workdir / "artifact_download"
        urllib.request.urlretrieve(artifact.value, target)  # noqa: S310 验收场景由调用方保证 URL 可信
        return target.parent
    # text：落盘成文件再按文件判
    target = workdir / "artifact_text.txt"
    target.write_text(artifact.value, encoding="utf-8")
    return target.parent


def accept(criteria: CriteriaSet, artifact: ArtifactRef,
           workspace: Optional[Path] = None) -> AcceptanceReport:
    """产物验收主入口：判据集 × 产物 → 可解释验收报告。"""
    report = AcceptanceReport(
        task=criteria.task,
        artifact=artifact.name or artifact.value[:80],
        verdict=VERDICT_REJECT,
    )
    with tempfile.TemporaryDirectory(prefix="proofofdone-") as td:
        ws = Path(workspace) if workspace else Path(td)
        root = _materialize(artifact, ws)
        report.results = criteria.evaluate(root)
    report.verdict = VERDICT_ACCEPT if all(r.passed for r in report.results) else VERDICT_REJECT
    return report
