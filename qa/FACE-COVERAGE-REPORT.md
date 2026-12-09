# 面覆盖自动发现报告（2026-12-02 12:08:57）

> 零 LLM 只读扫描。判据=「Tools 里有生成器字面量、盘上有产物、但 round_daily 登记表里没有它」。登记表是唯一权威，本报告只做差集。

- 已登记面：44
- 扫描候选产物名：182
- 未登记且超 1 天：**3**
- 未登记但新鲜：1
- append-only 台账供料缺口：1
- 未登记且盘上无产物：50（其中**未解释 13**）

## 风险序（下一个会静默停更的面）

| 年龄 | 产物 | 最后写入 | 生成器 |
|---|---|---|---|
| 5.8 天 | `city-3d.html` | 2026-11-26 17:18 | build_run_page.py |
| 1.1 天 | `EVENTS-REPLAY-REPORT.md` | 2026-12-01 10:53 | events_replay.py |
| 1.1 天 | `RING-SIMILE-REPORT.md` | 2026-12-01 10:45 | ring_simile_audit.py |

## 未登记但新鲜（窗口内，观察）

- 0.5d `run.html` <= build_run_page.py

## append-only 台账供料缺口

> 按上游事件增长，不是按日重建的确定性面——本表只报事实与上游，不自动重建（重建会写假行）。年龄大＝该线上游已停产。

| 静默 | 台账 | 最后追加 | 生成器 |
|---|---|---|---|
| 0.5 天 | `proposals.jsonl` | 2026-12-02 00:01 | build_city_proposals.py, evolve_citizen.py, political_redline.py |

## 盘上无产物候选（已归因）

> 归因只解释「为什么不落盘」，不改判据。**unexplained 非零＝真缺口，必须人看**；新候选落不进任何一类就会出现在这里。

- 分类计数：external-readonly=2／inert-input=32／placeholder=3／unexplained=13

### unexplained（真缺口）

| 候选 | 生成器 |
|---|---|
| `ALERT.md` | watchdog.py |
| `QUALITY-ALERT.md` | quality_sentinel.py |
| `agent-loop.json` | city_agents.py, city_bridge_export.py |
| `city-bridge.json` | city_agents.py, city_bridge_export.py |
| `corpus-reflect-backup.json` | optimize_corpus.py |
| `cursor.json` | selftest_pipeline.py |
| `echo.jsonl` | selftest_pipeline.py |
| `holidays.txt` | resource_policy.py |
| `obs.jsonl` | selftest_pipeline.py |
| `opening-skeletons-v2.txt` | evolve_citizen.py |
| `origin-matrix.json` | origin_matrix.py |
| `places.json` | city_agents.py |
| `residents-street.json` | city_bridge_export.py |

