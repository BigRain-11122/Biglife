# BigLife ⇄ City3D 融合方案 v1（2026-11-26）

> CEO 令：「你制作的这些，可以和硅基城市融合一下了，看看如何接入」。
> 现状盘点 + 接入点设计 + 最小可用桥。**先盘正身，不闭门造车。**

## 一、两边现状（实测）

### BigLife 侧（本机 Desktop\FluxGroup\life\BigLife）
- 10114 居民 / 每日 1 万条年轮 / 覆盖率 100%
- 观察总线（A 的事被 B 引用）+ 回执（A 知道被谁提过）——真实传播边
- 目标系统（真实进度按年轮证据算）
- 活人感五项 + 质量分（ring_score）
- 导出面：`census/export/city-viz.json`（Three.js 页在用）+ today-rings.jsonl

### City3D 侧（D:\FluxGroup\gaming\FluxVerse\City3D，团结 2022.3.62t15）
- 已有：`residents-street.json` 32 席街面名册（有名/职/creed/六 hex 换装位），
  AD-042 19 形体确定性映射 + Hunyuan walk/idle 动画，`ResidentWalker` 街头行走
- 已有：`CitySimCore`（通勤物理仿真，纯 C#）、`BreathingPulse`（OS_TICK 心跳脉冲，
  轮询 world-events.jsonl 的**先例**——文件轮询模式已被验证过）
- 已有：`ResidentMode`（censusId/displayName/profession 字段已留）
- 停在 10-31（r2 批后未再推进）

## 二、接入点设计（数据不动，桥单向）

```
BigLife 产线（唯一数据源·判据同源律）
   │  city-bridge.json（新区分器：把 city-viz.json 转成 City3D 可读的街面契约）
   ▼
City3D Assets/StreamingAssets/city-bridge.json（Unity 只读）
   │
   ├─ ResidentRing 组件：挂牌居民走近期镜头时，头顶冒年轮气泡（真文本）
   ├─ EchoArc 组件：观察流传播边 → 街面两点间光弧（复用 BreathingPulse 的
   │   文件轮询模式，轮询 echo-feed.jsonl）
   └─ GoalLamp：目标进度 → 挂牌居民头顶灯颜色（未达成=暗/达成=亮，节流喂日同源）
```

**关键决策：Unity 端只读 StreamingAssets，不回写**——City3D 已有的职权边界注释
（「居民生活事实=BigLife 唯一源，本层只做物理求解」）与此一致，不越权。

## 三、最小可用桥（本轮落地）

1. `city_bridge_export.py`：BigLife 侧新增导出面——从 city-viz.json 抽
   32 个挂牌居民（与现有 residents-street.json 的 32 席 id 对齐）+ 每人今日
   年轮 1 条 + 观察流前 20 条传播边 + 目标进度，写成
   `Assets/StreamingAssets/city-bridge.json`
2. City3D 侧 `ResidentRingViewer.cs`：运行时读 city-bridge.json，
   居民挂牌（Billboard 或 3D TextMeshPro）显示年轮原文；点击切下一条
3. 挂进 pump 收尾面（viz_export 之后多写一份，同一触发点）

## 四、验收判据
- city-bridge.json 里 32 席 id 与 residents-street.json 完全对齐（可断言）
- Unity 场景里至少 1 个居民头顶显示真实年轮文本（判据帧截图）
- 数据更新闭环：pump 跑完 → bridge 重建 → Unity 下一帧读新（轮询模式已验证）

## 五、职权与风险
- 32 席的「六 hex 换装契约」仍归 BigLife（O-2026-0929-020），本桥不改外观
- 编辑器此刻开着（d:\FG\gimmeall 是别的工程）——City3D 独立工程，batchmode
  可用性需实测（三编辑器占 Library 的判例是吸嘟嘟工程的，City3D 无此历史）
- 第一步只做「读与显示」；交互（点击切条）留 v2
