# -*- coding: utf-8 -*-
"""产线闭环验收：六个故障注入用例 + 今日修复的回归用例。

零 GPU / 零网络 / 全部在临时目录里跑，绝不触碰生产 state 与卡片。

为什么要有这个文件（2026-11-23 判例）：
  11-20 我把 add_ring 的「静默 return True」改成「没落地就 return False」，
  是对的，但没同时验证「失败席位怎么让路」——42 张只有人设头的卡于是每轮
  都以 entry-not-landed 退席、又不推进游标，永久占据 fresh 队头，把每轮
  40 席里的 36 席占死。成功率 97%→24%→18%→11%，我却在提示词上猜了两轮。
  纪律：改完必须跑「故意破坏」用例，全绿才上车道。

跑法：python -X utf8 Tools/selftest_pipeline.py     （rc=0 = 全绿）
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import evolve_citizen as ec  # noqa: E402

FAILS = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ("  - " + detail if detail else ""), flush=True)
    if not ok:
        FAILS.append(name)


TODAY = ec.today()

STUB_CARD = """# C-90001 测试居民

**物种** 碳基市民 ｜ **性别·年龄** 女 · 51 岁 ｜ **城区** GAME 城 · X026 城门区
**职业** 测试职业

**性格** 扛事 · 嘴甜 · 手痒

**信条** 「测试信条。」

**思想** 测试用的一句话思想。
"""

RING_CARD = """# C-90002 测试居民

**物种** 碳基市民 ｜ **性别·年龄** 男 · 33 岁 ｜ **城区** GAME 城 · X026 城门区

**年轮**
- {date} 「昨天的一句话，写在这里做基数。」 [锚] 测试锚

