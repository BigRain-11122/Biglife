# -*- coding: utf-8 -*-
"""实测 ollama 并行槽上限：重启 serve（新参数）→ 并发压测 → 记录显存/吞吐。

为什么必须实测：并行槽是**模型侧**参数，泵开多少段都不算数。NUM_PARALLEL=2 时
8 段并发里只有 2 个在真正解码，其余排队——这才是"并行生成"的真天花板。

用法：python -X utf8 Tools/ollama_parallel_bench.py [--slots 4] [--conc 8]
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
URL = "http://127.0.0.1:11434/api/generate"
MODEL = os.environ.get("BIGLIFE_MODEL", "qwen3.5:9b")
PROMPT = ("你是超体宇宙城的叙事市民。写一条今天的年轮：60-90 字，"
          "写手上正在做的一件具体小事，带一个具体的人名和一个数字，不要写天气。")
# 2026-11-26：产线真实 prompt 约 4939 字符（人设+状态+街上观察+禁令清单），
# 瓶颈在 prefill 不在解码——短 prompt 压测测不出并行差异，必须用长 prompt。
FILLER = ("你的卡面人设：碳基市民·新市民派，数据菜市摊主，性格扛事嘴甜手痒，"
          "信条「好东西遇到就是缘分，分一半是本分」。今日城市实况：街区事件、"
          "天气、时刻、熟人状态、街上看见的三件事、禁令清单。" * 40)


def _gen(_i, long=False):
    # 2026-11-26 实锚：同一段 prompt 并发会命中 ollama 的 prompt cache，prefill
    # 近乎免费，测出的吞吐虚高数倍（conc=8 显示 7776 条/小时，不可能）。真实产线
    # 每人 prompt 都不同 → 这里给每个请求加唯一前缀，强制冷 prefill。
    uniq = "居民编号 C-%05d，性格与处境各不相同：" % (int(time.time() * 1000) % 99999 + _i * 7919)
    prompt = (uniq + (PROMPT + FILLER)) if long else (uniq + PROMPT)
    body = json.dumps({"model": MODEL, "prompt": prompt, "stream": False, "think": False,
                       "options": {"num_predict": 90, "temperature": 0.9}}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            j = json.loads(r.read().decode("utf-8"))
        return time.time() - t0, j.get("eval_count", 0)
    except Exception as exc:  # noqa: BLE001
        return time.time() - t0, -1


def gpu():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total,utilization.gpu,power.draw",
                              "--format=csv,noheader,nounits"], capture_output=True, text=True, timeout=20)
        a = [x.strip() for x in out.stdout.strip().split(",")]
        return float(a[0]), float(a[1]), float(a[2]), float(a[3])
    except Exception:  # noqa: BLE001
        return 0, 0, 0, 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slots", type=int, default=0, help=">0 时先按该并行槽重启 serve")
    ap.add_argument("--conc", type=int, default=8)
    ap.add_argument("--rounds", type=int, default=1)
    ap.add_argument("--long", action="store_true", help="用 ~5k 字符长 prompt（产线真实形态）")
    a = ap.parse_args()

    if a.slots:
        env = dict(os.environ, OLLAMA_NUM_PARALLEL=str(a.slots), OLLAMA_NUM_CTX="6144",
                   OLLAMA_KEEP_ALIVE="30m", OLLAMA_MAX_LOADED_MODELS="1")
        subprocess.run(["ollama", "stop", MODEL], capture_output=True, timeout=120)
        # 用现成的自愈函数按新参数拉起（它会读改后的常量）
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import resident_steward as sw
        ok, why = sw.ensure_ollama(timeout_s=120)
        print("serve restart:", ok, why)

    # 预热：确保模型驻留
    _gen(0)
    time.sleep(1)
    u0, t0m, g0, p0 = gpu()

    t_start = time.time()
    for _ in range(a.rounds):
        with ThreadPoolExecutor(max_workers=a.conc) as ex:
            res = list(ex.map(lambda i: _gen(i, a.long), range(a.conc)))
    el = time.time() - t_start
    u1, t1m, g1, p1 = gpu()

    ok = [r for r in res if r[1] > 0]
    tokens = sum(r[1] for r in ok)
    print("conc=%d 完成 %d/%d  用时 %.1fs  平均单条 %.1fs  产出 token %d  → %.0f tok/s"
          % (a.conc, len(ok), a.conc, el,
             sum(r[0] for r in ok) / max(1, len(ok)), tokens, tokens / max(0.1, el)))
    print("显存 %.0f→%.0f MiB / %.0f  GPU %.0f%%→%.0f%%  功耗 %.0f→%.0f W"
          % (u0, u1, t1m, g0, g1, p0, p1))
    return 0 if len(ok) == a.conc else 1


if __name__ == "__main__":
    sys.exit(main())
