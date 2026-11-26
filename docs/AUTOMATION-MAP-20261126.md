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
