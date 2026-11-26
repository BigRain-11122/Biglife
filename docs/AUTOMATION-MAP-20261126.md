# 自动化任务总表（BigLife × 硅基城市，2026-11-26 收口）

> CEO 令：「自己决策 自己自动化推进，建立好自动化任务」。
> 本表=当前在跑/已接线的全部自动化，**每条都给实证位置**（日志行/文件/任务名），
> 不许用「应该会跑」当结论。

## 一、BigLife 居民产线（本机 S4U 车道）

| 任务 | 频率 | 干什么 | 实证 |
|---|---|---|---|
| `BigLife-OSLoop` → `produce_pump.py` | 10 分钟触发，窗内连跑 7-9 分钟 | 年轮批（夜窗 8 段并发）＋ 收尾面 | `state/resident-loop.log` 的 `pump batch/done` |
| ├ 收尾: commit / export / viz_export / **city_bridge** | 每批 written>0 即后台线程跑 | 提交卡面、导出 today-rings、重建 city-viz.json、重建 city-bridge.json | 日志 `pump commit: ok (batch-N)` / `pump city_bridge rc=0` |
| ├ reconcile | 空批时 | 缺口强制补产 | `reconcile: forced pass ... landed` |
| `BigLife-HealthSweep` | 30 分钟 | 三层巡查 | `STEWARD-LEDGER.md` |
| `BigLife-Watchdog` | 30 分钟 | 兜底拉起 | 同上 |
| `BigLife-QualitySentinel` | 1 小时 | 质量面巡检 | 同上 |
| 每日 preflight | 每天首个泵窗 | 17 用例自检（不拦线只留痕） | `state/preflight.json` |
| 席位原因台账 | 每批 | 为什么没写 | `state/seat-exit.jsonl` |
| 目标/交互审计 | 手动/按需 | `goal_audit.py`、`interaction_audit.py` | 输出即账 |

## 二、硅基城市 CityWeb（three.js 新正身）

| 环节 | 频率 | 干什么 | 实证 |
|---|---|---|---|
| `FluxVerseTick`（他线任务，VBS 静默） | 5 分钟 | 含 `export-city-data.ps1`：world-state + **city-bridge** → `CityWeb/dist/city-data.js` | `logs/tick-20261126.log` 的 `cityweb: EXPORT OK` |
| CityWeb 页面 | 每 10 分钟整页重载 | 取新 city-data.js | `src/main.ts` 的 `setInterval` |
| 桥数据生产 | 随 BigLife 泵批次 | `world-public/city-bridge.json` | `city_bridge_export.py --check` → 32/32 id |

**端到端延迟**：泵批（≤90s）→ bridge 更新 → tick（≤5min）→ city-data.js → 页面（≤10min）。
最坏约 15 分钟；正常 5-6 分钟。

## 三、验收入口（复用同一套判据）

```
# BigLife 侧
python -X utf8 life\BigLife\Tools\city_bridge_export.py --check     # 32/32 id + 年轮数
python -X utf8 life\BigLife\Tools\viz_export.py --check             # Three.js 仪表盘确定性
python -X utf8 life\BigLife\Tools\daily_report.py 8                 # 逐日产量/质量

# CityWeb 侧（两级验收）
python -X utf8 life\BigLife\Tools\cityweb_screenshot.py             # file:// 实测 + 断言 + 截图
```

## 四、已知缺口（不是「应该没问题」，是确知没做）

1. `FluxVerseTick` 等他线任务是 `Interactive` 登录型（非 S4U）。它走 VBS 隐藏壳不闪窗，
   但**注销后不跑**。改 S4U 需管理员且属他线管辖，本轮不动，只登记。
2. CityWeb 页面 10 分钟整页重载 vs tick 5 分钟：最坏有 15 分钟视觉滞后。
   要更快只能改页面端增量轮询（fetch city-data.js 比 hash），留待需要时做。
3. 目标系统 `goal`: 32 席里 0 席有 goal（试点门 55/10114 命中率极低，32 席几乎全在门外）。
   要么放宽试点门，要么把目标层做成全城而非试点——需决策。
4. 居民立柱在 L0 远景不可辨（城市尺度问题）；L1/L2 近景可见（已截图证明）。

## 五、下一步（按价值）

