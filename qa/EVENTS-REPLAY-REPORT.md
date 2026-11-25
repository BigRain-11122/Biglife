# 事件流回放验收报告（events → vitals）

- 生成器：Tools/events_derive.py → events/YYYY-MM.jsonl（可重建数据面）
- 回放器：Tools/events_replay.py（本次运行）
- 生成时间：2026-11-24 11:50:18
- 事件总数：105662｜居民卡：10111｜回放居民：10111
- schema 错误：0｜回放-卡片不一致：87
- 判定：FAIL

## 校验口径
逐居民比对：年轮条数=卡「年轮 N 圈」、末次年轮日期、关系对端集合、家户号。

## 不一致样例
- C-00039: ring_count 0 != 12
- C-00063: ring_count 0 != 13
- C-00088: ring_count 0 != 11
- C-00099: ring_count 0 != 11
- C-00234: ring_count 0 != 10
- C-00302: ring_count 0 != 7
- C-00304: ring_count 0 != 9
- C-00305: ring_count 0 != 10
- C-00315: ring_count 0 != 9
- C-00324: ring_count 0 != 9
- C-00359: ring_count 0 != 7
- C-00396: ring_count 0 != 6
- C-00403: ring_count 0 != 9
- C-00404: ring_count 0 != 9
- C-00444: ring_count 0 != 9
- C-00447: ring_count 0 != 9
- C-00451: ring_count 0 != 9
- C-00458: ring_count 0 != 9
- C-00459: ring_count 0 != 6
- C-00460: ring_count 0 != 7
