# REWORK LOG · 回炉记录（proofofdone）

> 自验层三件之三。失败必留痕、下次不踩：任何一次 verify FAIL 或缺陷，修复后在此追加一条回炉记录（只追加，不改写历史）。

## 记录格式

```
### [日期] 一句话标题
- 现象：FAIL 项 / 缺陷表现
- 根因：失败模式归类（environment / structure / logic / criterion_itself）
- 回炉动作：改了什么
- 判据增量：VERIFY.md 新增或修订了哪条
```

## 回炉记录

### [2026-12-07] 首轮测试三处失败回炉
- 现象：`test_file_exists_pass_and_fail` AttributeError；`test_rework` ImportError（MODE_CRITERION 未导出）；`test_reject_fail_closed` 误判 ACCEPT
- 根因：logic——测试把 str 当 Path 取 parent；`__init__.py` 漏导出 `MODE_CRITERION`；REJECT 样本文本「（没写结论）」本身包含判据关键词「结论」，样本自证通过
- 回炉动作：修测试路径拼接；补导出常量；REJECT 样本改为不含关键词文本
- 判据增量：无新增判据；教训已入「负向真值」——验收样本不得包含自身判据的关键词
- 复核：复跑 13 用例全绿，`python3 verify.py` 五项全 PASS

## 修订记录

- 2026-12-07 v1.0：初版。