1. **目标层扩展**（缺口 3）：把 goal 从 55 人试点扩到全城，否则 CityWeb 的目标灯永远不亮。
2. **CityWeb 居民交互**：点击立柱弹出当日年轮全文 + 「谁提到过我」回执（数据已在 bridge 里）。
3. **街区级观察流**：现在弧线是"某人的事被某人写"，可升级为"街区事件被 N 人提及"的热力图。

## 六、吞吐测量（2026-11-26，CEO 令「尽可能并行生成」）

工具：`Tools/prompt_cost_probe.py`（prefill/decode 拆分）、`Tools/ollama_slots_probe.py`
（有效槽数）、`Tools/ollama_parallel_bench.py`（长 prompt 并发曲线）。

**硬件天花板**：qwen3.5:9b Q4_K_M 在 4070S 12G 上，聚合解码约 **100 tok/s**（conc≥2 即封顶，
每 token 要读约 6GB 权重，已贴显存带宽）。有效并行槽实测 **就是 2**——
conc=3/4/8 的墙钟正好是 conc=1 的 2/3/4 倍，说明请求在排队。

**两条被否掉的方案（勿再走）**：

| 方案 | 为什么否 |
|---|---|
| 共享前缀（prompt 结构重排，让禁令清单命中 prefix cache） | 1832 字长 prompt 预填 1246 tok 只要 0.27s，占整条 13.7%；且泵是**整批同时发**，没有任何一条先去建 cache，同批收益理论上限为 0。实测 A/B 只差 9%，属噪声 |
| 加并行槽（NUM_PARALLEL 2→4/8） | 聚合吞吐已贴在带宽上限，加槽只会把每流速度摊薄；且 serve 由别的用户启动，taskkill 拒绝访问，改不了 |

**真瓶颈（cProfile 单席 11.64s 实测）**：模型推理只占 1.8s，其余是纯 Python 文件 I/O：

| 项 | 耗时 | 病根 |
|---|---|---|
| `_opening_is_dead` | 3.44s | 1200 条骨架 × 上千条排除集，逐条前缀比较，被调 8025 次 |
| `ring_open_family.second_scan` | 2.30s | 1 万张卡逐卡读 |
| `today_ring_openings` | 1.95s | 同样的 1 万张卡再读一遍 |

修法（判据逐字不变）：排除集预索引成 12 字全串 + 8 字前缀两表（等价性实测 0 不符）；
两处全库日扫加 60 秒磁盘缓存，同轮 2-4 个子进程共享（`second_scan` 只在默认 REGISTRY 走
缓存，显式传 registry 的自检一律真扫，防假绿）。

**实测收益**：单席 11.64s → 7.04s（冷缓存）→ **3.25s（缓存命中）**，这是干净的单进程
真实作业测量。产线侧同形复跑 8 席（`--force` 8 个当日未写 id，2 子进程各 4 席）
**20.9s、8/8 落环**。生产泵窗的轮时从改造前均值 32.0s 降到 **18.7–23.5s**（13:50 窗，
conc=2）。`selftest_pipeline` 18/18 PASS。

**必须说清的一条口径**：窗口级吞吐（约 500–540 条/小时）**没有同步上涨**，因为白天
每人每天只有 1 条年轮、按 `cid % 24` 分时段释放，窗口常在 due 池抽干后空转——
省下来的时间自动转给 `work_scheduler`（重写/人设 backlog），不是变成更多年轮。
想提高年轮总量，得改「每人每天几条」这条产品线参数，不是继续压算力。

**另一个被实测否掉的猜想**：把白天 conc 2→4（加深队列去填每席闸检查/写盘时的推理空隙）。
原理成立，但真实泵窗不支持：conc=4 轮时 26/34/41s 反而略慢于 conc=2 的 18.7–23.5s，
窗口吞吐都在 ~500 条/小时。已回退为 2（`resource_policy.py` 有注记）。
**假快陷阱**：首次对照用了同一批 id 顺序跑两组，第二组时卡面已有当日年轮、整批被
skip，"快 1.34 倍"测的是跳过而不是提速——对照组必须每次换新 id。

**仍未吃的余量**：轮时里 ollama 只占一小段，剩余在每轮的批级固定开销（due 选取、
4 个导出、commit、审计，约 8-10s/轮）与子进程启动。
