# -*- coding: utf-8 -*-
import tempfile
import unittest
from pathlib import Path

from proofofdone import CriteriaSet, Criterion, ArtifactRef, accept


def _cs():
    cs = CriteriaSet(task="输出摘要文件")
    cs.add(Criterion("C1", "file_exists", "文件落盘", {"path": "out.md"}))
    cs.add(Criterion("C2", "file_contains", "含结论段", {"path": "out.md", "text": "结论"}))
    return cs


class TestAcceptance(unittest.TestCase):
    def test_accept_green(self):
        with tempfile.TemporaryDirectory() as td:
            Path(td, "out.md").write_text("# 报告\n结论：完成", encoding="utf-8")
            report = accept(_cs(), ArtifactRef("file", str(Path(td, "out.md")), "摘要"))
            self.assertTrue(report.passed)
            self.assertEqual(report.verdict, "ACCEPT")
            self.assertIn("ACCEPT", report.to_markdown())

    def test_reject_fail_closed(self):
        with tempfile.TemporaryDirectory() as td:
            Path(td, "out.md").write_text("# 报告\n待补内容", encoding="utf-8")
            report = accept(_cs(), ArtifactRef("file", str(Path(td, "out.md"))))
            self.assertFalse(report.passed)
            self.assertEqual([r.id for r in report.results if not r.passed], ["C2"])
            self.assertIn("FAIL", report.to_markdown())

    def test_missing_artifact_raises(self):
        with self.assertRaises(FileNotFoundError):
            accept(_cs(), ArtifactRef("file", "/nonexistent/nope.md"))

    def test_text_artifact(self):
        cs = CriteriaSet(task="t")
        cs.add(Criterion("C1", "text_contains", "d", {"text": "", "needle": "done"}))
        # text 产物落盘后按文件判，text 判据参数里 text 为空串恒过；改用文件判据验证 text 产物
        cs2 = CriteriaSet(task="t2")
        cs2.add(Criterion("C1", "file_contains", "d", {"path": "artifact_text.txt", "text": "done"}))
        report = accept(cs2, ArtifactRef("text", "all done, signed."))
        self.assertTrue(report.passed)

    def test_bad_kind(self):
        with self.assertRaises(ValueError):
            ArtifactRef("database", "x")


if __name__ == "__main__":
    unittest.main()
