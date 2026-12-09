# -*- coding: utf-8 -*-
"""memory_bridge.py —— 居民记忆层桥（mem0 70,262★ Apache-2.0）

职责只有一个：把我们自己的 append-only 认知台账（cognition/*.jsonl）翻译成 mem0 的写入/检索调用。
台账永远是事实源；mem0 只做检索索引。

用法：
  python Tools/agentstack/memory_bridge.py --selftest   # 映射自检（不联网）
  python Tools/agentstack/memory_bridge.py --doctor     # 体检：embedding 端点是否可达
  python Tools/agentstack/memory_bridge.py --config     # 打印 mem0 配置模板（ollama / openai 两种）
"""
import json, sys, urllib.request
sys.stdout.reconfigure(encoding="utf-8", errors="replace")

USER_ID = "user_id"      # mem0 用 user_id 做隔离，我们放居民编号 C-xxxxx
KINDS = {"event", "relationship", "reflection", "creed", "rumor", "meet"}


def record_to_memory(rec):
    """认知台账一行 -> mem0 add() 参数。缺 cid/text 直接抛错，不静默吞。"""
    cid = (rec.get("cid") or "").strip()
    text = (rec.get("text") or "").strip()
    if not cid:
        raise ValueError("缺 cid（居民编号）")
    if not text:
        raise ValueError("缺 text（这一条要入库的内容）")
    kind = (rec.get("kind") or "event").strip()
    if kind not in KINDS:
        raise ValueError("未知 kind=%s（允许：%s）" % (kind, ",".join(sorted(KINDS))))
    return {
        "messages": [{"role": "user", "content": text}],
        USER_ID: cid,
        "metadata": {
            "kind": kind,
            "ts": rec.get("ts") or "",
            "src": rec.get("src") or "biglife.cognition",
        },
        "infer": False,   # 台账已经是成品，不再让 LLM 二次抽取（省算力且可审计）
    }


def selftest():
    ok = True
    def expect(name, cond):
        nonlocal ok
        if not cond:
            ok = False
            print("  x " + name)
    m = record_to_memory({"cid": "C-00001", "text": "今天在面馆遇到 C-00007", "kind": "event", "ts": "2026-12-09 10:00"})
    expect("cid 落到 user_id", m[USER_ID] == "C-00001")
    expect("正文进 messages", m["messages"][0]["content"].startswith("今天在面馆"))
    expect("kind 进 metadata", m["metadata"]["kind"] == "event")
    expect("默认不让 LLM 二次抽取", m["infer"] is False)
    for bad, why in (({"text": "x"}, "缺 cid"), ({"cid": "C-1"}, "缺 text"),
                     ({"cid": "C-1", "text": "x", "kind": "nope"}, "未知 kind")):
        try:
            record_to_memory(bad)
            expect(why + " 必须抛错", False)
        except ValueError:
            pass
    print("SELFTEST " + ("PASS" if ok else "FAIL"))
    return 0 if ok else 2


def doctor():
    """只探端点，不拉模型：2 秒超时，连不上就明确说「未运行」。"""
    url = "http://127.0.0.1:11434/api/tags"
    try:
        with urllib.request.urlopen(url, timeout=2) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
        models = [m.get("name") for m in data.get("models", [])]
        emb = [m for m in models if any(k in (m or "") for k in ("embed", "bge", "nomic", "minilm"))]
        print("ollama 可达；模型 %d 个；疑似 embedding 模型：%s" % (len(models), emb or "无"))
        return 0 if emb else 2
    except Exception as e:
        print("ollama 不可达（%s）——本机 Ollama 处于停用态或未装" % type(e).__name__)
        print("结论：接入层代码可用，端到端检索需先起 ollama 并拉 embedding 模型（见 --config）")
        return 2


def config():
    print("""# A) 本机 ollama（零 API key，推荐）
{
  "vector_store": {"provider": "qdrant", "config": {"path": "D:/FluxGroup-store/data/mem0-qdrant", "collection_name": "residents"}},
  "embedder": {"provider": "ollama", "config": {"model": "nomic-embed-text", "ollama_base_url": "http://127.0.0.1:11434"}},
  "llm": {"provider": "ollama", "config": {"model": "qwen2.5:7b", "ollama_base_url": "http://127.0.0.1:11434"}}
}

# B) 云端（有 key 才用）
{
  "vector_store": {"provider": "qdrant", "config": {"path": "D:/FluxGroup-store/data/mem0-qdrant", "collection_name": "residents"}},
  "embedder": {"provider": "openai", "config": {"model": "text-embedding-3-small"}},
  "llm": {"provider": "openai", "config": {"model": "gpt-4o-mini"}}
}""")
    return 0


def main():
    a = sys.argv[1:]
    if "--selftest" in a:
        return selftest()
    if "--doctor" in a:
        return doctor()
    if "--config" in a:
        return config()
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
