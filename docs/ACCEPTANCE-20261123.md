# 产线闭环验收报告 · 2026-11-23

> 结论：**通过（PASS）**。写入率 10% → 91%，5 套自检 19 个用例全绿，
> 两道自审（净增核验 / 今日年轮巡检）均为 PASS。

## 一、被验收的缺陷

| 项 | 内容 |
|---|---|
| 现象 | 每日产出成功率 11-20 97% → 11-21 24% → 11-22 18% → 11-23 11%（我改提示词后 5%） |
| 真因 | 42 张 GM 卡只有人设头（无 `**年轮**` 无 `**进化**`），`add_ring()` 三条插入分支全不匹配 → 每席 `entry did not land` 退席；退席不推进游标 → 这些卡永久停在 fresh 队头（按 id 升序），把每轮 40 席里的 36 席占死 |
| 判据 | 复刻一轮：40 席 → 36 席 entry-not-landed → 只写 3 条 |
| 误区 | 我先把「日志里没有拒稿记录」读成「没生成」。实际是观测盲区：`produce_pump` 只保存子进程 tail 的末 2 行 |

## 二、修复清单

1. `Tools/evolve_citizen.py` · `add_ring()`：新增「既无年轮也无进化」分支，按全库规范补出两段
2. `Tools/fix_ring_title_glue.py`（新增）：修 `**年轮**- 2026-…` 标题粘连（31 张），这种形态会让所有按行匹配的判据失明
3. `Tools/selftest_pipeline.py`（新增）：六故障注入 + 三回归用例
4. `Tools/selftest_seat_fuse.py`：假实现补 `cid` 形参（该自检此前一直以 TypeError 假绿）

## 三、验收矩阵

### 3.1 故障注入（零 GPU / 零网络 / 临时目录）

| # | 用例 | 判据 | 结果 |
|---|---|---|---|
| F1 | 坏游标（两份 JSON 粘连） | 自愈出第一份 + 文件修好 + 留损坏件 | PASS |
| F2 | 僵尸锁 | 死锁判陈旧可接管 / 新锁让路 / 释放无残留 | PASS |
| F3 | 断 ollama | 探测返 False 且 2.1s 内返回（不挂死） | PASS |
| F4 | BOM 策略 | 带 BOM 的 batch-policy.json 读出 20 | PASS |
| F5 | 空池 | due=[] 且不抛异常 | PASS |
| F6 | 并发双写 | 4 进程同写 → 文件合法 JSON、零残留 tmp | PASS |

### 3.2 回归（本次缺陷的出生地）

| # | 用例 | 判据 | 结果 |
|---|---|---|---|
| R1 | 无年轮无进化的卡 | 补段返回 True、两段齐全、同日二次被拒且零写入 | PASS |
| R2 | 标题粘连卡 | 修复后断行、同日幂等闸看得见 | PASS |
| R3 | 队头死锁 | 已写今日环的不进 due、游标自愈到明天 | PASS |
| R4 | 今天只写了反思 | 不得判成「今天已写年轮」；年轮仍能写入，反思段不受影响 | PASS |

### 3.3 既有自检（防回归）

| 套件 | 结果 |
|---|---|
| `selftest_add_ring.py` | PASS（0 fail） |
| `selftest_seat_fuse.py` | PASS（0 fail） |
| `selftest_vram_gate.py` | PASS（0 fail） |
| `selftest_meet`（`--selftest-meet`） | PASS 7/7 |

### 3.4 产线实测（21:33 轮）

```
pump batch 1..5: wrote=36/36/36/32/35  due=40/40/40/32/40  rc=0
合计 175 / 192 = 91.1%（修前同口径 4/40 = 10%）
```

### 3.5 自审两道

```
ring_batch_audit       verdict: PASS (written=4 全部落卡净增)
ring_lint --today-only rings=2470 coded=0 pre=0 post=0 | verdict=PASS
```

### 3.6 自动化闸门（防再次腐烂）

`Tools/produce_pump.py` 每天首个窗口先跑一次本套件，结果落
`state/preflight.json`，日志一行 `preflight selftest_pipeline: PASS/FAIL rc=N`。
**只留痕不拦线**：自检红了要有人看，但不许让自检自身的误报把城市停掉。

实测：`[2026-11-23 23:35:48] preflight selftest_pipeline: PASS rc=0`

## 四、复现命令

```
python -X utf8 Tools/selftest_pipeline.py
python -X utf8 Tools/selftest_add_ring.py
python -X utf8 Tools/selftest_seat_fuse.py
python -X utf8 Tools/selftest_vram_gate.py
python -X utf8 Tools/evolve_citizen.py --selftest-meet
python -X utf8 Tools/evolve_citizen.py --batch 20 --audit-due
python -X utf8 Tools/ring_batch_audit.py
python -X utf8 Tools/ring_lint.py --today-only
```

## 五、遗留与风险

1. **今日覆盖率 48.5%（23:35）**：修好后每批 36/40 稳定推进，按 1850 条/小时，全城 1 万人一天内可跑完；今日不满是欠账不是故障。
2. **残余 4/40 退席**：属质量闸正常拒写（模板/复读/开口撞车），不是结构性缺陷；若某天升到两位数需复查。
3. **`_ringed_today` 已改为只在 `**年轮**` 段内判**（R4 用例守门）：反思行与年轮行同格式，此前「今天先被反思」的卡会被误判成已写、静默丢一条覆盖（实测 2 张）。
4. **`Tools/_alive_check.py`** 处于「已 add 但工作区已删」的陈旧暂存态，不影响生产。
