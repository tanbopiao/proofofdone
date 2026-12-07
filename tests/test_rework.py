# -*- coding: utf-8 -*-
import tempfile
import unittest
from pathlib import Path

from proofofdone import ReworkLog, ReworkRecord, negative_criteria, MODE_CRITERION


class TestRework(unittest.TestCase):
    def test_append_and_parse(self):
        with tempfile.TemporaryDirectory() as td:
            log = ReworkLog(Path(td) / "REWORK_LOG.md")
            log.append(ReworkRecord("", "首跑FAIL", "V5 依赖误报", MODE_CRITERION,
                                    "收窄判据口径", "V5 改为引擎本体零依赖"))
            log.append(ReworkRecord("", "二跑FAIL", "路径笔误", "logic", "修 Path 拼接"))
            entries = log.entries()
            self.assertEqual(len(entries), 2)
            self.assertEqual(entries[0].mode, MODE_CRITERION)
            self.assertEqual(entries[1].mode, "logic")
            # 只追加不改写：两条都在文件里
            text = (Path(td) / "REWORK_LOG.md").read_text(encoding="utf-8")
            self.assertIn("首跑FAIL", text)
            self.assertIn("二跑FAIL", text)

    def test_negative_criteria_extraction(self):
        recs = [ReworkRecord("2026-12-07", "口径过宽", "全仓当引擎", MODE_CRITERION,
                             "收窄", "零依赖只看引擎本体")]
        out = negative_criteria(recs)
        self.assertEqual(len(out), 1)
        self.assertIn("零依赖", out[0])

    def test_bad_mode(self):
        with self.assertRaises(ValueError):
            ReworkRecord("d", "t", "s", "unknown_mode", "a")


if __name__ == "__main__":
    unittest.main()
