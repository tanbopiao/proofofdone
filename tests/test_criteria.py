# -*- coding: utf-8 -*-
import json
import tempfile
import unittest
from pathlib import Path

from proofofdone import CriteriaSet, Criterion, CriteriaError


class TestCriteria(unittest.TestCase):
    def test_roundtrip_json(self):
        cs = CriteriaSet(task="写周报")
        cs.add(Criterion("C1", "file_exists", "周报落盘", {"path": "weekly.md"}))
        cs2 = CriteriaSet.from_json(cs.to_json())
        self.assertEqual(cs2.task, "写周报")
        self.assertEqual(cs2.criteria[0].kind, "file_exists")

    def test_unknown_kind_rejected(self):
        with self.assertRaises(CriteriaError):
            Criterion("X", "mind_read", "不支持的判据", {})

    def test_file_exists_pass_and_fail(self):
        cs = CriteriaSet(task="t")
        cs.add(Criterion("C1", "file_exists", "d", {"path": "a.txt"}))
        with tempfile.TemporaryDirectory() as td:
            Path(td, "a.txt").write_text("x", encoding="utf-8")
            self.assertTrue(cs.evaluate(Path(td))[0].passed)
            self.assertFalse(cs.evaluate(Path(td).parent)[0].passed)

    def test_file_contains_and_regex(self):
        cs = CriteriaSet(task="t")
        cs.add(Criterion("C1", "file_contains", "d", {"path": "a.txt", "text": "结论"}))
        cs.add(Criterion("C2", "file_regex", "d", {"path": "a.txt", "pattern": r"\d+元"}))
        with tempfile.TemporaryDirectory() as td:
            Path(td, "a.txt").write_text("结论：共 42元", encoding="utf-8")
            res = {r.id: r for r in cs.evaluate(Path(td))}
            self.assertTrue(res["C1"].passed)
            self.assertTrue(res["C2"].passed)

    def test_text_contains(self):
        cs = CriteriaSet(task="t")
        cs.add(Criterion("C1", "text_contains", "d", {"text": "hello world", "needle": "world"}))
        self.assertTrue(cs.evaluate()[0].passed)

    def test_cmd_ok(self):
        cs = CriteriaSet(task="t")
        cs.add(Criterion("C1", "cmd_ok", "d", {"command": ["python3", "-c", "pass"]}))
        cs.add(Criterion("C2", "cmd_ok", "d", {"command": ["python3", "-c", "import sys;sys.exit(3)"]}))
        res = {r.id: r for r in cs.evaluate()}
        self.assertTrue(res["C1"].passed)
        self.assertFalse(res["C2"].passed)
        self.assertIn("rc=3", res["C2"].evidence)

    def test_load_write_file(self):
        cs = CriteriaSet(task="t")
        cs.add(Criterion("C1", "file_exists", "d", {"path": "x"}))
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "c.json"
            cs.write(p)
            self.assertEqual(CriteriaSet.load(p).task, "t")
            json.loads(p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
