# -*- coding: utf-8 -*-
"""proofofdone.rework — 失败回炉：失败必留痕，下次不踩。

验收 REJECT 或执行失败后，把失败模式归类、回炉动作与判据增量
追加进回炉日志（append-only，不改写历史）；负向真值沉淀为可复用判据。
"""
from __future__ import annotations

import datetime
import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional

# 失败模式归类（v0.1）
MODE_ENVIRONMENT = "environment"        # 环境/依赖不符
MODE_STRUCTURE = "structure"            # 结构缺失/路径不对
MODE_LOGIC = "logic"                    # 实现逻辑缺陷
MODE_CRITERION = "criterion_itself"     # 判据本身有误（口径错、过宽过窄）
MODES = (MODE_ENVIRONMENT, MODE_STRUCTURE, MODE_LOGIC, MODE_CRITERION)

_HEADING = re.compile(r"^### \[(?P<date>[\d-]+)\] (?P<title>.+)$", re.M)


@dataclass
class ReworkRecord:
    date: str
    title: str
    symptom: str
    mode: str
    action: str
    criterion_delta: str = ""

    def __post_init__(self):
        if self.mode not in MODES:
            raise ValueError("mode must be one of %s" % ", ".join(MODES))


def _render(rec: ReworkRecord) -> str:
    return (
        "### [%s] %s\n- 现象：%s\n- 根因：%s\n- 回炉动作：%s\n- 判据增量：%s\n" % (
            rec.date, rec.title, rec.symptom, rec.mode, rec.action,
            rec.criterion_delta or "（无）")
    )


class ReworkLog:
    """Markdown 回炉日志：只追加，不改写历史。"""

    def __init__(self, path: Path):
        self.path = Path(path)

    def append(self, rec: ReworkRecord, _now: Optional[datetime.datetime] = None) -> None:
        if not rec.date:
            rec.date = (_now or datetime.datetime.now()).strftime("%Y-%m-%d")
        block = _render(rec)
        if self.path.exists():
            text = self.path.read_text(encoding="utf-8")
            marker = "## 修订记录"
            if marker in text:
                head, tail = text.split(marker, 1)
                text = head.rstrip("\n") + "\n\n" + block + "\n## 修订记录" + tail
            else:
                text = text.rstrip("\n") + "\n\n" + block
        else:
            text = "# REWORK LOG · 回炉记录\n\n## 回炉记录\n\n" + block
        self.path.write_text(text, encoding="utf-8")

    def entries(self) -> List[ReworkRecord]:
        """把日志解析回结构化记录（供统计与负向真值提炼）。"""
        if not self.path.exists():
            return []
        text = self.path.read_text(encoding="utf-8")
        heads = list(_HEADING.finditer(text))
        out: List[ReworkRecord] = []
        for i, h in enumerate(heads):
            body = text[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(text)]
            kv = dict(re.findall(r"^- (现象|根因|回炉动作|判据增量)：(.*)$", body, re.M))
            mode = kv.get("根因", "").strip()
            out.append(ReworkRecord(
                date=h.group("date"), title=h.group("title"),
                symptom=kv.get("现象", "").strip(),
                mode=mode if mode in MODES else MODE_LOGIC,
                action=kv.get("回炉动作", "").strip(),
                criterion_delta=kv.get("判据增量", "").strip(),
            ))
        return out


def negative_criteria(entries: List[ReworkRecord]):
    """负向真值提炼：历史回炉里根因为「判据本身有误」的教训 →
    建议下次任务判据集追加的反向判据（返回描述文本，v0.1 不自动生成可执行判据）。"""
    return ["复核判据口径：%s（源自回炉记录《%s》）" % (e.criterion_delta or e.symptom, e.title)
            for e in entries if e.mode == MODE_CRITERION]
