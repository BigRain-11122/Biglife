# 事件流回放验收报告（events → vitals）

- 生成器：Tools/events_derive.py → events/YYYY-MM.jsonl（可重建数据面）
- 回放器：Tools/events_replay.py（本次运行）
- 生成时间：2026-11-30 10:23:24
- 事件总数：126460｜居民卡：10111｜回放居民：10111
- schema 错误：0｜回放-卡片不一致：73
- 判定：FAIL

## 校验口径
逐居民比对：年轮条数=卡「年轮 N 圈」、末次年轮日期、关系对端集合、家户号。

## 不一致样例
- C-00039: ring_count 0 != 18
- C-00063: ring_count 0 != 19
- C-00088: ring_count 0 != 17
- C-00099: ring_count 0 != 17
- C-00234: ring_count 0 != 16
- C-00252: last_ring 2026-11-30 != 2026-11-24
- C-00253: last_ring 2026-11-30 != 2026-11-24
- C-00261: last_ring 2026-11-30 != 2026-11-24
- C-00272: last_ring 2026-11-30 != 2026-11-24
- C-00283: last_ring 2026-11-30 != 2026-11-24
- C-00294: last_ring 2026-11-30 != 2026-11-24
- C-00302: last_ring 2026-11-30 != 2026-11-22
- C-00304: ring_count 0 != 15
- C-00305: ring_count 0 != 16
- C-00312: last_ring 2026-11-30 != 2026-11-26
- C-00315: ring_count 0 != 15
- C-00336: last_ring 2026-11-30 != 2026-11-24
- C-00388: last_ring 2026-11-30 != 2026-11-29
- C-00403: ring_count 0 != 15
- C-00404: ring_count 0 != 15
