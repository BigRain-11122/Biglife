# -*- coding: utf-8 -*-
r"""e2e_memory.py —— 记忆层端到端（真写 qdrant + 真检索）

前置：本机 ollama 运行，且已 pull 一个 embedding 模型（默认 nomic-embed-text，768 维）。
跑法：D:\FluxGroup-store\venvs\agentstack\Scripts\python Tools/agentstack/e2e_memory.py
退出码：0 = 写入与检索都对；2 = 缺前置或结果不符。
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from memory_bridge import record_to_memory
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

STORE = r"D:\FluxGroup-store\data\mem0-qdrant"
EMB = os.environ.get("EMB_MODEL", "nomic-embed-text")
BASE = "http://127.0.0.1:11434"
CFG = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "path": STORE,
            "collection_name": "residents_e2e_768",
            # qdrant 默认按 1536 维建库；nomic-embed-text 是 768，不写死会报
            # ValueError: expected dim: 1536, got 768
            "embedding_model_dims": 768,
        },
    },
    "embedder": {"provider": "ollama", "config": {"model": EMB, "ollama_base_url": BASE}},
    "llm": {"provider": "ollama",
            "config": {"model": os.environ.get("LLM_MODEL", "qwen2.5:7b"), "ollama_base_url": BASE}},
}

RECORDS = [
    {"cid": "C-00001", "kind": "event", "ts": "2026-12-09 09:10",
     "text": "早上在城南面馆吃了一碗牛肉面，遇到 C-00007，聊了半小时房租"},
    {"cid": "C-00001", "kind": "relationship", "ts": "2026-12-09 09:40",
     "text": "和 C-00007 的关系从点头之交变成能一起吃饭的朋友"},
    {"cid": "C-00002", "kind": "event", "ts": "2026-12-09 08:00",
     "text": "今天在地铁口摆摊卖花，卖出三束，赚了点钱"},
]


def main():
    # 每次跑都会追加写入；加 --fresh 先把测试库目录清掉，保证结果可复现（只删 e2e 专用目录）
    if "--fresh" in sys.argv:
        import shutil
        if os.path.isdir(STORE):
            shutil.rmtree(STORE, ignore_errors=True)
            print("已清空测试库:", STORE)
    try:
        from mem0 import Memory
    except Exception as e:
        print("缺 mem0：", e)
        return 2
    m = Memory.from_config(CFG)
    for rec in RECORDS:
        kw = record_to_memory(rec)
        m.add(kw["messages"], user_id=kw["user_id"], metadata=kw["metadata"], infer=kw["infer"])
        print("写入 %s / %s" % (rec["cid"], rec["kind"]))
    # mem0 2.x：不再接受顶层 user_id 形参，改 filters（实测报 ValueError: Top-level entity parameters）
    hits = m.search("面馆 吃饭 遇见谁", filters={"user_id": "C-00001"}, limit=3)
    got = hits.get("results", hits) if isinstance(hits, dict) else hits
    print("")
    print("检索 C-00001「面馆」命中 %d 条：" % len(got))
    for h in got:
        print("   %.3f  %s" % (h.get("score", 0.0), (h.get("memory") or "")[:58]))
    cross = m.search("摆摊卖花", filters={"user_id": "C-00002"}, limit=2)
    got2 = cross.get("results", cross) if isinstance(cross, dict) else cross
    ok = bool(got) and any("面馆" in (h.get("memory") or "") for h in got) and bool(got2)
    print("")
    print("E2E " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 2


if __name__ == "__main__":
    sys.exit(main())
