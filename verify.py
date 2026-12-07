#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""proofofdone 一键自验入口（自验层三件之二，自用三件套）。

外部用户克隆本仓后运行：python3 verify.py
逐项核验 VERIFY.md 判据清单，全部 PASS 退出码 0，任一 FAIL 退出码 1。
零第三方依赖，仅 Python 标准库。
"""
import ast
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
REQUIRED = [
    "proofofdone/__init__.py", "proofofdone/criteria.py", "proofofdone/acceptance.py",
    "proofofdone/rework.py", "proofofdone/cli.py",
    "tests/test_criteria.py", "tests/test_acceptance.py", "tests/test_rework.py",
]
STDLIB_STDLIST = set(sys.stdlib_module_names)
LOCAL = {"proofofdone", "tests"}


def check_v1_environment():
    ok = sys.version_info >= (3, 8)
    return ok, "python %s" % sys.version.split()[0]


def check_v2_structure():
    missing = [f for f in REQUIRED if not (ROOT / f).exists()]
    return not missing, ("missing: %s" % missing) if missing else "三组件＋测试＋CLI 齐备"


def check_v3_tests():
    proc = subprocess.run(
        [sys.executable, "-m", "unittest", "discover", "-s", "tests"],
        capture_output=True, text=True, cwd=str(ROOT),
    )
    m = re.search(r"Ran (\d+) tests", proc.stderr)
    ran = int(m.group(1)) if m else 0
    ok = proc.returncode == 0 and ran >= 10
    return ok, "ran=%d rc=%d" % (ran, proc.returncode)


def check_v4_deps():
    bad = []
    for py in list(ROOT.glob("proofofdone/*.py")) + list(ROOT.glob("tests/*.py")):
        try:
            tree = ast.parse(py.read_text(encoding="utf-8"))
        except SyntaxError as e:
            bad.append("%s: syntax" % py.name)
            continue
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names = [node.module.split(".")[0]]
            for n in names:
                if n not in STDLIB_STDLIST and n not in LOCAL:
                    bad.append("%s: import %s" % (py.name, n))
    return not bad, ("non-stdlib: %s" % sorted(set(bad))) if bad else "仅标准库"


def check_v5_e2e():
    """V5 端到端：CLI 生成判据 → 验收一个不达标产物 → REJECT（退出码 1）。"""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        r1 = subprocess.run(
            [sys.executable, "-m", "proofofdone.cli", "criteria", "输出季度摘要", "-o", "c.json"],
            capture_output=True, text=True, cwd=str(ROOT),
        )
        if r1.returncode != 0 or not (ROOT / "c.json").exists():
            return False, "criteria step failed: %s" % (r1.stderr or r1.stdout)[-120:]
        (td / "summary.md").write_text("# 摘要\n（缺结论）", encoding="utf-8")
        r2 = subprocess.run(
            [sys.executable, "-m", "proofofdone.cli", "accept", "c.json",
             "--file", str(td / "summary.md")],
            capture_output=True, text=True, cwd=str(ROOT),
        )
        (ROOT / "c.json").unlink(missing_ok=True)
        rejected = r2.returncode == 1 and "REJECT" in r2.stdout
        return rejected, "e2e REJECT rc=%d" % r2.returncode


CHECKS = [
    ("V1", "运行环境 Python>=3.8", check_v1_environment),
    ("V2", "仓库结构完整", check_v2_structure),
    ("V3", "全量测试通过", check_v3_tests),
    ("V4", "零第三方依赖", check_v4_deps),
    ("V5", "CLI 端到端闭环", check_v5_e2e),
]


def main():
    print("=" * 56)
    print("proofofdone 自验（VERIFY.md v1.0）")
    print("=" * 56)
    all_ok = True
    for vid, name, fn in CHECKS:
        try:
            ok, evidence = fn()
        except Exception as e:
            ok, evidence = False, "%s: %s" % (type(e).__name__, e)
        all_ok &= ok
        print("[{}] {} — {} | {}".format("PASS" if ok else "FAIL", vid, name, evidence))
    print("=" * 56)
    print("结论：{}".format("全部 PASS，可信交付" if all_ok else "存在 FAIL，请按 REWORK_LOG.md 留痕回炉"))
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
