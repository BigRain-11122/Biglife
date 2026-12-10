# 居民智能体·外部轮子接入状态 v1（2026-12-09 落盘）

> 本件是**落地回执**，不是方案：记录装了什么、跑通了什么、现在什么状态、怎么回滚。
> 方案与选型理由见 `ADOPTION-v1.md`；代码在同目录（`memory_bridge.py` / `e2e_memory.py` / `smoke_import.py`）。

## 一、结论（一句话）

居民记忆层已由 **mem0 2.2.1（70,262★ Apache-2.0）** 接管索引，端到端在本机真跑通过一次；
当前 Ollama 处于停用态，重跑前需先起服务。台账仍是唯一事实源，mem0 只做检索。

## 二、环境（都在仓外，C 区，不占 git）

| 件 | 路径 / 值 |
|---|---|
| venv | `D:\FluxGroup-store\venvs\agentstack` |
| 向量库 | `D:\FluxGroup-store\data\mem0-qdrant`（qdrant local，collection `residents_e2e_768`） |
| embedding 模型 | `nomic-embed-text`（768 维，已 ollama pull） |
| 版本 pin | `mem0ai==2.2.1`、`ollama>=0.6.0`（见 `requirements-agentstack.txt`） |
| 仓内只放 | `Tools/agentstack/` 四个文件（代码 + 文档 + pin），无二进制、无模型 |

## 三、实测回执（本机 公司生产力机，2026-12-09 23:1x–23:2x）

| 项 | 命令 | 结果 |
|---|---|---|
| 安装 | `pip install -r requirements-agentstack.txt` | rc=0 |
| 导入体检 | `smoke_import.py` | `SMOKE PASS`（mem0 2.2.1） |
| 映射自检 | `memory_bridge.py --selftest` | `SELFTEST PASS`（5 项负控） |
| 端到端 | `e2e_memory.py --fresh` | `E2E PASS`：写 3 条，检索「面馆」命中 2 条，首条 score 0.678 |
| 端点体检 | `memory_bridge.py --doctor` | 当时 rc=2（无 embedding 模型）→ pull 后端到端通过；**现在 rc=2（Ollama 已停用，URLError）** |

## 四、踩到并固化下来的三处坑

1. **embedder 需要官方客户端**：mem0 的 ollama embedder 缺包直接 `ImportError: The ollama library is required` → `ollama` 必须进 requirements。
2. **维度必须写死**：qdrant 默认按 **1536** 维建库，`nomic-embed-text` 是 **768** → 不写 `embedding_model_dims` 必报 `expected dim: 1536, got 768`。
3. **mem0 2.x 检索签名变了**：`search(q)` 不再吃顶层 `user_id`，改 `search(q, filters={"user_id": ...})`，否则 `ValueError: Top-level entity parameters`。

## 五、接入点（还没改生产脚本，等对照）

| 现状 | 目标 | 风险 |
|---|---|---|
| `evolve_citizen.py` 拼 prompt 时手捞近期行 | 改调 `memory_bridge.record_to_memory` + mem0 `search(filters=...)` 取 top-k | 中：先跑 100 居民对照，指标=可读性/引用准确/耗时 |
| `cognition/*.jsonl` 只追加 | 不变（继续 append-only，mem0 同步喂一份） | 低 |
| `build_city_meets.py` / `build_city_relations.py` 手写结算 | 二期换 concordia（1,968★）GameMaster | 高：单开 venv 先验证 10 居民一局 |

## 六、回滚（零残留）

```powershell
# 1) 停用：删 venv 与向量库（都在仓外，不影响仓）
Remove-Item D:\FluxGroup-store\venvs\agentstack -Recurse -Force
Remove-Item D:\FluxGroup-store\data\mem0-qdrant -Recurse -Force
# 2) 仓内只剩 Tools/agentstack/ 代码与文档；如需彻底回退，git revert 对应提交即可
```

## 七、重跑前置（下次开工只做这三步）

```powershell
1) 起 ollama（本机若在让路态需先 resume），确认 nomic-embed-text 在册：
   curl http://127.0.0.1:11434/api/tags
2) python Tools/agentstack/memory_bridge.py --doctor   # 期望 rc=0 且列出 embedding 模型
3) D:\FluxGroup-store\venvs\agentstack\Scripts\python Tools/agentstack\e2e_memory.py --fresh   # 期望 E2E PASS
```