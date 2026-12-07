# -*- coding: utf-8 -*-
"""proofofdone.criteria — 判据前置：先定尺子，再动手。

任务开工前把「什么叫做完」写成可执行判据集（CriteriaSet），
完工后同一套判据直接机判，口头汇报不算数。
判据集可 JSON 序列化，随任务下发，跨智能体、跨机器可复跑。
"""
from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

# 支持的判据类型（v0.1）
KIND_FILE_EXISTS = "file_exists"
KIND_FILE_CONTAINS = "file_contains"
KIND_FILE_REGEX = "file_regex"
KIND_TEXT_CONTAINS = "text_contains"
KIND_CMD_OK = "cmd_ok"
SUPPORTED_KINDS = (
    KIND_FILE_EXISTS, KIND_FILE_CONTAINS, KIND_FILE_REGEX,
    KIND_TEXT_CONTAINS, KIND_CMD_OK,
)


class CriteriaError(ValueError):
    """判据定义不合法。"""


@dataclass
class Criterion:
    """一条可执行完成判据。"""
    id: str
    kind: str
    description: str
    params: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self):
        if self.kind not in SUPPORTED_KINDS:
            raise CriteriaError("unknown kind %r, supported: %s" % (self.kind, ",".join(SUPPORTED_KINDS)))
        if not self.id:
            raise CriteriaError("criterion id required")

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CriterionResult:
    """单条判据的判定结果：结论＋证据＋为什么。"""
    id: str
    passed: bool
    evidence: str
    why: str  # 可解释：这条为什么这么判


@dataclass
class CriteriaSet:
    """一组判据：任务开工前定好，完工后机判。"""
    task: str
    criteria: List[Criterion] = field(default_factory=list)

    def add(self, criterion: Criterion) -> "CriteriaSet":
        self.criteria.append(criterion)
        return self

    def to_json(self) -> str:
        return json.dumps({"task": self.task,
                           "criteria": [c.to_dict() for c in self.criteria]},
                          ensure_ascii=False, indent=2)

    @classmethod
    def from_json(cls, text: str) -> "CriteriaSet":
        data = json.loads(text)
        return cls(task=data["task"],
                   criteria=[Criterion(**c) for c in data["criteria"]])

    def write(self, path: Path) -> Path:
        path.write_text(self.to_json(), encoding="utf-8")
        return path

    @classmethod
    def load(cls, path: Path) -> "CriteriaSet":
        return cls.from_json(Path(path).read_text(encoding="utf-8"))

    # ---------- 判定 ----------

    def evaluate(self, workspace: Optional[Path] = None) -> List[CriterionResult]:
        """逐条机判。workspace 为文件类判据的根目录；文本类判据不依赖它。"""
        ws = Path(workspace) if workspace else Path.cwd()
        return [self._evaluate_one(c, ws) for c in self.criteria]

    def _evaluate_one(self, c: Criterion, ws: Path) -> CriterionResult:
        try:
            if c.kind == KIND_FILE_EXISTS:
                return self._file_exists(c, ws)
            if c.kind == KIND_FILE_CONTAINS:
                return self._file_contains(c, ws)
            if c.kind == KIND_FILE_REGEX:
                return self._file_regex(c, ws)
            if c.kind == KIND_TEXT_CONTAINS:
                return self._text_contains(c)
            if c.kind == KIND_CMD_OK:
                return self._cmd_ok(c, ws)
        except CriteriaError:
            raise
        except Exception as e:  # 判据执行异常按未通过留证，不静默
            return CriterionResult(c.id, False, "%s: %s" % (type(e).__name__, e),
                                   "判据执行异常，按未通过处理")
        raise CriteriaError("unhandled kind %r" % c.kind)

    @staticmethod
    def _read(p: Path) -> str:
        if not p.is_file():
            raise FileNotFoundError(str(p))
        return p.read_text(encoding="utf-8", errors="replace")

    def _file_exists(self, c: Criterion, ws: Path) -> CriterionResult:
        p = ws / c.params["path"]
        ok = p.is_file()
        return CriterionResult(c.id, ok, "path=%s exists=%s" % (p, ok),
                               "产物文件必须真实落盘，口头汇报不算数")

    def _file_contains(self, c: Criterion, ws: Path) -> CriterionResult:
        p = ws / c.params["path"]
        text = self._read(p)
        needle = c.params["text"]
        ok = needle in text
        return CriterionResult(c.id, ok, "path=%s hit=%s" % (p, ok),
                               "文件内容须包含约定文本片段")

    def _file_regex(self, c: Criterion, ws: Path) -> CriterionResult:
        p = ws / c.params["path"]
        text = self._read(p)
        pattern = c.params["pattern"]
        m = re.search(pattern, text)
        return CriterionResult(c.id, m is not None,
                               "path=%s match=%s" % (p, bool(m)),
                               "文件内容须匹配约定正则")

    def _text_contains(self, c: Criterion) -> CriterionResult:
        text = c.params["text"]
        needle = c.params["needle"]
        ok = needle in text
        return CriterionResult(c.id, ok, "needle_hit=%s" % ok,
                               "产物文本须包含约定片段")

    def _cmd_ok(self, c: Criterion, ws: Path) -> CriterionResult:
        cmd = c.params["command"]
        proc = subprocess.run(cmd, cwd=str(ws), capture_output=True, text=True)
        ok = proc.returncode == 0
        tail = (proc.stdout + proc.stderr).strip()[-160:]
        return CriterionResult(c.id, ok, "cmd=%s rc=%d out=%r" % (" ".join(cmd), proc.returncode, tail),
                               "验收命令须以退出码 0 结束")
