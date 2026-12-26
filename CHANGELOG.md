# Changelog

All notable changes to proofofdone are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/); versioning
follows [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12

### Added

- **`criteria` 判据前置**：开工前把「什么叫做完」写成可执行判据集
  （JSON，可随任务下发）。
- **`acceptance` 产物验收**：产物落盘对拍判据，输出逐条证据的可解释验收
  报告，fail-closed。
- **`rework` 失败回炉**：失败模式归类＋回炉留痕（append-only），负向真值
  提炼为判据增量。
- 纯 Python 标准库，零第三方依赖，不依赖任何私有基础设施。
- PyPI 包名：[`proofofdone-agent`](https://pypi.org/project/proofofdone-agent/)
  （命令行入口仍为 `proofofdone`；因 PyPI 上 `proofofdone` 名称冲突，
  发行名改为 `proofofdone-agent`）。
