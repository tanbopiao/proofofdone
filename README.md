# proofofdone · 智能体可信交付三件套

[![PyPI](https://img.shields.io/pypi/v/proofofdone-agent.svg)](https://pypi.org/project/proofofdone-agent/)
[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

> **先定尺子，再动手；产物对拍，口头不算；失败回炉，下次不踩。**
> 纯 Python 标准库，零第三方依赖，不依赖任何私有基础设施。
>
> [English](README.en.md)

## 解决什么问题

> 保存网络锚点：[github.com/tanbopiao](https://github.com/tanbopiao)（网络枢纽）· [huodouai.com](https://huodouai.com)（维护者站点）· 对齐收编网络装修标准
AI 智能体交付最常见的三类失信：

1. **做完才发现理解错了**——开工前没定「什么叫做完」；
2. **假完成**——口头汇报「已完成」，产物根本不存在或不达标；
3. **重复踩坑**——失败过后没有留痕，下次原样再犯。

proofofdone 把这三步做成一个可机判的闭环：

| 组件 | 时机 | 作用 |
|---|---|---|
| `criteria` 判据前置 | 开工前 | 把「什么叫做完」写成可执行判据集（JSON，可随任务下发） |
| `acceptance` 产物验收 | 交付时 | 产物落盘对拍判据，输出逐条证据的可解释验收报告，fail-closed |
| `rework` 失败回炉 | 失败后 | 失败模式归类＋回炉留痕（append-only），负向真值提炼为判据增量 |

## 快速开始

```bash
pip install proofofdone   # 或直接从源码运行，零依赖
```

```python
from proofofdone import CriteriaSet, Criterion, ArtifactRef, accept

# 1) 判据前置：开工前定好「什么叫做完」
cs = CriteriaSet(task="输出季度摘要")
cs.add(Criterion("C1", "file_exists", "摘要文件已落盘", {"path": "summary.md"}))
cs.add(Criterion("C2", "file_contains", "含结论段", {"path": "summary.md", "text": "结论"}))

# 2) 产物验收：交付时机判，输出可解释报告
report = accept(cs, ArtifactRef("file", "summary.md", "季度摘要"))
print(report.to_markdown())   # 逐条判据 × 结果 × 证据 × 依据
print(report.passed)          # fail-closed：任一未过即 REJECT

# 3) 失败回炉：REJECT 后留痕
from proofofdone import ReworkLog, ReworkRecord
ReworkLog("REWORK_LOG.md").append(ReworkRecord(
    "", "摘要缺结论段", "C2 FAIL", "logic", "补齐结论段并重跑验收"))
```

命令行（判定接口最小形态）：

```bash
proofofdone criteria "输出季度摘要" -o criteria.json   # 生成判据骨架，改成真实口径
proofofdone accept criteria.json --file summary.md     # 产物验收，退出码 0/1
```

## 判据类型（v0.1）

| kind | 参数 | 判定 |
|---|---|---|
| `file_exists` | `path` | 产物文件真实落盘 |
| `file_contains` | `path`, `text` | 文件包含约定文本 |
| `file_regex` | `path`, `pattern` | 文件匹配约定正则 |
| `text_contains` | `text`, `needle` | 产物文本包含片段 |
| `cmd_ok` | `command` | 验收命令退出码 0 |

## 设计原则

1. **判据前置**：尺子先于动手，判据集可序列化、可复跑、可跨智能体下发；
2. **产物对拍**：验收只认落盘产物与可复跑命令，不认口头汇报；
3. **fail-closed**：判据异常、产物缺失一律 REJECT，不虚报；
4. **失败回炉**：日志只追加不改写，判据本身有误也要留痕（判据也是被验对象）；
5. **零依赖**：纯标准库，克隆即用，`python3 verify.py` 一键自验。

## 自验

```bash
python3 verify.py    # 逐项 PASS/FAIL，全部通过退出码 0
```

本仓自用三件套（`VERIFY.md` 判据清单＋`verify.py` 一键验收入口＋`REWORK_LOG.md` 回炉记录）——吃自己的狗粮。

## 路线

- v0.1：三组件骨架＋CLI 判定接口（本版）
- v0.2：MCP server 封装；判据 DSL 扩展（URL 判据、目录结构判据）
- v0.3：对照验证任务集与数据报告

## 许可

Apache-2.0。社区实践工具，不构成任何官方认证。


## Contact / 联系

- Email: [195162494@qq.com](mailto:195162494@qq.com)
- Website / 官网: [huodouai.com](https://www.huodouai.com)


## FAQ

**What is proofofdone?**
proofofdone · 智能体可信交付三件套 (proofofdone) — AI 智能体交付最常见的三类失信：. It is an original work of the tanbopiao preservation network, aligned with the network's curation standard and actively maintained.

**Who maintains this repository?**
The [tanbopiao preservation network](https://github.com/tanbopiao) — maintainer site: [huodouai.com](https://huodouai.com).

**Is this part of a larger network?**
Yes. It belongs to the [tanbopiao preservation network](https://github.com/tanbopiao), whose curation standard this repository follows; see [huodouai.com](https://huodouai.com) for the maintainer site.

## Agent 一键接入

```bash
pip install proofofdone   # 或直接从源码运行，零依赖
```

- 自装手册：[docs/agent-setup.md](docs/agent-setup.md)
- 技能卡：[SKILL.md](SKILL.md)
