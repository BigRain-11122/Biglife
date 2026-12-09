# 居民智能体·外部轮子采用清单 v1（2026-12-09）

> 依据 CEO 常设工作律：build 类任务动手前先搜 GitHub 高星现成项目（星数/许可/维护三查），能用就用，汇报带「用了哪个轮子 + 星数」。
> 本件只回答一件事：**居民智能体这条线，哪些轮子直接采用、哪些只读参考、哪些不用**。

## 一、调研结果（数据取自 GitHub API，2026-12-09 实测，非记忆）

| 工程 | ★ | 许可 | 语言 | 最近推送 | 结论 |
|---|---|---|---|---|---|
| `joonspk-research/generative_agents` | 22,470 | Apache-2.0 | Python | 2024-08-05 | **只读参考**：记忆流/反思/计划的算法范式，代码绑死 smallville 前端且两年未更新，不 vendor |
| `a16z-infra/ai-town` | 10,911 | MIT | TypeScript | 2026-12-08 | **只读参考**：服务端权威 + 客户端渲染的架构；TS/Convex 栈与我们的 Python/Unity 不合，不引 |
| `google-deepmind/concordia` | 1,968 | Apache-2.0 | Python | 2026-12-04 | **采用（二期）**：生成式社会模拟库，做多居民同场推演的结算内核 |
| `mem0ai/mem0` | 70,262 | Apache-2.0 | Python | 2026-12-09 | **采用（一期）**：居民长程记忆层（add / search / 按 agent 隔离） |
| `letta-ai/letta` | 25,691 | Apache-2.0 | — | 2026-10-18 | 备选：自带 agent server，体积 294MB，与 mem0 功能重叠，先用 mem0 |
| `nmatter1/smallville` | 840 | MIT | Java | 2023-10-11 | 不用：Java，且停在 2023 |
| `mkturkcan/generative-agents` | 998 | MIT | Jupyter | 2025-01-16 | 不用：笔记本形态，工程化程度不够 |
| `x-glacier/GenerativeAgentsCN` | 550 | Apache-2.0 | Python | 2026-03-12 | 备选：汉化重构版，中文提示词可借鉴，代码不直接合入 |

## 二、一期采用：mem0（记忆层）

**为什么是它**：70k 星、Apache-2.0、当天还在推；我们居民线现在自己维护记忆（`cognition/` 台账 + `Tools/evolve_citizen.py` 里的读写），最痛的就是"谁记得谁、三个月前那句算不算数"。这一层不该自己写。

**接在哪（三个点，不改现有台账格式）**：

| 现状 | 采用后 |
|---|---|
| `cognition/*.jsonl` 只追加、检索靠人 | 台账仍是唯一事实源，mem0 做**检索索引**（同一份记录喂两份） |
| `evolve_citizen.py` 里拼 prompt 时手捞近期行 | 改调 `memory.search(agent_id=C-xxxxx, query=...)` 拿 top-k |
| 居民关系靠 `relations` 表静态推 | mem0 的 metadata 存 `kind: relationship/event/creed`，支持按类型过滤 |

**边界**：mem0 只做索引与检索，不做人格、不做决策；写回仍走我们自己的 append-only 台账（可审计）。

## 三、二期采用：concordia（社会模拟内核）

**为什么是它**：DeepMind 官方、Apache-2.0、12-04 还在推，是可组合的「实体 + 规则 + 场景」模拟库，正好替换我们现在手写的多居民同场推演。

**为什么放二期**：它依赖 accelerate（会拉 torch），单次安装体积大；先用独立 venv 验证一局 10 居民的推演，跑通再并入主流程。

**接在哪**：`Tools/build_city_meets.py` / `build_city_relations.py` 的多方互动结算，替换为 concordia 的 GameMaster 回合推进；居民人设仍来自 `census/` + `genes/`。

## 四、不用与只读参考（写清理由，防止以后重来一遍）

- **不用** `smallville`（Java/2023）、`mkturkcan`（笔记本形态）、`letta`（与 mem0 重叠且 294MB）。
- **只读参考** `generative_agents`：取它的三段式（观察→反思→计划）与检索打分（recency/importance/relevance），**不搬代码**——它绑死 pygame 前端且两年未更新。
- **只读参考** `ai-town`：取它的「服务端权威 + 客户端只读渲染」思路，用于我们 Unity 端只读世界状态。

## 五、安装与验证（一条命令）

```powershell
# venv 放仓外（C 区），不进 git
python -m venv D:\FluxGroup-store\venvs\agentstack
D:\FluxGroup-store\venvs\agentstack\Scripts\python -m pip install -U pip
D:\FluxGroup-store\venvs\agentstack\Scripts\python -m pip install -r life\BigLife\Tools\agentstack\requirements-agentstack.txt
# 体检
D:\FluxGroup-store\venvs\agentstack\Scripts\python life\BigLife\Tools\agentstack\smoke_import.py
```

`smoke_import.py` 退出码：0 = 采用层可用；2 = 缺件（会逐条打印哪个包没装）。