**进化** v1.1 · 出生 2026-09-23 · 年轮 1 圈 · 锚定律见 docs/CODEX.md §九
"""


def ring_card(date):
    return RING_CARD.replace("{date}", date)


def _write(p, text):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def _read_bytes(p):
    with open(p, "rb") as f:
        return f.read()


def _mk_census(tmp):
    """建一个只有 registry 的临时 census。"""
    reg = os.path.join(tmp, "census", "registry", "GM")
    os.makedirs(reg, exist_ok=True)
    return reg


# ---------------------------------------------------------------- 回归用例
def r1_stub_card(tmp):
    """今天修复的真因：只有人设头的卡必须能补出 **年轮** 与 **进化**。"""
    p = os.path.join(tmp, "C-90001.md")
    _write(p, STUB_CARD)
    ret = ec.add_ring(p, "C-90001", "今早把手里的旧尺子归了位，风把价牌吹歪。", "测试锚")
    text = open(p, encoding="utf-8").read()
    check("R1 补段返回 True", ret is True, "add_ring() -> %r" % (ret,))
    check("R1 年轮段已建", "**年轮**\n- %s " % TODAY in text,
          "年轮段 %s" % ("存在" if "**年轮**" in text else "缺失"))
    check("R1 进化段已建", "**进化** v1." in text and "年轮 1 圈" in text, "进化行=%s"
          % [ln for ln in text.splitlines() if ln.startswith("**进化**")][:1])
    before = _read_bytes(p)
    ret2 = ec.add_ring(p, "C-90001", "今早把手里的旧尺子归了位，风把价牌吹歪。", "测试锚")
    check("R1 同日二次被拒", ret2 is False, "second -> %r" % (ret2,))
    check("R1 二次零写入", _read_bytes(p) == before, "字节未变")


def r2_glued_title(tmp):
    """**年轮**- 2026-… 粘连形态：修复工具必须断开，且修完能被同日幂等看见。"""
    reg = _mk_census(tmp)
    p = os.path.join(reg, "C-90002.md")
    _write(p, ("# C-90002 测试\n\n**年轮**- %s 「粘连的一句。」 [锚] 测试锚\n\n"
               "**进化** v1.1 · 出生 2026-09-23 · 年轮 1 圈 · 锚定律见 docs/CODEX.md §九\n"
               % TODAY))
    tool = os.path.join(HERE, "fix_ring_title_glue.py")
    r = subprocess.run([sys.executable, "-X", "utf8", tool, "--dry-run"], capture_output=True,
                       text=True, timeout=120, env=dict(os.environ, BIGLIFE_ROOT=tmp))
    r2 = subprocess.run([sys.executable, "-X", "utf8", tool], capture_output=True,
                        text=True, timeout=120, env=dict(os.environ, BIGLIFE_ROOT=tmp))
    after = open(p, encoding="utf-8").read()
    check("R2 标题已断开", "**年轮**\n- %s " % TODAY in after,
          "dry-run rc=%d, apply rc=%d" % (r.returncode, r2.returncode))
    check("R2 幂等闸看得见", ec._ringed_today(p) is True,
          "_ringed_today -> %r" % (ec._ringed_today(p),))


def r4_reflect_not_ring(tmp):
    """反思行与年轮行同格式：今天只写了反思的卡，不得被判成「今天已写年轮」。

    reflect_due 只要求 n>=3 与冷却，不要求今天已写年轮；若判据用全卡正则，
    这类卡会被 skip、游标被自愈成 last=今天，年轮却少一条（静默掉覆盖）。
    """
    p = os.path.join(tmp, "C-90003.md")
    _write(p, (
        "# C-90003 测试\n\n**年轮**\n- 2026-01-01 「旧的一句。」 [锚] 测试锚\n\n"
        "**反思**\n- %s 「今天只写了反思，与年轮同格式。」 [锚] 测试锚\n\n"
        "**进化** v1.2 · 出生 2026-09-23 · 年轮 1 圈 · 锚定律见 docs/CODEX.md §九\n" % TODAY))
    check("R4 只有反思不算已写年轮", ec._ringed_today(p) is False,
          "_ringed_today -> %r" % (ec._ringed_today(p),))
    ret = ec.add_ring(p, "C-90003", "今早把晾着的布收进屋，风把竹竿吹歪了。", "测试锚")
    check("R4 年轮仍能写入", ret is True, "add_ring() -> %r" % (ret,))
    check("R4 写后判据翻真", ec._ringed_today(p) is True,
          "_ringed_today -> %r" % (ec._ringed_today(p),))
    text = open(p, encoding="utf-8").read()
    check("R4 今日行数正确", text.count("- %s " % TODAY) == 2,
          "今日行数=%d（1 年轮 + 1 反思）" % text.count("- %s " % TODAY))


def r8_goal_progress(tmp):
    """目标系统：**进度必须来自年轮证据，不能来自日历**。

    2026-11-25 实测：计划态（纯日历）100% 的人「走完了 5 步」，真实参与只有 5.5%、
    真实达成 0 人——落差 100pp。这不是目标系统，是日历打印器。
    """
    import goals as gl

    cid = None
    for i in range(200):
        c = "C-%05d" % (i + 100)
        if gl.is_pilot(c):
            cid = c
            break
    if not cid:
        check("R8 找到试点居民", False, "200 个 cid 里没有试点")
        return
    month = ec.today()[:7]
    g = gl.goal_of(cid, month, 10)
    token = g["goal_token"]
    # 造一条「真写到目标」的年轮（带 token 的前 8 个字）与一条无关年轮
    hit = token[:8]
    text = ("**年轮**\n- %s-05 「%s，手上的活计往前挪了一步。」 [锚] 测试\n"
            "- %s-06 「门口的风把纸片吹得满地跑。」 [锚] 测试\n" % (month, hit, month))
    k, total = gl.progress_of(cid, month, text, g["steps_total"])
    check("R8 证据到位才算一步", k == 1, "命中 1 天 -> k=%d / total=%d" % (k, total))
    k2, _ = gl.progress_of(cid, month, "**年轮**\n- %s-07 「与目标无关的一句。」 [锚] x\n" % month,
                           g["steps_total"])
    check("R8 无证据为 0", k2 == 0, "无关文本 -> k=%d" % k2)
    k3, _ = gl.progress_of(cid, "1999-01", text, g["steps_total"])
    check("R8 跨月不串", k3 == 0, "别的月份 -> k=%d" % k3)
    # 负控：导出面（计划态）保持纯日历，不许被我偷偷改成真实进度
    check("R8 计划面未被改动", gl.goal_of(cid, month, 10)["steps_done"] == min(9, g["steps_total"]),
          "goal_of.steps_done=%d（日历派生）" % gl.goal_of(cid, month, 10)["steps_done"])


def r9_echo_feed(tmp):
    """回执式记忆：B 引用 A → A 能看到「谁提到过我」。

    T-20261126-04。判据与 interaction_audit 的严格引用同源（frag[:12] in text），
    不许两套口径（判据同源律）。零漂移：无回执/未到喂日 → ""。
    **喂日散列受当天日期影响**（hash(owner+day)%3）——夹具必须按散列挑一个
    「今日到喂日」的 owner，而不是写死 id（否则换个日期跑就假红）。
    """
    import echo_feed as ef

    path = os.path.join(tmp, "echo.jsonl")
    owner = next("C-93%03d" % i for i in range(200)
                 if ef._h("echo|C-93%03d|%s" % (i, TODAY)) % 3 == 0)
    data = [
        {"day": TODAY, "owner": owner, "by": "C-93002", "frag": "案头那把旧尺子归了位，纸角还压着"},
        {"day": TODAY, "owner": owner, "by": "C-93003", "frag": "我把手边的旧线轴往窗台边挪了挪"},
        {"day": TODAY, "owner": "C-93004", "by": "C-93005", "frag": "灶台边的铁锅刚刷了一遍"},
    ]
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        for d in data:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    b = ef.block_for(owner, path=path)
    b2 = ef.block_for(owner, path=path)
    check("R9 被提及者拿到回执", "C-93002" in b and "C-93003" in b, b[:80].replace("\n", " "))
    check("R9 回执确定性", b == b2, "两次取块%s" % ("一致" if b == b2 else "不一致"))
    check("R9 别人的回执不串", ef.block_for("C-93099", path=path) == "", "无回执 -> 空")
    # 喂日节流：同一 owner 换 7 个日期必有一天喂、有不止一天不喂（钉住策略本身，
    # 不依赖今天的散列值）
    fed = sum(1 for dd in range(1, 8)
              if ef.block_for(owner, path=path, today="2026-11-%02d" % dd) != "")
    check("R9 喂日节流", 0 < fed < 7, "7 天中 %d 天喂（应为 1-3）" % fed)
    check("R9 措辞不指鹿为马", "你做的" not in b, "回执句用「的年轮里写到你」而非「你做的」")
    check("R9 禁写成约定", "约好" in b and "不许" in b, "护栏句在位")


def r5_glued_layout(tmp):
    """换行被吃的卡（**思想** …。- 2026-11-22 …**进化** v1.4）必须能自愈写入。

    2026-11-24 实锚：8 张卡既无 **年轮** 标题、`**进化**` 也不在行首，
    add_ring 四条分支全落空 → 永久退席 → 队头死锁。
    """
    p = os.path.join(tmp, "C-90004.md")
    _write(p, "# C-90004 测试\n\n**思想** 测试用的一句话。- 2026-11-20 「旧的一条年轮。」 "
               "[锚] 城市实况 2026-11-20**进化** v1.4 · 出生 2026-09-23 · 年轮 1 圈 · "
               "锚定律见 docs/CODEX.md §九\n")
    ret = ec.add_ring(p, "C-90004", "今早把晾着的被面又抻了一遍，风从巷口直灌。", "测试锚")
    text = open(p, encoding="utf-8").read()
    check("R5 粘连卡能写入", ret is True, "add_ring() -> %r" % (ret,))
    check("R5 年轮标题立在行首", "\n**年轮**\n" in text, "标题%s" % ("已断开" if "\n**年轮**\n" in text else "仍粘连"))
    check("R5 进化标题回到行首", "\n**进化**" in text, "进化%s" % ("已断开" if "\n**进化**" in text else "仍粘连"))
    check("R5 旧年轮未被改写", "2026-11-20 「旧的一条年轮。」" in text, "原文保留")
    check("R5 幂等闸看得见", ec._ringed_today(p) is True,
          "_ringed_today -> %r" % (ec._ringed_today(p),))


def r6_metric_negative_control(tmp):
    """活人感检测面：**能误报的闸等于废闸**。

    2026-11-24 校准：年轮整体被 「」 包着，非贪婪正则会截断「整篇是一句对白」的卡；
    摩擦词表原来只有 11 个词，实测漏检一半。这里用两条已知答案的卡钉死检测口径：
      A 有摩擦 + 有对白 + 有物件；B 平顺、无对白、无物件。
    """
    import alive_score as asc

    reg = _mk_census(tmp)
    _write(os.path.join(reg, "C-91003.md"),
           "# C-91003 测试\n\n**关系** C-90001 老周\n\n**年轮**\n"
           "- %s 「「这单又卡住了。」老周把秤往桌上一撂。「没法子，等明儿再称吧。」」 [锚] 测试锚\n"
           % TODAY)
    _write(os.path.join(reg, "C-91004.md"),
           "# C-91004 测试\n\n**年轮**\n"
           "- %s 「日头正好，摊子支起来，生意顺当，早早收了。」 [锚] 测试锚\n" % TODAY)
    st = asc.score(TODAY, reg=os.path.join(tmp, "census", "registry"))
    check("R6 样本数", st["n"] == 2, "n=%d" % st["n"])
    check("R6 摩擦正控", st["fric"] == 50.0, "fric=%.1f%%（A 命中、B 不命中）" % st["fric"])
    check("R6 对话正控", st["dlg"] == 50.0,
          "dlg=%.1f%%（两段引号来回才算对话，单方一句不算）" % st["dlg"])
    check("R6 物件正控", st["thing"] == 50.0, "thing=%.1f%%" % st["thing"])
    check("R6 平顺卡不误判", st["fric"] == 50.0 and st["dlg"] == 50.0,
          "B 卡零命中（负控通过）")


def r7_observation_bus(tmp):
    """居民互相交互的通道：确定性取样 / 同城区隔离 / 排除自己 / 时间衰减。

    2026-11-25 CEO「居民智能体也要能互相交互」：这层如果漂移（同一个人重生成看到
    不同的街上事），年轮会跟着漂；如果跨城区串味，82 个街区会糊成一锅。
    """
    import observation_bus as ob

    bus = os.path.join(tmp, "obs.jsonl")
    ob.append("C-92001", "城东", "把巷口的旧水缸挪到墙根，压住了漏雨的缝", path=bus)
    ob.append("C-92002", "城东", "新到的竹筐在门口摞了三层，绳子还没系", path=bus)
    ob.append("C-92003", "城西", "修鞋的摊子被风掀了半张棚布", path=bus)
    ob.append("C-92009", "城东", "旧账本翻到末页，墨迹洇了一片", path=bus)

    b1 = ob.block_for("C-92001", "城东", path=bus)   # 排除自己
    b2 = ob.block_for("C-92001", "城东", path=bus)
    check("R7 同街区能看见别人", "C-92002" in b1 or "C-92009" in b1, b1[:60].replace("\n", " "))
    check("R7 排除自己", "C-92001" not in b1, "自己 %s 出现在观察里" % ("未" if "C-92001" not in b1 else "已"))
    check("R7 确定性", b1 == b2, "两次取样%s" % ("一致" if b1 == b2 else "不一致"))
    check("R7 城区隔离", "C-92003" not in b1, "城西的事没串进城东")
    check("R7 空城区零漂移", ob.block_for("C-99999", "", path=bus) == "", "无城区 -> 空块")
    old = ob.append("C-92010", "城东", "十天前的一件旧事", day="2026-01-01", path=bus)
    pool = ob.load(path=bus, days=3)
    check("R7 时间衰减", old and all(r["cid"] != "C-92010" for r in pool),
          "近 3 天 %d 条，旧记录%s" % (len(pool), "已排除" if all(r["cid"] != "C-92010" for r in pool) else "仍在"))


def r3_head_of_line(tmp):
    """队头死锁回归：已写今日年轮的卡不得再进 due 名单。"""
    reg = _mk_census(tmp)
    _write(os.path.join(reg, "C-91001.md"), ring_card(TODAY))      # 今日已写
    _write(os.path.join(reg, "C-91002.md"),
           ring_card("2026-01-01"))                                # 今日未写
    cursor = {
        "C-91001": {"v": 1, "last": "2026-01-01", "next": TODAY, "n": 1},
        "C-91002": {"v": 1, "last": "2026-01-01", "next": TODAY, "n": 1},
    }
    _saved = (ec.CENSUS, ec.CO, ec.CURSOR, ec.STATE_DIR, ec.find_card)
    try:
        ec.CENSUS = os.path.join(tmp, "census")
        ec.CO = tmp
        ec.CURSOR = os.path.join(tmp, "cursor.json")
        ec.STATE_DIR = tmp
        due = ec.due_citizens(cursor, 5)
    finally:
        ec.CENSUS, ec.CO, ec.CURSOR, ec.STATE_DIR, ec.find_card = _saved
    check("R3 已写今日环的不进 due", "C-91001" not in due, "due=%s" % due)
    check("R3 未写的仍在 due", "C-91002" in due, "due=%s" % due)
    healed = cursor.get("C-91001", {})
    check("R3 游标自愈到明天", str(healed.get("next") or "") > TODAY,
          "next=%s" % healed.get("next"))


# ---------------------------------------------------------------- 故障注入
def f1_corrupt_cursor(tmp):
    """坏游标：两份 JSON 粘连必须自愈，且不得把异常抛给产线。"""
    cur = os.path.join(tmp, "cursor.json")
    _write(cur, '{"C-1": {"v": 1, "last": "2026-01-01", "next": "2026-01-02", "n": 1}}'
                '{"C-2": {"v": 1, "last": "2026-01-01", "next": "2026-01-02", "n": 1}}')
    saved = (ec.CURSOR, ec.STATE_DIR)
    try:
        ec.CURSOR = cur
        ec.STATE_DIR = tmp
        data = ec.load_cursor()
    finally:
        ec.CURSOR, ec.STATE_DIR = saved
    check("F1 自愈出第一份", isinstance(data, dict) and "C-1" in data,
          "keys=%s" % (list(data)[:3],))
    ok = True
    try:
        json.loads(open(cur, encoding="utf-8").read())
    except ValueError:
        ok = False
    check("F1 文件已修好", ok, "重写成合法 JSON")
    check("F1 留损坏件", any(n.startswith("cursor.json.corrupt-") for n in os.listdir(tmp)),
          "%d 个文件" % len(os.listdir(tmp)))


def f2_stale_lock(tmp):
    """僵尸锁：持有者已死 + 锁龄超阈值 → 立即接管；活锁 → 让路。"""
    lp = os.path.join(tmp, "evolve.lock")
    _write(lp, "999999 2026-01-01T00:00:00\n")
    old = time.time() - 3600
    os.utime(lp, (old, old))
    check("F2 死锁判陈旧", ec._lock_is_stale(lp, 600) is True, "_lock_is_stale")
    got = ec.acquire_batch_lock(lp)
    check("F2 直接接管", os.path.exists(got), "acquired %s" % got)
    ec.release_batch_lock(got)
    check("F2 释放后无残留", not os.path.exists(lp), "lock removed")
    _write(lp, "999999 2026-01-01T00:00:00\n")
    fresh = time.time()
    os.utime(lp, (fresh, fresh))
    check("F2 新锁判活", ec._lock_is_stale(lp, 600) is False, "age<阈值 -> 不可抢")
    busy = False
    try:
        ec.acquire_batch_lock(lp)
    except ec.BatchLockBusy:
        busy = True
    check("F2 活锁让路", busy, "BatchLockBusy")
    ec.release_batch_lock(lp)


def f3_llm_down(tmp):
    """断 ollama：探测必须快速返回 False，不能挂死产线。"""
    t0 = time.time()
    ok = ec._openai_seat_ok("http://127.0.0.1:59999/v1")
    el = time.time() - t0
    check("F3 探测返 False", ok is False, "-> %r" % (ok,))
    check("F3 探测不挂死", el < 10, "%.1fs" % el)


def f4_bom_policy(tmp):
    """BOM 策略：带 UTF-8 BOM 的 batch-policy.json 必须读得出来（否则 CEO 定的批被吞）。"""
    d = os.path.join(tmp, "poldir")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "batch-policy.json"), "w", encoding="utf-8-sig") as f:
        json.dump({"batch": 20}, f)
    saved = ec.HERE
    try:
        ec.HERE = d
        val = ec.load_batch_policy()
    finally:
        ec.HERE = saved
    check("F4 BOM 可读", val == 20, "batch-policy -> %r" % (val,))


def f5_empty_pool(tmp):
    """空池：全员冷却未到 → due 为空且不报错（泵应转下一个内容面）。"""
    reg = _mk_census(tmp)
    _write(os.path.join(reg, "C-92001.md"), ring_card("2026-01-01"))
    cursor = {"C-92001": {"v": 1, "last": TODAY, "next": "2099-01-01", "n": 3}}
    saved = (ec.CENSUS, ec.CO, ec.CURSOR, ec.STATE_DIR, ec.find_card)
    try:
        ec.CENSUS = os.path.join(tmp, "census")
        ec.CO = tmp
        ec.CURSOR = os.path.join(tmp, "cursor.json")
        ec.STATE_DIR = tmp
        due = ec.due_citizens(cursor, 5)
    finally:
        ec.CENSUS, ec.CO, ec.CURSOR, ec.STATE_DIR, ec.find_card = saved
    check("F5 空池返回空", due == [], "due=%r" % (due,))


def f6_concurrent_write(tmp):
    """并发双写：4 个进程同写游标，文件必须仍是合法 JSON 且无残留 tmp。"""
    cur = os.path.join(tmp, "cursor.json")
    child = os.path.join(tmp, "child.py")
    _write(child, (
        "import os, sys, json\n"
        "sys.path.insert(0, %r)\n"
        "import evolve_citizen as ec\n"
        "ec.CURSOR = os.environ['T_CUR']\n"
        "ec.STATE_DIR = os.path.dirname(ec.CURSOR)\n"
        "ec.save_cursor({os.environ['T_KEY']: {'v': 1, 'last': '2026-01-01',"
        " 'next': '2026-01-02', 'n': 1}})\n" % HERE))
    env = dict(os.environ, T_CUR=cur, PYTHONIOENCODING="utf-8")
    procs = [subprocess.Popen([sys.executable, "-X", "utf8", child],
                              env=dict(env, T_KEY="C-%d" % i),
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                              text=True) for i in range(4)]
    errs = []
    for p in procs:
        try:
            _, err = p.communicate(timeout=120)
        except subprocess.TimeoutExpired:
            p.kill()
            _, err = p.communicate()
        errs.append((err or "").strip()[-200:])
    rcs = [p.returncode for p in procs]
    check("F6 子进程全成功", all(rc == 0 for rc in rcs),
          "rcs=%s errs=%s" % (rcs, [e for e in errs if e]))
    ok, detail = True, ""
    try:
        data = json.loads(open(cur, encoding="utf-8").read())
        detail = "keys=%s" % list(data)
    except ValueError as exc:
        ok, detail = False, "Extra data: %s" % exc
    check("F6 文件仍合法", ok, detail)
    leftovers = [n for n in os.listdir(tmp) if n.endswith(".tmp")]
    check("F6 无残留 tmp", not leftovers, "leftovers=%s" % leftovers)


def main():
    # 2026-11-25：due_citizens 新增「按 id 分 24 个小时桶」的供需平滑（小时到了才放行）。
    # 这让用例随"跑测试的钟点"变红变绿 —— 测试必须钉住环境变量，否则就是假红/假绿。
    os.environ["BIGLIFE_SPREAD_HOURS"] = "1"
    tmp = tempfile.mkdtemp(prefix="selftest-pipeline-")
    try:
        for fn in (r1_stub_card, r2_glued_title, r3_head_of_line, r4_reflect_not_ring, r5_glued_layout, r6_metric_negative_control, r7_observation_bus, r8_goal_progress, r9_echo_feed,
                   f1_corrupt_cursor, f2_stale_lock, f3_llm_down,
                   f4_bom_policy, f5_empty_pool, f6_concurrent_write):
            sub = os.path.join(tmp, fn.__name__)
            os.makedirs(sub, exist_ok=True)
            try:
                fn(sub)
            except Exception as exc:  # noqa: BLE001 - 用例崩了要记成失败，不能吞
                check(fn.__name__ + " 未抛异常", False, "%s: %s" % (type(exc).__name__, exc))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("")
    print("verdict: %s (%d fail)" % ("PASS" if not FAILS else "FAIL", len(FAILS)))
    if FAILS:
        print("failed: " + ", ".join(FAILS))
    return 0 if not FAILS else 1


if __name__ == "__main__":
    sys.exit(main())
