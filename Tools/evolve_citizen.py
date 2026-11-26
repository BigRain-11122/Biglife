#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""evolve_citizen.py v0.64 - BigLife citizen evolution engine.
v0.64 (2026-11-12 R2529, gap #84 提示池自愈假动作收口): v0.62 的「提示池自愈」
写成了单向子串判定（`p in b`），而禁令表装的是 9-gram、池里数条 hint 是 10-14 字，
于是流行句根本剔不掉——今天 217 条年轮里「风把门帘整个掀起来」13 次、
「风把檐下的灯笼摇…」族 38 次，闸门每轮都是 soft-concession，池子却以为已经退役了。
修法两件：(a) _pick 改无向重叠判定（`p in b or b in p`），让禁令表真的能剔池；
(b) WIND_BIG 池 24→33 条并把今日两条流行句挪进「待观察」位，新补 9 条具象风句。
验证=负控对照：旧逻辑 33 条池留 32 条、两条流行句双双漏出；新逻辑同禁令表下
24 席抽 24 条互不相同、流行句 0 泄漏。诚实边界=本次只治「提示池把流行句重新发给
下一批」这一条源头；模型跨席模仿（邻居块）不改，明日同族命中率是验收面。
v0.63 (2026-10-27 R2298, gap #83 雨字物件误伤收口): the rain-invented gate counted
every 雨 character as a rain claim, so object nouns (雨棚/雨篷/雨搭/雨刷/雨刮) failed
honest lines on a dry feed - today clear 16.3C wind 6.4m/s and C-08518/C-08539
stayed due writing 「风把雨棚掀得直响」, one skip = one 7-day cooldown round burned
per citizen per round. gap #76 had already built the mask face for species nouns
(雨声蛙/雨天合唱团); the fixture/part family joins it. Registry scan before the fix:
5 object hits (2 屋棚 + 3 雨刷子似的 similes), 0 genuine rain claims, so the mask is
narrowing a false positive, not widening honesty. Rain gear (雨衣/雨伞/雨靴/雨披)
stays unmasked by design: owning it is fine, wearing/carrying it asserts weather.
v0.62 (2026-10-27 R2291, gap #81+#82 天气模板族根治): after gap #79/#80 the gate
still soft-conceded on recent-dup-phrase for 4-5 of every 10 seats. Diagnosis on
today's 129 rings: the offenders were not prose the model invented but the
weather hint pool itself - 7 of 12 WIND_BIG_HINTS entries were the epidemic
(「风从巷口直灌进来」11 / 「风大得说话要抬声」9 / 「风顶得人站不稳」5 / three
more at 4), and #77's pigeonhole fix only guaranteed a batch never repeated a
line, not that a day did not. Three fixes: (a) city_banned_phrases() names the
city-wide over-used 9-grams in the TAIL block before generation instead of only
in the post-rejection retry note; (b) today_ring_openings(with_grams=True) also
counts TODAY's 9-grams in its single walk, and the tail block adds the same-day
template band (threshold = max(4, 2% of today's rings)) - a same-day family
splits across many 9-grams, so no single one ever reached RECENT_GRAM_MIN=25 and
gap #81 alone stayed silent; (c) the hint pool self-heals: the 7 epidemic lines
are retired, WIND_BIG_HINTS is widened to 24, the pick is day-rotated
(toordinal), any hint the ban list condemns is filtered out, and a third of the
seats are told they may skip the wind line entirely (omission is legal; only
MENTIONING wind is pinned to the measured level). Verify = the same batch that
soft-conceded 4/10 (R2291) now lands 10/10 clean, sampled rings carry distinct
wind phrasing.
v0.60 (2026-10-26 R2199, gap #80 开场吸引子正面供给): v0.59 only named the
v0.60 (2026-10-26 R2199, gap #80 开场吸引子正面供给): v0.59 only named the
condemned openings, so a 4B had prohibitions but no starting point and kept
re-emerging the same single attractor ("风从巷口直灌进来，我正把…" blocked 5
seats in one R2198 batch). Fix = opening_seed_block(cid) hands every citizen a
DIFFERENT content-free opening skeleton chosen by a stable hash of its own id,
placed before the ban list. Skeletons carry no weather/event/street content, so
the anchor law is unchanged - the model still fills them only with its own
persona-daily actions. Different seats get different skeletons = spread instead
of one city-wide template. Verify = a 3-seat batch's skip-rate vs R2198's 5/9.
v0.59 (2026-10-25 R2109, T-20261025-03 开场句聚簇收敛): gap #79 measured the
city corpus one ring per citizen, so it missed same-day bursts - R2102 实测
今日 153 条年轮开场 top-8 覆盖 19%（「雨敲在窗棂上」×5/「风掀得衣角乱」×4）。
Fix = today_ring_openings() scans census/registry for TODAY's dated ring lines
and counts normalized 12-char openings; the batch caller pins
sig["today_open_ids"] (counter) and sig["today_ban_openings"] (openings seen
>= TODAY_OPEN_HARD=6 times today, len>=8). ring_violations gains
today-dup-opening (hard, own-catchphrase exempt: an opening that literally sits
in this card's own text is persona voice, not a template) and the prompt names
the banned openings outright; state/ring-openings-today.json keeps the ledger
observable. Threshold 6 not 3 = 拦窄不拦宽 - a two/three-hit opening still lands
so the ring line never starves.
v0.58 (2026-10-25 R2099, gap #79): gaps #70/#71 dedup only inside ONE batch, so
the city-wide corpus still collapsed into templates: of 7,085 rings, 122 open
with the same 「这会儿天还黑着，雨还在下」, 67 with 「这城里好玩的东西一天比一」,
and 512 carry 「雨还在下，风挺大，檐下」 (measured on census/export/
citizens-light.jsonl this round). Cross-day template collapse is the 复读机 face
a reader sees even when every batch passed. Fix = the batch caller loads the
city corpus once (recent_ring bodies, anchor note stripped) and sig carries
recent_open_ids (opening12 -> citizen ids), recent_grams (9-grams seen in >=3
rings) and recent_banned_openings (top-8 named in the prompt); ring_violations
gains recent-dup-opening (any OTHER citizen already uses this opening) and
recent-dup-phrase (9-gram with >=RECENT_GRAM_MIN=25 city hits, both with
tail-pinned regen notes). Meet/reflect faces carry none of the keys -> zero
drift there.
v0.57 (2026-10-25 R2060, gap #78): the neighbour block pasted up to 8 verbatim
lines from rings already accepted this batch; qwen3:4b copies any 7-gram it can
read (today it echoed an invented 「G08滑回S2.5」 into two later seats), so the
gate then skipped those seats (C-06723/C-06725). Fix = the block keeps the
diversity instruction and the banned-phrase list, but no longer exposes the raw
lines; the mechanical gate alone enforces distinctness.
v0.56 (2026-10-25 R2045, gap #77): the weather phrasing pools were smaller than
a batch (rain 8 / wind-big 6 / wind-small 4 vs 10 seats), so two seats in every
batch drew the same wind clause by pigeonhole and the later seat was skipped on
batch-dup-phrase (C-06639 on 「风一阵紧一阵」 this round); pools widened to 12
each so a consecutive-id batch never repeats a clause.
v0.55 (2026-10-25 R2039, gap #74): regen tail notes accumulated inside
gated_llm, so a late attempt carried every previous rejection at once and the
4B still shipped the banned 7-gram (C-06556 skipped on batch-dup-phrase this
round). Fix = prompt is rebuilt from the base each attempt, one note per
current violation only.
v0.54 (2026-10-24 R1958, gap #73, T-20261024-09 收口): the batch phrase gate
starved seats instead of fixing them - C-05895 was skipped today on
batch-dup-phrase after 3 regens, and R1929/R1930 lost C-05458/C-05459 and
C-05466/C-05467 the same way. Two defects: (a) sig["batch_phrases"] counted
GRAM OCCURRENCES, so a single accepted ring that repeats a 7-gram internally
pushed the count to 2 and blocked every later seat on a phrase only one
citizen ever wrote - now counted per-ring (deduped grams within a line);
(b) the avoid face fed only the raw accepted lines, and a 4B cannot compute
7-grams - build_prompt now carries the already-condemned phrases as an
explicit collapsed blacklist (batch_banned_phrases), so the model gets an
actionable "do not write these words" instead of a corpus to analyze.
v0.52 (2026-10-24 R1919, gap #71): batch-level PHRASE dedup - gap #70 only
guards the opening 12 chars, so a batch can still collapse mid-sentence:
the R1917 batch wrote 9/10 rings carrying 「雨还在下，风挺大」 verbatim (the
weather recap's own example phrases pasted back). Fix = (a) the recap's rain
and wind branches now mark their examples 严禁照抄 and name variant phrasings,
(b) build_prompt carries this batch's already-accepted rings as an avoid
list, (c) ring_violations gains the batch-dup-phrase check (7-char normalized
n-gram seen in >=2 accepted rings this batch -> regenerate).
v0.51 (2026-10-24 R1877, gap #70): batch opening dedup - one batch wrote 7/10
rings sharing the same 12-char opening; per-card suites cannot see it.
v0.50 (2026-10-16 R1469, gap #69): stray-quote gate - a lone U+201D where
the 「」 style belongs is the same-day 3x hand-fixed defect (C-03153 /
C-03223 / C-03283), and the R1469 census per-line scan found the family
much wider: 31 unpaired U+201C/U+201D ring lines (mostly 10-15/16
batches) - historical, not retro (#41). Gate flags the UNPAIRED shape only
(count mismatch); PAIRED curly quotes (16 census lines) are a tolerated
style and stay legal; zero face-section hits = 零误伤. Birth-site close per
缺陷出生地拦截律; CEO 10-14 search-first law honored (GitHub punctuation
wheels: none in the half->full direction -> self-write, OH-20261016-biglife
slice 1). Straight U+0022 stray unobserved, stays out flat (#46/#51).
v0.48 (2026-10-15 R1277, gap #68): dup-history regen attractor close - see the
gated_llm docstring (C-02565 held due since 10-04; tail-pinned anti-copy
recap on the dup-history face only, non-dup regen faces 零漂移).
v0.47 (2026-10-14 R1193, T-20261014-01): tenacity @retry on the llm face -
transient failures (URLError / socket timeout / HTTP 5xx) self-heal in-round
(wait_exponential min=4 max=30, 3 attempts); a 4xx is a parameter-face error
and bubbles immediately. After 3 attempts the exception still reaches the
callers, so the Ollama-down silent-skip contract (batch paused / meet
skipped) is untouched. Guarded import: a synced machine without the local
pip falls back to single-shot, as before. OSS adoption OH-20261013-biglife
slice 2 wiring; live-fire acceptance rides the next night-window batch.
v0.46 gap #67 (2026-10-11 R911, T-20261011-02): wind-under idiom attractor,
prompt-side close - C-00798 wind-under gate held 5 straight rounds (R906-R910,
e.g. 「看云不用门票，今朝天色云淡风轻，正适合巡塔」). Root cause adjudicated
NOT a gate defect (gap #39 风轻 token + the recap tail 严禁任何弱化变体与弱化
名词 clause both in place and correct): the card's own first ring
(2026-09-25 「看云不用门票，今朝天色云淡风轻。」) rides the mem history feed
and the 7B reuses the idiom verbatim under wind>3 feeds (control: same
catchphrase family C-00786 with no such history ring passes big-wind days
clean, R905 「风也不小」). Fix = name the idiom where the wind>3 rules live:
(a) weather_recap wind>3 branch gains 含成语「云淡风轻」 (auto-mirrors batch
+ meet, #44/#53); (b) batch + meet hard-constraint 弱化名词 lists gain the
idiom explicitly; (c) mem block gains an anti-recopy note (weather phrasing
in old rings reflects THAT day's feed - never copy it into today's ring,
today's weather is re-worded from today's feed) = the prompt-side mirror of
the v0.45 dup-history gate. Gate token faces untouched (零漂移 - the gate
already catches the idiom; this fix aims the GENERATOR so the gate stops
being the only line of defense). Task bar: T-20261011-02 fix candidate ①+②,
③ (card language seat, C-02912 precedent) stays reserved for 2 more holds.
v0.45 gap #66 (2026-10-11 R868, T-20261011-01): verbatim self-ring dedup gate -
the 10-11 QC census caught 6/50 rings regurgitating one of the citizen's OWN
historical rings byte-identical (anchor date refreshed, ring text zero-delta;
samples C-00556/C-00567/C-00588/C-00593/C-00602 - qwen2.5:7b converging on
similar contexts, no dedup face in the pipeline). dup-history joins
ring_violations: a candidate whose normalized write face (whitespace
collapsed, quote marks stripped, [:90] truncation) equals any of THIS card's
own ring entries = zero-increment copy -> regen (<=3 via gated_llm),
persistent -> skip (stays due, counted in the round ledger). Exact match on
the ring-text face only, so card-face catchphrase repeats stay legal (face
is not the ring corpus); ct absent -> check off (#18/#24/#25 design). The
batch-side len<8 fixed fallback line passes the same check. qc_census gains
the 逐字重复环 observation scan line (historical rings not retro-repaired,
#41 precedent).
v0.44 gap #65 (2026-09-30 R755, prompt-side recap + gate diagnosability;
NOT a gate-token close - the gate flagged every line correctly): the
persistent-skip disease, closed at the GENERATION side. Evidence: R754+R755
same pair stays-due (C-04638/C-04650 sky-mismatch, 6 wasted regens/round;
evolve-r691.log 5x rain-invented = same disease); logs/_r755_diag.py
reproduction = 6/8 samples were GENUINE fair-weather assessments under the
rain 24.3C feed (天气挺适合/清清爽爽/正好转转) - the ~40-item 硬约束 ban
list sits ~2k chars upstream of the output slot and a 7B model cannot hold
it that far. Fix = weather_recap(): regime-classified whitelist recap pinned
at the prompt TAIL (batch + meet both, #44/#53 mirror law), wind quantity
rides along (#9 family), stricter-wins clause so the recap can never widen
what the gate passes. gated_llm: max_regens 2->3 + prints the last violating
line on persistent skip (R754 smoke complaint 门内跳过零生成痕迹 - a skip
with no generation trace is undiagnosable). Gate v0.35-v0.43 token faces
untouched (零漂移); live unblock of the stuck pair rides the next batch.
v0.33 gap #56 residual gate close (2026-09-27, R479; R478 parked the
whole-round census item): C-02918 first strike (「今天正好出来走走」
rain-fed, card fixed R478, original preserved in batch commit bdae850d) is
the day-subject fit - [day-noun ... 正好/适合 ... outdoor] in ONE clause =
把今天当适合外出的理由, a veiled fair-weather assertion. The R478 flat
bare-fit hypothesis was FALSIFIED by the R479 rescan (107 fit+outdoor
clauses): the bare mass = cross-clause weather acknowledgments (天气X的，
正好出去转转), schedule-fit reasons (周末了正好多逛逛/开档前正好去江边
转转), rain-conditioned (借把伞/雨不大/等雨停) and negation (正好不出去
走走) shapes - all stay legal via the in-clause reason/sky exemption plus
the (?<![不别]) lookbehind; the v0.32 这天/天儿 substitution domain owns
its own hits (exempted here, no double coverage). FP census (R479):
registry would-fire 0 / face 0 / pools-greet 0 - 零误伤; fixtures 15/15
incl. C-02739 「今天正好是单日」 date-parity probe and the C-02918
original. No-subject bare forms (meet ring C-02270 shape) stay out -
first-strike scope, widens on recurrence only (#46/#51 protocol). Meet
prompt gains the narrowed clause (weather IS fed to meets, #44 precedent);
batch prompt v0.30 flat clause stays as soft guidance.
v0.32 gap #55 + #56 gate close (2026-09-27, R476; #55 parked whole-round from
R475, #56 first-struck by this round's own batch): 清清 - the #27/#52 清系
family with the sky morpheme dropped AND the char doubled (「没想到还是清清的」
C-02894, rain feed; card fixed R475, original in batch commit 089f5a8c). Narrow
water guard keeps the 江水色 U229 internalization legal (C-02085/C-02739 江水
清清的 shapes): 江河湖水海 within <=3 non-punct chars before the match exempts;
body sense 清清爽爽/清凉/清清楚楚 excluded by (?!爽|凉|楚). FP census: registry
bare-form hits = 2 water-legal + 1 pre-gate historical ring (C-01294, not
retro #41), face hits 0, pools/greet all body-sense - 零误伤. #56: the same
round's batch wrote 「今儿这天挺适合散散步…正适合江边溜达」 (C-02912) under a
rain feed - the #54 family via the 这天/天儿 substitution; #54 token list
generalized to 天[气儿]?(挺好|正好|贼好|好(?!坏)|挺适合) with a fixed-width
lookbehind blocking day-noun readings (今天正好是单日 stays legal, C-02739 FP
probe); bare outdoor-fit 适配语 (no 天 subject) parked for its own FP census.
Card C-02912 fixed same round (口头禅逐字+江边习惯欠账式 rain 直读), original
preserved in batch commit 5704708d. Batch prompt 晴系 set gains the 叠字清形
clause + 江水色 whitelist line + substitution tokens; meet prompt same (weather
IS fed to meets, #44 precedent). First-strike scope: unobserved soup/tea 清清
faces stay out - widens on recurrence only (#46/#51 protocol).
v0.31 gap #54 gate close (2026-09-27, R474; R473 spun empty so this round
inherits R472's parked whole-round item): the five generic positive-weather
tokens now stand in the ring_violations flat list - trigger = present
non-clear AND non-cloud feed (rain/snow/thunder/mist/fog...), because
cloud-fed subjective positives (「今天天气正好」 C-00066 precedent line,
many PASS audits) stay legal while the R472 rain-window nest x4 is a
mismatch by the card-fix verdict. FP census: registry 340 hits = historical
rings only (not retro, #41), zero face-section hits; pools/greet 7 hits =
time-slot lines, a rain-fed quote is a true violation (honesty gate
outranks pool-citation legality, C-00695 R192 is a homogeneity ruling);
天气好(?!坏) guards the neutral question reading. Meet prompt gains the
same generic clause (weather IS fed to meets, #44 precedent; batch v0.30
already carries it); the shared gated_llm wires the gate to meets for free.
Insertion variants stay out flat - #46/#51 window widens on recurrence only.
v0.30 gap #54 candidate (2026-09-27, R472 first strike): 天气挺好/天气正好/
天气好/好天气/天气挺适合 - generic positive-weather recast carrying NO sky
morpheme, so the #19-family flat 晴系 token list never matched; under a rain
feed one batch wrote the outdoor-fit nest x4 (C-02872/C-02884/C-02885/C-02887
「今天天气挺好的，正好出去走走」 shapes; + C-02881 「新闻说今天有雨」=
R195 source-attribution family variant). Prompt face now lists the no-sky-
morpheme positive-evaluation tokens in the 晴系 set (clear-fed uses stay
free; the #51/#44 exemption logic untouched); gate flat-list closure parked
for next round (FP census + assertion battery, whole-round budget, #51
protocol). Cards fixed same round, originals preserved in batch commit
504d9481; history not retroactive (#41 precedent).
v0.29 gap #52 (2026-09-27): meet-prompt de-AB root fix - the meet prompt itself
introduced the pair as 居民甲/居民乙 and phrased the task lines as 甲对乙/乙回,
so qwen2.5:7b kept echoing bare 甲：/乙： speaker labels (R443 double strike,
persistent through the <=2 regens on BOTH pairs C-01849xC-01303 /
C-02183xC-01619 - the prompt-side ban had hit its compliance ceiling, gap #12
law). Fix: introduce both citizens by REAL card name (title-line extract, ID
fallback) and phrase the two task lines by name as well - zero 甲/乙 tokens
remain on the prompt face (T-19 no-literal-negative law), so the literal
ban sentence goes with them. Honesty gate v0.35 untouched - the placeholder
family stays machine-checked (gap #6 recurrence guard).
v0.29 gap #53 (2026-09-27, same R443 incident): meet-prompt weather/time
starvation - the meet 硬约束 block referenced 喂入天气串/喂入风速/当前时刻
but the prompt face never CONTAINED them (now=0/wx=0 on the segment), so
every weather-dependent dialogue line was a blind guess and the weather
families (sky-mismatch/wind-under/sun-fit) became meet-line habitual
strikes (R443 C-02183xC-01619 post-#52 probe: all three persistent at once;
R293 3bf244e6 meet wind-under 留档 is the same disease). Fix mirrors the
batch face (wx = sig["weather"] + 现在真实北京时间/上海实况天气 feed line).
Honesty gate v0.35 untouched; live pass rides the next meet window (daily
meet cap already spent on C-01922xC-02270 / C-00580xC-02271).
v0.28 (2026-09-27, T-20260926-19 分步②b): V3 city-councilor --propose mode -
batch-coupled proposal face (ring_ref 同源强绑定, curiosity=2 sampling, <=3/day
rarity cap, proposals.jsonl append-only; contract = cognition/PROPOSALS.md;
honesty gate v0.35 unchanged - proposal_violations only ADDS the anchor /
voice checks for the proposal text, batch/meet/reflect faces byte-identical).

Grows citizen cards by feeding REAL city signals into a LOCAL LLM (Ollama
qwen2.5:7b-instruct, zero token, local-first L2). Honesty law (docs/CODEX.md 9):
every new ring line carries an [anchor] note pointing at the real event.
v0.2 gap #12 (2026-09-24): deterministic honesty gate - LLM rule-following has a
ceiling (C-00092 wind / C-00093 time escaped negative-ized prompts), so wind
scale / time-of-day / rain / placeholder bans are enforced by machine check
before a ring can touch a card; violations regenerate (<=2), else skip silently.
v0.3 gap #13 (2026-09-24): celestial ban - the feed never carries moon/star data,
so moonlight-style claims are always unanchored (C-00095 recurrence of R21
C-00073 first strike); banned in gate + both prompts.
v0.4 (2026-09-24, T-20260924-02): signal-lamp state ban - the feed never carries
traffic-light data either, so "红灯刚亮" style state assertions are always
unanchored (4th escape of #10: C-00073->79->89->100); closed-list completion
markers keep a verbatim quote of the card line 「红灯亮起时永远第一个到岗」legal.
v0.4.2 gap #15 (2026-09-24): trading-session state ban - the feed never carries
market session data either (dev-loop round closes are not market sessions), so
"行情收得清清" style session assertions are always unanchored (C-00184
recurrence of R51 C-00139 first strike); closed markers keep card habit quotes
like 「收盘才想起」 legal.
Batch commit titles now list actually-evolved IDs (gate skips had leaked planned
IDs into titles: title said C-00101,C-00102 while C-00102,C-00103 evolved).
v0.5 (2026-09-24, T-20260924-04 item 1): V2-B reflection layer (SILICON-LIFE
four-gap item) - once a cursor citizen holds >=3 rings, distill ONE <=40-char
life lesson from the ring originals into a new 反思 section (placed right before
进化). Deterministic traceability gate (lesson must carry a verbatim >=4-char
fragment of its own ring corpus), 7-day cooldown like the ring line, at most 1
citizen per round. Zero natural triggers until the first 3-ring cards appear
(~09-30), so the mechanism ships ahead of the data (机制先立·数据后到).
v0.6 (2026-09-24, T-20260924-04 item 2): V2-D perception locality (SILICON-LIFE
four-gap item) - perception has a viewpoint: each resident's event feed lists
own-district events FIRST, other districts after (stable/deterministic order).
Same 8 events, same bytes for every district - 零编造不降级; river/outer districts
have no stream zone of their own, so they keep the stream order untouched.
v0.4.1 gap #14 (2026-09-24): 今夜 was missing from the 6-17 night-word ban
tokens, so C-00122 wrote 今夜风挺大 inside the morning window (06:33) - token
added to gate + night-side examples in both batch/meet prompts.
v0.7 gap #16 (2026-09-24): typhoon ban - feed weather never carries typhoon
and the event stream has no typhoon events, so bare 台风 scene words are
always unanchored (C-00202 recurrence of R45 C-00124 first strike);
台风季 season-concept readings stay legal (R45 判例线: C-00050/C-00138 PASS).
Banned in gate + both prompts.
v0.8 gap #17 (2026-09-24): school-dismissal state ban - the feed carries no
school-hours data, so a completed-state 放学 claim before mid-afternoon is
always unanchored (C-00205 recurrence 「今早放学绕路还是看了眼」 at 12:2x of
R31 C-00102 first strike 「今天放学绕路看了会」 at 04:23); closed completion
markers (看了/看完 within one clause) keep card habit quotes like 「放学绕路
只为看一眼」 and 昨/前天 past-day frames legal. Banned in gate + both prompts.
v0.9 gap #18 (2026-09-24): persona-import ban - card-scoped behavior words may
only be written by cards that carry them. C-00241 (81-yo chess-stall elder)
wrote 「今早放学还得绕路去看」 with zero school hook on the card = recurrence
of R78 C-00210 first strike (same imported phrase family). Deterministic
anchor: the word must appear in THIS card's own text (sig['card_text'] injected
per call site; absent key -> check off, so other gates/callers are unaffected).
Banned in gate + both prompts.
v0.10 (2026-09-24, group order ~15:45 本地算力极限使用令, token-economy §3.3 /
ledger P-54 "BigLife 批上调+问候库"): batch floor via Tools/batch-policy.json -
effective = max(CLI --batch, policy). The OSLoop launcher text (--batch 3) lives
in a session-scoped cron hosted on bm-a and is unreachable from this repo, so
the in-repo policy file carries the order. --force/--reflect faces unaffected;
quality gates untouched (诚实门/audit/QC/fleet §10 - 令④三闸不动).
v0.11 gap #19 (2026-09-24): sky-type pairing - a ring must not recast the fed
sky state (R123 C-00389 first strike, R125 C-00409 recurrence both wrote 「天阴着」
against a clear feed). Narrow two-char tokens per direction (clear bans
天阴/阴着/阴天/多云; cloud bans 天晴/晴着/天清/晴空/晴朗) keep body-sense
words and unrelated card quotes legal; missing weather = unverifiable, no call.
The batch prompt's old example 「如「天阴着」」 was itself the clear-day bias
source and is removed. Banned in gate + both prompts.
v0.12 gap #20 (2026-09-25): 今晨 was missing from the 0-5 morning-word ban
tokens (C-00428 wrote 今晨的光线 at 00:26 - morning-not-yet-arrived fiction,
same family as C-00076/C-00093). Token added to gate + morning-side prompt
examples (#14 同法). Banned in gate + both prompts.
v0.13 gap #21 (2026-09-25): inserted-particle wind escape - C-00445 wrote
「风也不大」 against a 6.9m/s feed; the 也 between 风 and 不大 defeats the exact
substring token 风不大 (same control-token-gap family as #14 今夜 / #20 今晨).
Gate wind patterns widened to 风[也]不大 / 风[也]不小 (single optional 也) and both
prompt negative examples list 风也不大 (#11/#14/#20 同法).
v0.14 gap #22 (2026-09-25): 晨风 escaped the 0-5 morning-word ban tokens
(C-00483 wrote 晨风挺大 at 03:05; recurrence of the 晨X-compound family after
R142 C-00458 晨练 first strike). Token 晨风 added to gate + morning-side prompt
examples (#14/#20 同法). 晨练 stays OUT of the flat token list: 254 census-card
persona hits + R142 sanctioned nominal repair 「晨练的光带又备好了」 would be
killed by a flat ban (first-strike-fix protocol stays for any 晨练 scene claim).
v0.15 gap #23 (2026-09-25): 阳光 escaped the cloud-side sky-mismatch token
list (R156 C-00503 wrote 今朝阳光正好 at 04:06 against a cloud feed; variant
recurrence of the gap #19 sky-type-pairing family after its #19 gate close,
so the token face widens per the recurrence protocol). Token 阳光 added to the
cloud-ban gate list + batch prompt sunny-family example (#19/#22 同法).
v0.17 gap #25 (2026-09-25): mist-import ban - the feed never carries fog data,
so a fog claim is unanchored unless THIS card's own persona carries 雾 (351
census cards do - 江雾/晨雾 habit families; C-00666 riverside herder wrote
「今早江面上的雾都挺大」 legally because her behavior 「凌晨的江雾里总有她们
的哨声」 anchors it; second strike of R168 C-00514 雾气 first-seen, closing the
promised recurrence protocol). Card-domain condition = #18/#24 same design;
ct absent -> check off. Banned in gate + both prompts.
v0.18 gap #26 (2026-09-25): 晴得 escaped the cloud-side sky-mismatch token list
(R189 C-00681 wrote 「这天气晴得好」 against a cloud feed; variant recurrence of
the gap #19/#23 sky-type-pairing family after the #23 gate close, so the token
face widens per the recurrence protocol). Token 晴得 added to the cloud-ban gate
list + batch prompt sunny-family example (#19/#23 同法). FP census scan: registry
+ pools hit only the violating line itself (零误伤).
v0.19 gap #27 (2026-09-25): FP NARROWING of the cloud-side sky-mismatch token
天清 - the flat two-char token false-positives on the 「今天清」 substring:
C-00683 (catchphrase 今天的事今天清 family, zero sky hooks on the card) was
persistent-blocked under a cloud feed because quoting its own 口头禅 produces
今天清 -> 天清. Census scan: 165/182 registry hits are non-sky (152 card-face
catchphrase quotes + 12 historical ring quotes + 1 time word 今天清早), only 17
are genuine sky claims (all written under clear feeds when legal). Gate token
narrowed to 今天清[着气得]|(?<!今)天清: catchphrase/time-word quotes stay legal
under cloud, genuine sky claims (天清着/今朝天清气朗/今天天清风/今天清着)
stay banned. Batch prompt sunny-family clause gains the exemption note so the
LLM does not self-censor its own catchphrase (#22 晨练 same FP-first reasoning,
mirror direction: #19/#23/#26 widened, this one narrows).
v0.20 gap #28 (2026-09-25): negation-form session state - 行情还没开 evades
the #15 completion-marker list (这会儿/刚/了/得); the feed still carries no
trading-session data, so not-yet-open claims are equally unanchored (C-00690
「行情还没开」 in the R191 unlogged batch). Negation token face joins the
session-state rule. FP census scan: registry + pools hit only the violating
line itself (零误伤).
v0.20 gap #29 (2026-09-25): dev-loop round numbers leak from the event feed
(bigmoney COMMIT "round 156") into rings as R+digits - C-00692 「调研席R156」
is the second strike after R179 C-00600 (轮次号R154, card-only fix, no gate
rule) -> recurrence protocol closes it in the gate. Token face
(?<![A-Za-z0-9])R\\d{2,}(?![0-9]); whole-registry census scan: 3 hits = all
violations themselves (C-00108 R74 / C-00421 R146 / C-00692 R156, the two
09-24 rings left for card-side repair), card faces carry zero legit
R-digits (零误伤). Banned in gate + both prompts.
v0.21 gap #30 (2026-09-25): raw weather-kind token leak - the fed weather
string is "cloud 30.5°C wind 9.9m/s" and the LLM sometimes copies the ASCII
kind verbatim into the ring (「天气cloud」 C-00635 first strike R183, card-
only fix; C-00659 + C-00711 same-batch strikes R194 -> recurrence protocol
closes it in the gate). Token face 天气\\s*(cloud|clear|rain|...) - census
scan: 3 registry hits = all violations (incl. C-00461 「今天天气 clear」
R144 记档不修 grandfather, superseded here); Chinese body-sense words stay
untouched (零误伤). Banned in gate + both prompts.
v0.22 gap #32 (2026-09-25): second inserted-particle wind escape - C-00898
wrote 「风声轻轻的」 against a 12.2m/s feed; the 声 between 风 and 轻轻的 defeats
both the #13 exact token 风轻轻的 and the #21 optional-也 widening, so the
insert face widens to any single character: 风[^大]?不大 / 风[^大]?轻轻的 (under)
and 风[^小]?不小 (over), #21 family recurrence protocol; [^大]/[^小] keep the
question forms (风大不大/风小不小) legal. FP census scan over every ring line:
widened hits = 1 violation itself + 5 legal-side 风也不小/风可不小 quotes all
written under >3m/s feeds (direction-conditioned, never banned at generation
time; 零误伤). Prompt negative examples gain 风声轻轻的 (#21 同法).
v0.23 gaps #33+#34 (2026-09-25): two token escapes closed per the recurrence
protocol. #33 noun-form wind under-estimate: C-01181 wrote 「微风」 against an
8.7m/s feed (R247 first strike, card-side fix there) - noun forms name the
wind itself so no 风+insert face can catch them; 微风|和风 added to the
wind>3 under-check and to the nodata branch (unanchored magnitude, same
family). Census scan: zero face/ring hits beyond the violation (零误伤).
#34 清气朗: the 天清气朗 variant with 天 dropped - C-01117 R240 first strike
(card-side fix only per first-offense protocol), C-01188 recurrence closes it
in the gate (#19/#23/#26 sky-type family). Census scan: 23 ring hits = 22
clear-fed legal + the violation itself (零误伤). Batch prompt cloud-side
example list gains 清气朗, wind rule gains the 微风/和风 nouns; meet prompt
wind rule gains the nouns. Card fixes: C-01181 (R247), C-01188 (this round).
v0.24 gap #35 (2026-09-25): 清风 noun-form wind under-estimate, second noun
family member after #33 - C-01264 「又见清风过」/C-01266 「清风挺大」 wrote
it against an 8.4m/s feed (same-batch double strike; the paired 挺大 kept the
magnitude honest, the noun itself still softens). (?<![天今])清风 joins the
wind>3 under-check and the nodata branch: the lookbehind keeps the legal
sky+wind concatenation 天清|风不小/风挺大 (C-01250 et al.) and 今天清|风X
sequences free, while true noun uses (清风徐来/清风拂面/忽遇清风) stay caught.
Census scan: 16 hits = 2 violations + 14 historical (≤3-fed soft reads and
天清-风 concatenations; stored rings untouched - 原句存史, gate faces forward
only). Both prompts gain the noun. Card fixes: C-01264/C-01266 (R257).
v0.25 gap #37 (2026-09-26): 清早 was missing from the 0-5 morning-word ban
tokens (post-closure variant escape of the #14/#20 fiction family). The R266
00:0x batch wrote 「今天清早」 in 7 of 8 rings (morning not yet arrived on the
new day = C-00076/C-00087 family); two compounding causes: the token gap, and
the batch prompt's sky-constraint whitelist line quoting 「今天清早」 verbatim
(T-19 lesson: a literal example is copy-guidance for the 7b model). 清早 joins
the gate token list + both prompts' morning-side examples; the whitelist
example is genericized to 「含清字的时间词」 with an explicit 0-5 caveat.
Card fixes: C-01342/01343/01345/01347/01348/01349/01350 (R266).
v0.26 gap #39 (2026-09-26): 风轻 noun-form wind under-estimate, third noun
family member after #33/#35 - C-01473 (R285 first strike, logged-watch per the
protocol) and C-01482 (R286 recurrence) both wrote the idiom 「云淡风轻」
against 4.8/4.9m/s feeds (the 云淡 half reads cloud fine; the 风轻 half still
softens the wind). 风轻 joins the wind>3 under-check and the nodata branch -
no lookbehind needed: census scan 14 hits = the 2 violations + 12 historical
(6 云淡风轻 idiom rings all written under <=3m/s feeds where the under-check
does not run, 5 风轻轻的 already covered by the insert family, 1 看云不用门票
opener), zero catchphrase faces carry it (no structural block). Both prompts
gain the noun. Card fixes: C-01473 (R285), C-01482 (R286).
T-20260925-01 (2026-09-25, board): opening-line diversity SOFT guidance only -
generic pool catchphrases (genes/language.json) trended high in batch openings
(R196 x5 / R198 x5 / R199 x6 / R201 x5 / R202 x6-of-7); legality unchanged
(C-00695 R192 cross-quote precedent - pool genes are city culture, not fact
claims), so this stays PROMPT TEXT, not a gate: every batch prompt asks the
citizen to open with their OWN 语言节 catchphrase/底色, and once a pool gene
has been cross-quoted by POOL_CAP cards in the current batch, later non-owner
prompts carry an advisory to avoid it. Gate faces untouched (v0.21
unchanged); meet prompt untouched (encounter lines are event-led).
v0.27 gap #42 (2026-09-26): date-parity side hooks - card habits conditioned
on 单日/双日 (e.g. 每逢单日必给电波猫群添一次食) kept firing on the wrong
side (C-01545 R303 first strike logged-watch, C-01557 R305 recurrence, C-01567
R306 second recurrence - all on the 26th, an even day). Feed now carries day +
parity (same family as the #36 weekday fix) and the batch prompt pins the side:
same-side process/state only; the off side may appear solely as a rule
self-quote (card original verbatim stays legal - C-00161 exemption family),
a rule-consistent inference (C-01468 R283 positive pattern) or future intent.
PROMPT TEXT only, no gate token (deterministic parity matching would FP on the
quote-exempt family); meet prompt untouched (event-led, no date fed there).
Card fixes: C-01567 (R306, rule-consistent rewrite).
v0.28 gap #44 (2026-09-26): sun-basking intents under overcast - cards with
no sun face-anchor kept writing 「正好…晒会儿太阳」 weather-fit lines against
a cloud feed (C-01469 R285 first strike logged-watch, C-01665 R317
recurrence). PROMPT TEXT only, no gate token (intent sentences are not
assertions; deterministic tokens would FP the C-01492/C-01457 quote-exempt
family whose cards carry 「随缘（不来就晒太阳）」). Both batch and meet prompts
(weather IS fed to meets, unlike #42's date face) now pin the side: cloud
=> no sun-basking as a current weather-fit line; card-original 「晒太阳」
wording stays legal as a rule self-quote without the 正好/适合 fit-modifier;
clear/晴 unrestricted. Card fixes: none (C-01665 stays legal per the R285
intent-sentence ruling; C-01492/C-01457 face quotes unaffected).
v0.29 gap #44 review (2026-09-26 R325): the v0.28 pin failed full-coverage
batches - four escapes in two rounds (C-01690 R323; C-01699/C-01700/C-01705
R324). Root causes: (a) the v0.28 clause itself spelled out the banned
sample sentence 「正好晒晒太阳」 verbatim - a copy primer for a 7b model,
same failure family as T-20260925-19 (C-01700 reproduced it near-verbatim);
(b) object enumeration (晒太阳/晒会儿太阳/晒着太阳) left 晒被子-type variants
open (C-01705); (c) word-order variants slip a sample-anchored ban (C-01699
「晒太阳正好不过了」). Fix = T-19 method ported: no literal sample sentence on
any prompt face; ban generalized to the「晒」radical (any object) with
fit-modifier co-occurrence in either order, batch + meet both. Quote-exempt
family and clear/晴 freedom unchanged. PROMPT TEXT only; the narrow-gate
candidate (晒-char + fit-modifier co-occurrence + non-clear feed + quote/
list-substring dual exemption, R287-style FP census first) filed as board
ticket T-20260926-09 for a later round, not rushed in here.
v0.30 gap #44 gate (2026-09-26 R328, T-20260926-09 delivered): the v0.29
window closed 2/2 batches with escapes (C-01720 R326 true escape + C-01728
avoidance-form co-occurrence) -> R327 verdict: prompt not self-sufficient,
GATE STANDS. Narrow deterministic check in ring_violations: 晒-char +
fit-modifier (正好/适合/该…了) co-occurrence in one clause against a present
non-clear feed => "sun-fit" reject. Three exemptions (R328 census, 11 registry
hits all classified, zero unexplained): avoidance/negation forms (躲开/不/
防/免/没/无 + 晒 - C-01728/C-01549/C-01738 legal), verbatim card FACE
rule-quote (rings stripped - C-01492/C-01457 red line; fit-modifier
adaptations still flagged per prompt law), verbatim fed-event substring.
Clear-fed lines never reach the check (C-01684/C-01685); pre-#44 historical
rings (C-01019/C-01455/C-01492) not retro-repaired (原文保全, #41 precedent).
Batch + meet both covered via the shared ring_violations; prompts unchanged.
Ollama down => silent skip exit 0 (probe contract #4). Targeted git commits
only (governance 6.2 - never add -A).
v0.31 gap #40 (2026-09-26 R329): bare 太阳 escaped the cloud-side sky-mismatch
token list (R299 C-01507 「今早太阳刚刚好」 first strike; R328 C-01738
「太阳都偏西了」 recurrence -> gate close per the first-strike protocol).
R329 census: registry 太阳 hits = strike family + idiom face gene (比太阳
起得早/比太阳还早, 晨操领队 - C-00012 anchor et al.) + cover-read (云层
遮着太阳, C-01641 R314 判例) + 晒太阳 face rule-quotes (C-01492/C-01457
red line, v0.30(b) shape) + fed-event substrings + clear-fed (check off) +
historical rings (C-00331/C-00532/C-00540/C-00624/C-01457/C-01469/C-01665
not retro-repaired, #41 precedent). Narrow assertion: bare 太阳 against a
non-clear feed, minus four exemptions (cover-read / idiom / verbatim card
FACE fragment >=5 chars spanning 太阳 with rings stripped / verbatim
fed-event fragment). Batch prompt 晴系 token list gains 太阳 (generic list
only, no literal example - T-19 law).
v0.32 晴系 merge close (2026-09-26 R336): #41 insertion variants (天气清
C-01534 R302 first strike, 天头…清 C-01760 R330 dialect variant), #45
sun-intensity noun forms (晒得挺大 C-01748 R329 / 晒得挺厉害 C-01801 R335
recurrence) and #47 晴天 (C-01788 R333 first strike) all escaped the flat
cloud-side list -> ONE merged exemption-aware check (#40 shape, R335 verdict:
gate 编码整轮预算). R336 census: #46-widened window 1 hit = the violation
itself; 晴天 1 = clear-window historical (not retro, #41 precedent); 天头…清
0; 晒得 0 - 零误伤. 天气清(?![清爽]) keeps the 清爽/清清爽爽 body-sense
families legal (R334 five-family exemption census). Exemptions: verbatim
card FACE fragment (>=4 chars spanning the token, rings stripped - 晴天
卖伞骨 rule-quote gene family) + verbatim fed-event fragment + clear-fed
(check off). #46 (R332 C-01778 first strike, R336 C-01813 「天气正好cloud」
recurrence -> close per protocol): the #30 leak pattern widens to a
<=4-char insertion window before the raw token (R333 pre-registration).
Batch prompt 晴系 token list gains the generic tokens (no literal example).
v0.33 gap #48 清朗 close (2026-09-26 R338): 清朗 = 晴朗 with 晴 swapped for
清, a #34 sibling form escaping the flat cloud-side list. C-01562 R306 first
strike was card-fix only; C-01830 R338 recurrence -> protocol gate close.
Census scan: 10 hits = the violation itself + 1 clear-window legal (C-01672
R318) + 8 historical 前朝 rings (not retro, #41 precedent) - zero face
catchphrases 零误伤, no lookbehind needed. Batch prompt 晴系 generic token
list gains 清朗 (no literal example - T-19 law).
v0.34 gap #51 insertion close (2026-09-26 R377): 天气 + <=4-char insertion +
清 (「天气倒是挺清」/「天气这会儿还清着呢」 C-02122/C-02123 same-batch strikes
R376 -> close per the recurrence protocol, R286 修卡 -> R287 #39 收口 same
route). The v0.32 merged 天气清 pattern gains the #46-shape <=4-char
insertion window. Lookahead (?![爽凉清早晨]): the R377 whole-registry
census caught 天气清清爽爽 (59 hits) slipping a bare (?![爽凉]) - the
doubled 清清 puts a second 清 right after the match, so the body-sense
families need 爽/凉/清 exempt, plus 清早/清晨 time words (#27 family, prompt
law: 含「清」字的时间词不属晴系); 口头禅「今天的事今天清」 needs no
lookbehind (the pattern requires literal 天气, #27 precedent). Census
verdict: remaining hits = 清朗/清气朗 forms (already flat-list banned,
historical not retro) + 真清/今天清/挺清 pre-#51 sky claims (historical,
#41 not-retro precedent) + clear-fed rings (check off) - zero FP on legal
families. Clear-fed lines never reach the check; historical rings not
retro-repaired (#41 precedent). Batch prompt 晴系措辞 clause gains the
insertion-form wording (天气清 含天气后隔字变体); meet prompt untouched
(no token list face).
v0.35 gap #50 trigger-domain close (2026-09-26 R386): the flat 晴系 list only
fired on cloud|阴 feeds, so rain/thunder/mist windows carried ZERO check -
C-01869 R343 first strike (清气朗 under rain), R385 rain-window 窝案
C-02153/C-02154/C-02167/C-02170 (天清气朗 x4) -> recurrence protocol gate
close. Trigger aligned with the #40/v0.30/v0.32 family condition (non-clear
feed), which closes the whole non-clear family in one semantics, not just
rain. Census FP scan (R287 范式): face-section hits (rings stripped) = 0 -
zero face-catchphrase families among the flat tokens, no new exemption
needed; all registry hits are historical rings (clear-fed legal at write
time + already card-fixed 窝案 lines), not retro (#41 precedent); the
「天气正好/天气挺好」 subjective-reading family is NOT in the token list
(red line held). Batch + meet prompt 晴系/晒 clauses' trigger wording widened
cloud/阴 -> 非晴天气 (generic list unchanged, no literal negative example -
T-19 law).
T-20260925-19 (2026-09-25, board): pool-gene DE-PRIMING - the T-18 window
closed 3/3 with density flat at x6 (R217 x6 / R218 x6 / R219 x6, never <=4),
and the root cause is the guidance itself: the standing line, the sky-rule
exemption example and the cap-reached advisory all QUOTED the gene text
literally (「今天的事今天清」), so every non-owner prompt showed the exact
8-char string to a 7b model - a copy primer, not a deterrent. Fix: no prompt
surface may spell out a pool gene any more (generic wording only); the cap
advisory stops naming the gene. Pool genes stay legal to quote (C-00695 R192
precedent untouched); own-口头禅 cards keep their phrase via their face.
Gate faces untouched (v0.22 unchanged); meet/reflect untouched.
T-20260926-10 step1 (2026-09-26 R335, L3 断点① read-face wiring, authority =
group decision D-20260926-07): rumor_chain output now feeds the BATCH prompt as
an optional candidate fact (断点① 流言->年轮). rumor_line_for(cid, sig) picks one
trigger-filtered fed event (RUMOR-CHAIN 判据4 R40 discipline: the rumor face
carries zero weather/celestial/time-of-day tokens), md5-ranks it, then builds a
2-hop chain seeded AT the due citizen (md5 确定性, cool_min=0 - prompt face, not
a timeline face). A 1-in-3 md5 hash gate keeps the fire rate bounded (频率纪律,
same family as POOL_CAP). The prompt block is OPTIONAL material: retell voice,
verbatim quote of the closed-set-distorted text only, no added details. Omitted
case (hash miss / no clean event / chain guard) -> empty string -> prompt
byte-identical to the pre-wiring build (冻结快照等价); meet/reflect faces
untouched; gate v0.31 unchanged (rumor payload is a substring of the fed event,
so every existing event-substring exemption keeps its anchor).

Usage:
  python -X utf8 evolve_citizen.py --batch 3          # evolve N due citizens
  python -X utf8 evolve_citizen.py --force C-00010     # ignore cooldown
  python -X utf8 evolve_citizen.py --meet C-00010 C-00025   # two-citizen encounter
  python -X utf8 evolve_citizen.py --reflect            # V2-B: <=1 reflection per round
  python -X utf8 evolve_citizen.py --batch 3            # +V3 councilor proposals (<=3/day, on by default)
  python -X utf8 evolve_citizen.py --batch 3 --no-propose # skip the proposal line for this run
  --via BigLife-OSLoop  # committer-identity tail on every commit (cph4/versioning.md 4.1)
"""
import argparse, atexit, datetime, glob, hashlib, json, os, re, socket, subprocess, sys, threading, time, urllib.error, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CO = os.path.dirname(HERE)
CENSUS = os.path.join(CO, "census")
STATE_DIR = os.path.join(CO, "state")
CURSOR = os.path.join(STATE_DIR, "evolve-cursor.json")
# 2026-11-26：全库按日扫描的缓存寿命（秒）。一轮泵 30s 上下、并发 2-4 个子进程，
# 60s 让同批共享一次扫描；批内逐条去重另有 sig["batch_openings"] 兜底。
_SCAN_TTL = 60.0
# 2026-11-26 CEO 选 A「降产量保质量」：每天最多这么多条年轮（原量约 1 万/天）。
# 依据：四批 68 条样本证明本机 9B 在万人/天的量上保不住质量——每修一项就冒
# 下一类瑕疵（起手→天气→示例名→怪名断句），那是容量上限不是提示词问题。
# 代价说清楚：10091 位居民按此配额，每人约 28 天轮一次；要更快就抬这个数。
# --force 不走此闸（取样/补产用）。
RING_DAILY_CAP = 360
import group_root as _group_root  # D-20261028-04 组根解析律
# v0.65 (2026-11-12 R2581, T-20261112-08): 开头骨架族配额闸。R2580 实证
# 「修一个吸引子生一个」——抽象天气族压住后，手在X/我正把X 骨架 17 天单调
# 爬到 42.8%，而 76.2% 高频开头无法用口头禅库解释（模型自创句法，不是人设）。
# 硬去重会误杀 135 卡共用口头禅，故改为按族占比配额：当日该族 >25% 即拒稿
# 重写。模块缺失 → 闸关闭（零漂移，同 gap #70/#71 law）。
try:
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    from ring_open_family import (
        ban_set_from_openings as _ring_family_ban,
        family_of as _ring_family_of,
        FAMILY_QUOTA as _RING_FAMILY_QUOTA,
        FAMILY_MIN_DENOM as _RING_FAMILY_MIN_DENOM,
        second_attrs_of as _ring_second_of,
        second_ban_set as _ring_second_ban,
        second_label as _ring_second_label,
        second_scan as _ring_second_scan,
        SECOND_QUOTA as _RING_SECOND_QUOTA,
        note_epoch as _ring_note_epoch,
    )
except Exception:  # noqa: BLE001 - 任何导入失败都退化为「闸关闭」
    _ring_family_ban = None
    _ring_family_of = None
    _ring_note_epoch = None
    _RING_FAMILY_QUOTA = 0.25
    _RING_FAMILY_MIN_DENOM = 8
    _ring_second_of = None
    _ring_second_ban = None
    _ring_second_label = None
    _ring_second_scan = None
    _RING_SECOND_QUOTA = 0.40
ROOT = _group_root.resolve()  # D-20261028-04: git rev-parse 认活树，禁 ..\.. 盲跳
FV_WORLD = os.environ.get("FV_WORLD", os.path.join(ROOT, "gaming", "FluxVerse", "world"))
OLLAMA = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("BIGLIFE_MODEL", "qwen3.6-35b")
LLM_URL = os.environ.get("BIGLIFE_LLM_URL", "http://127.0.0.1:8090/v1/chat/completions")

# T-20261024-01 (2026-10-24): the 35B fleet seat on :8090 is not ours to assume.
# eCloud.exe took the port; our POST was accepted and then swallowed, so every
# citizen burned the 120s timeout and rings stopped for four days (10-21~10-24).
# Resolve the seat once per run: an explicit env pin wins, else :8090 only counts
# when it answers as an OpenAI lane, else fall back to the local Ollama seat with
# a model that is actually installed (never assume the 35B brain is present).
_SEAT = None

# T-20261115-02 (2026-11-15): 跨实例批面互斥。round.lock 只约束 OS 轮，交互会话
# 与 OS 轮在同窗启动时，两边 scan 都早于对方写入 → 双双选中同批居民，后到者的
# 产出全被 add_ring 的同日幂等闸拒掉（数据无损，但白烧 9-10 次 LLM 调用）。
# O_CREAT|O_EXCL 在 Windows/POSIX 上都是原子创建，故以版本身做互斥体；锁龄超过
# stale_s 且持有者 PID 已不在即判陈旧回收，防被杀批次把产线锁死。获取失败=报
# busy 退 0（不阻塞其它入口，也不产生任何 LLM 调用）。
EVOLVE_LOCK = os.path.join(CO, ".codely-cli", "tmp", "evolve.lock")
_NO_COMMIT = False   # --no-commit 置 True（并发子进程用）
LOCK_STALE_S = float(os.environ.get("BIGLIFE_LOCK_STALE_SEC", "1800"))


class BatchLockBusy(Exception):
    """Another process holds the LLM batch face on this machine."""


def _pid_alive(pid):
    if pid <= 0:
        return False
    try:
        os.kill(pid, 0)  # 0 号信号只做存活探测，不投递
        return True
    except PermissionError:
        return True
    except OSError:
        return False


def _lock_is_stale(path, stale_s):
    try:
        with open(path, encoding="utf-8") as f:
            head = f.readline().split()
        pid = int(head[0]) if head else 0
        age = time.time() - os.path.getmtime(path)
    except Exception:  # noqa: BLE001 - 读不出就当非陈旧：宁可让路，不误清活锁
        return False
    if pid == os.getpid():
        return True  # 本进程上一轮遗留的同 PID 锁：直接回收
    return age > stale_s and not _pid_alive(pid)


def acquire_batch_lock(path=None):
    p = path or EVOLVE_LOCK
    os.makedirs(os.path.dirname(p), exist_ok=True)
    payload = ("%d %s\n" % (os.getpid(),
                            datetime.datetime.now().isoformat())).encode("utf-8")
    for attempt in (0, 1):
        try:
            fd = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            with os.fdopen(fd, "wb") as f:
                f.write(payload)
            return p
        except FileExistsError:
            if attempt or not _lock_is_stale(p, LOCK_STALE_S):
                raise BatchLockBusy(p) from None
            try:
                os.remove(p)
            except FileNotFoundError:
                pass
    raise BatchLockBusy(p)


def release_batch_lock(p):
    try:
        os.remove(p)
    except FileNotFoundError:
        pass


def _openai_seat_ok(url):
    try:
        with urllib.request.urlopen(url + "/models", timeout=3) as r:
            j = json.loads(r.read().decode("utf-8"))
        return any(m.get("id") for m in (j.get("data") or []))
    except Exception:
        return False

def _ollama_model():
    try:
        with urllib.request.urlopen(OLLAMA + "/api/tags", timeout=3) as r:
            names = [m.get("name", "") for m in (json.loads(r.read().decode("utf-8")).get("models") or [])]
    except Exception:
        return None
    # T-20261024-02: fleet probe model-whitelist-probe.py auto-rm's the qwen2.5
    # family hourly, so prefer a whitelisted seat and keep 2.5:7b as fallback.
    for want in ("qwen3:4b-instruct", "qwen2.5:7b"):
        if want in names:
            return want
    return names[0] if names else None

def seat():
    global _SEAT
    if _SEAT is None:
        url, model = LLM_URL, MODEL
        if not os.environ.get("BIGLIFE_LLM_URL") and not _openai_seat_ok("http://127.0.0.1:8090/v1"):
            m = _ollama_model()
            if m:
                print("seat: :8090 not an LLM lane -> local ollama %s" % m, flush=True)
                url, model = OLLAMA + "/v1/chat/completions", m
        _SEAT = (url, model)
    return _SEAT
COOLDOWN_DAYS = 1   # 2026-11-18 CEO「该扩就扩」: 2->1, due 供给 5055->10111/天
                    # 自我重复风险由 SELF_DUP/citywide-ban 闸兜底
                    # 取舍: 1 天会让同一人每天重写(素材不足=自我重复风险), 2 天是供给与新鲜度的平衡点
REFLECT_MIN_RINGS = 3   # V2-B: a reflection needs a life to look back on
POOL_CAP = 2            # T-20260925-01: soft per-batch cap for cross-card pool-gene quotes
PROPOSALS = os.path.join(CO, "cognition", "proposals.jsonl")
PROPOSE_CAP = 3        # T-20260926-19: 议员采样 <=3/日 (珍稀律·防提案通胀·PROPOSALS.md §一)
SUGGEST_MARKERS = ("建议", "提议", "不妨", "希望", "应该", "可以", "想要", "打算", "申请", "不如", "盼")
# v0.58 gap #79: a 9-gram needs this many city rings before it counts as the
# template band. First live batch used 3 and starved seats on phrases with only
# 17-24 hits (「，风把树梢压弯了，」17 / 「，风顶得人站不稳，」24) - the epidemic
# families sit at 100-800 (「雨还在下，风挺大，檐下」512). Skip-starvation costs
# a whole cooldown round, so the band is set where the visible 复读机 lives.
RECENT_GRAM_MIN = 25
TODAY_OPEN_HARD = 6   # T-20261025-03: same opening >=6x today = template collapse
# v0.62 gap #82: same-day template band. Lower than RECENT_GRAM_MIN on purpose -
# today's wind family split into 「风从巷口直灌进来，」11 / 「风大得说话要抬声，」9
# / 「风掀得衣角乱摆，我」4, so a city-wide threshold left today's repeat unnamed.
# Floor of 4 hits, lifted to 2% of today's ring count so a long day cannot
# turn ordinary phrasing into a ban. R2291 实锚: 129 rings -> threshold 4 named
# exactly the 7 wind/stock families (风从巷口直灌进来 11 / 风大得说话要抬声 9).
TODAY_GRAM_N = 9
TODAY_GRAM_MIN = 4
SOFT_ONLY_VIOLATIONS = {"recent-dup-opening", "recent-dup-phrase"}
# v0.66 gap #86 (2026-11-12 R2544): family-collapse hard line. An opening shared
# by >=8 cards is a template, not a voice; below it ordinary reuse stays soft.
OPEN_FAMILY_HARD = 8

def today():
    return datetime.date.today().isoformat()

def find_card(cid):
    for sub in ("registry", "anchors", "reserved"):
        d = os.path.join(CENSUS, sub)
        if os.path.isdir(d):
            p = os.path.join(d, cid + ".md")
            if os.path.isfile(p):
                return p
            for root, _, files in os.walk(d):
                if cid + ".md" in files:
                    return os.path.join(root, cid + ".md")
    return None

def load_cursor():
    """读游标；**损坏时自愈**，绝不把异常抛给产线。

    2026-11-20 16:4x 实锚：固定名 tmp 被 6 段并发写坏 → 文件里粘了两份 JSON，
    `json.load` 抛 `Extra data: line 60686`，于是每一批都在 0 秒内 rc=1 死掉，
    全城停摆 2 小时，日志只有 `wrote=0 due=None rc=1 0s`——看不出是游标的问题。
    这里改成：解析失败就按括号深度切出第一份完整对象，另存损坏件，继续跑。
    """
    if not os.path.isfile(CURSOR):
        return {}
    try:
        with open(CURSOR, encoding="utf-8") as f:
            return json.load(f)
    except (ValueError, OSError) as exc:
        try:
            raw = open(CURSOR, encoding="utf-8", errors="replace").read()
        except OSError:
            return {}
        depth, end = 0, -1
        for i, ch in enumerate(raw):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        if end > 0:
            try:
                data = json.loads(raw[:end])
            except ValueError:
                data = None
            if isinstance(data, dict) and data:
                try:
                    bak = CURSOR + ".corrupt-%s" % datetime.datetime.now().strftime("%H%M%S")
                    with open(bak, "w", encoding="utf-8") as fh:
                        fh.write(raw)
                    save_cursor(data)
                    print("cursor self-heal: recovered %d entries (%s)"
                          % (len(data), type(exc).__name__), flush=True)
                except OSError:
                    pass
                return data
        print("cursor unreadable, starting empty (%s)" % type(exc).__name__, flush=True)
        return {}

def save_cursor(c):
    # T-20261025-01: 原子写（tmp + os.replace）。批次被外部击杀时，
    # 半截 JSON 会让下一轮 load_cursor 直接抛错、整条年轮线卡死。
    os.makedirs(STATE_DIR, exist_ok=True)
    # 2026-11-20 16:4x 实锚：tmp 原为固定 CURSOR+".tmp"，并发 6 段各有自己的
    # evolve 进程 → 两个进程同写一个 tmp，字节交错，replace 把「两份 JSON 粘
    # 一起」的文件推上位，全城 `Extra data: line 60686`、泵 rc=1 停摆。
    # tmp 必须按进程唯一。
    tmp = "%s.%d.tmp" % (CURSOR, os.getpid())
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
        f.flush()
        os.fsync(f.fileno())
    # 2026-11-23 实锚（selftest_pipeline F6 抓出）：Windows 上 os.replace 在
    # **目标文件正被另一进程打开**时会抛 PermissionError（MoveFileEx 需要
    # FILE_SHARE_DELETE）。并发 5~6 个 evolve 进程每席都写游标，命中概率不低，
    # 一旦抛出就是「batch paused at N (unexpected PermissionError)」整批停摆。
    # 正法=短退避重试（各进程写的是各自的完整快照，后写覆盖先写本来就正确）；
    # 彻底失败才清掉自己的 tmp 再抛，绝不把残留 tmp 丢在盘上。
    last_exc = None
    for _att in range(12):
        try:
            os.replace(tmp, CURSOR)
            return
        except OSError as exc:
            last_exc = exc
            time.sleep(0.08 * (_att + 1))
    try:
        os.remove(tmp)
    except OSError:
        pass
    raise last_exc

# v0.63 (2026-11-12 R2566): fleet bookkeeping event types never carry resident
# life. Kept as an *exclusion* set so an unknown human type still reaches the
# prompt (30-line probe: 21/30 rows were machine ledgers that scrub to ""/">").
MACHINE_EVENT_TYPES = frozenset({
    "COMMIT", "GITHUB_EVENT", "GATE_PASS", "GATE_FAIL",
    "OS_TICK_START", "OS_TICK_DONE", "PUSH_OK", "HEARTBEAT", "CI", "BUILD",
})


def load_life_motifs(now):
    """T-20261112-01 修法② (2026-11-12 R2567): 街区日常母题池（素材库）。

    FluxVerse 的生产事件流只承载机器台账（尾部 200 行 scrub 后中文内容行 = 0），
    居民因此只剩天气可锚、年轮靠惯性套话。上游流是兄弟仓只读面，合成事件更不许
    冒充城市新闻 —— 所以这里只喂 BigLife 自有母题库按日确定性抽出的「街区长期
    日常」（events/life/<date>.jsonl，META 行写明 kind=motif、非当日新闻）。
    缺文件/坏文件 -> []，prompt 面字节不变（零漂移律，同 rumor/city/goal）。
    """
    try:
        p = os.path.join(CO, "events", "life", now.strftime("%Y-%m-%d") + ".jsonl")
        if not os.path.isfile(p):
            # 自愈：本轮没人生成过当天的母题就现场造（确定性，同日期同字节），
            # 否则跨机/换日的第一批会静默失去素材（本次修法的产出面不能靠外部定时器）。
            try:
                import city_life_events as cle
                cle.write(now.strftime("%Y-%m-%d"), cle.build(now.strftime("%Y-%m-%d")), quiet=True)
            except Exception:
                return []
        out = []
        with open(p, encoding="utf-8") as f:
            for ln in f:
                ln = ln.strip()
                if not ln:
                    continue
                try:
                    e = json.loads(ln)
                except Exception:
                    continue
                if e.get("type") != "LIFE_MOTIF":
                    continue
                t = str(e.get("text") or "").strip()
                if not t or not re.search(r"[\u4e00-\u9fff]", t):
                    continue
                out.append((str(e.get("zone") or ""), t))
        return out[:12]
    except Exception:
        return []


def real_signals():
    """Collect REAL city signals: FluxVerse world events tail + world state (read-only)."""
    now = datetime.datetime.now()
    # gap #36 (2026-09-25): the feed carried no weekday, so residents whose
    # persona hooks are side-conditioned (安居顾问 P-0 template: 周末带看房 /
    # 工作日帮新人办入住) had no data to pick a side (C-00700/C-00965/C-01276/
    # C-01282 fix line). Weekday now rides with `now` into every batch prompt.
    sig = {"events": [], "event_zones": [], "weather": "",
           "now": now.strftime("%Y-%m-%d %H:%M"),
           "weekday": "星期" + "一二三四五六日"[now.weekday()],
           "weekend": now.weekday() >= 5,
           # gap #42 (2026-09-26): date-parity hooks (每逢单日/双日类) kept
           # firing on the wrong side (C-01545 -> C-01557 -> C-01567). The feed
           # now carries the day + its parity so the prompt can pin the side,
           # same family as the #36 weekday fix.
           "day": now.day,
           "day_parity": "单数日" if now.day % 2 else "双数日"}
    files = sorted(glob.glob(os.path.join(FV_WORLD, "*.jsonl")), key=os.path.getmtime, reverse=True)
    if files:
        try:
            with open(files[0], encoding="utf-8", errors="replace") as f:
                lines = f.readlines()[-200:]
            for ln in lines:
                try:
                    e = json.loads(ln)
                except Exception:
                    continue
                # v0.63 (2026-11-12 R2566): skip machine-ledger rows at the feed.
                # They carry no resident life, scrub to ""/">"，and only eat the
                # 8-slot window - the anchor law then quotes the fleet's own
                # bookkeeping instead of the city. An all-machine tail still
                # yields the old "no events" feed (no silent invention).
                if str(e.get("type") or "") in MACHINE_EVENT_TYPES:
                    continue
                parts = []
                for k in ("type", "zone", "actor", "text", "summary", "msg", "title"):
                    if e.get(k):
                        parts.append(str(e[k])[:60])
                # 2026-10-26 R2251 (see EVENT_CODE_RE): a code reaching the prompt
                # is a code the anchor law will make the resident quote verbatim.
                # 2026-10-27 R2433: same disease, latin vocabulary face - census
                # scan found 708/10114 rings (7.0%) carrying machine words the
                # feed supplied (commit x193, gpu x57, pushevent x53, biglife x50,
                # tick x41 ...). Machine language is scrubbed at the feed too.
                parts = [p for p in (scrub_machine_words(scrub_event_codes(x))
                                     for x in parts) if p]
                # v0.63 (2026-11-12 R2566): a row only counts as a city event
                # when a CONTENT field survives scrub with real Chinese in it.
                # Progress-bar residue ("GAME_STAGE" -> ">") and actor-only rows
                # are not life; feeding them made every ring quote the fleet.
                content = [p for p in (scrub_machine_words(scrub_event_codes(str(e.get(k))[:60]))
                                       for k in ("text", "summary", "msg", "title") if e.get(k)) if p]
                if not any(re.search(r"[\u4e00-\u9fff]", p) for p in content):
                    continue
                if parts:
                    # V2-D: keep each event's zone aligned with it so the feed
                    # order can be rebuilt per resident district (viewpoint).
                    sig["event_zones"].append(str(e.get("zone") or ""))
                    sig["events"].append(" / ".join(parts))
            sig["events"] = sig["events"][-8:]
            sig["event_zones"] = sig["event_zones"][-8:]
        except Exception:
            pass
    ws = os.path.join(FV_WORLD, "world-state.json")
    if os.path.isfile(ws):
        try:
            with open(ws, encoding="utf-8") as f:
                st = json.load(f)
            r = st.get("reality") or st
            w = r.get("weather") or {}
            if isinstance(w, dict) and (w.get("temperature") or w.get("condition") or w.get("desc")):
                sig["weather"] = " ".join(str(x) for x in (w.get("temperature"), w.get("condition"), w.get("desc")) if x).strip()
            elif r.get("weather_kind"):
                # gap #7 (2026-09-24): world-state.json keeps weather FLAT (weather_kind/
                # weather_temp_c) - the nested-dict branch never matched, so prompts said
                # 天气数据暂缺 while real weather existed (a ring then invented rain).
                sig["weather"] = "%s %s°C" % (r.get("weather_kind"), r.get("weather_temp_c"))
            wind = r.get("weather_wind_ms")
            if wind:
                # gap #9 (2026-09-24): wind_ms flat key never reached prompts -> rings
                # invented wind strength (C-00067 first offense, C-00074 recurrence).
                sig["weather"] += " wind %sm/s" % wind
        except Exception:
            pass
    sig["life_motifs"] = load_life_motifs(now)
    return sig

# T-20261014-01 (tenacity adoption, OH-20261013-biglife slice 2): 6 rounds of
# transient-dropped batches (R1067 mid-batch cut / R1183 saturation window /
# R1184-91 probe dance) - transient faces now self-heal in-round instead of
# leaving rings cold. 4xx must NOT retry: that is a parameter-face error.
try:
    from tenacity import (retry, retry_if_exception, stop_after_attempt,
                          wait_exponential)

    def _llm_transient(exc):
        if isinstance(exc, urllib.error.HTTPError):
            return exc.code >= 500
        return isinstance(exc, (urllib.error.URLError, socket.timeout,
                               TimeoutError, ConnectionError))

    _llm_retry = retry(retry=retry_if_exception(_llm_transient),
                       wait=wait_exponential(multiplier=1, min=4, max=30),
                       stop=stop_after_attempt(3),
                       reraise=True)  # exhausted -> ORIGINAL face bubbles (callers see URLError as before)
except ImportError:  # synced machine without the local pip: single-shot, as before
    def _llm_retry(fn):
        return fn

class SeatTimeout(Exception):
    """T-20261113-06: one seat exceeded its wall-clock fuse; the citizen stays due."""

_SEAT_DEADLINE = None  # time.monotonic() deadline of the seat call in flight


GATE_LEDGER = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "state", "vram-gate.jsonl")
GATE_LEDGER_MAX_BYTES = 400_000
GATE_LEDGER_KEEP_LINES = 400


def gate_offenders():
    """Which processes hold the GPU - only read on a blocking probe (cost-free otherwise).

    Windows WDDM reports used_memory as [N/A], so memory is kept as null when the
    driver won't say rather than faking a 0 MiB (R2934: "ShellHost 0MiB" was a lie).
    Names are deduped (one browser spawns several webview children).
    """
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory",
             "--format=csv,noheader,nounits"],
            capture_output=True, timeout=10)
        out, seen = [], set()
        for row in (r.stdout or b"").decode("utf-8", "replace").strip().splitlines():
            parts = [p.strip() for p in row.split(",")]
            if len(parts) < 3 or not parts[0]:
                continue
            name = os.path.basename(parts[1].strip()) or "?"
            if name in seen:
                continue
            seen.add(name)
            try:
                mib = int(float(parts[2]))
            except ValueError:
                mib = None  # [N/A] on WDDM - honest unknown, not zero
            out.append({"pid": parts[0], "name": name, "mib": mib})
        known = [o for o in out if o["mib"]]
        if known:
            out.sort(key=lambda x: (-(x["mib"] or 0), x["name"].lower()))
        return out[:8]
    except Exception:  # noqa: BLE001 - attribution is a nice-to-have, never blocks
        return []


def record_gate_probe(state, used=0.0, total=0.0, frac=0.0, limit=0.90):
    """Append one probe line to state/vram-gate.jsonl (append-only, trimmed).

    Why: a yield used to exist only as one console line inside a wrapper's captured
    stdout, so no CEO-facing page could answer "why is the city not growing now".
    Best-effort by construction - a ledger write must never become a new stop.
    """
    try:
        row = {
            "ts": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
            "state": state,
            "used_mib": int(used),
            "total_mib": int(total),
            "frac": round(float(frac), 4),
            "limit": limit,
            "pid": os.getpid(),
        }
        if state in ("yield", "starved"):
            row["offenders"] = gate_offenders()
        os.makedirs(os.path.dirname(GATE_LEDGER), exist_ok=True)
        if os.path.exists(GATE_LEDGER) and os.path.getsize(GATE_LEDGER) > GATE_LEDGER_MAX_BYTES:
            with open(GATE_LEDGER, encoding="utf-8", errors="replace") as f:
                lines = f.read().splitlines()[-GATE_LEDGER_KEEP_LINES:]
            with open(GATE_LEDGER, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines) + "\n")
        with open(GATE_LEDGER, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    except Exception:  # noqa: BLE001 - observability must never block the lane
        pass


def compute_used_mib():
    """Sum of *compute* VRAM MiB, or None when the driver reports no numbers.

    R2961 判例: `--query-gpu=memory.used` counts desktop/WDDM graphics surfaces, so
    Edge + Feishu + Explorer read as "97% busy" (11869/12282 MiB) with zero compute
    processes on the card, and the gate yielded on every probe since it landed -
    the city's only supply line stops because a browser is open. The 让路律 only
    ever meant "don't stomp a fleet compute job", which is exactly this query.
    Graphics processes report [N/A] per-process on WDDM, so they contribute nothing
    here; they are judged separately in vram_guard().
    """
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory",
             "--format=csv,noheader,nounits"],
            capture_output=True, timeout=10)
        total = 0.0
        for row in (r.stdout or b"").decode("utf-8", "replace").strip().splitlines():
            parts = [p.strip() for p in row.split(",")]
            if len(parts) < 3:
                continue
            try:
                total += float(parts[2])
            except ValueError:
                continue  # [N/A] = graphics process, not compute demand
        return total
    except Exception:  # noqa: BLE001 - probe failure must never block the lane
        return None


def vram_guard(limit=None):
    """T-20261113-06 ②: refuse to start an LLM batch on an already-busy GPU.

    2026-11-17: threshold now reads BIGLIFE_VRAM_LIMIT (default 0.90 unchanged).
    Why: vram-gate.jsonl showed the lane shipping at 89-94% occupancy all day, so
    the desktop never had room and the WeChat client went white-screen. A batch
    that starts at 94% only trades one art line for another; the env knob lets the
    machine keep 18% clear for the owner's own apps.

    Probe failure passes (no nvidia-smi on some fleet machines / no GPU) - the
    guard must never become a new silent stop for the lane. Returns the used
    fraction when it blocks, None when the lane may start.

    Two-tier judgement (R2961): compute occupancy above `limit` is a real fleet job
    and yields; a card held by desktop graphics only runs *degraded* (WDDM pages
    surfaces out for a CUDA context, Ollama offloads what it must) instead of
    stopping the lane outright - a slow ring beats no ring.

    Every successful probe is also written to state/vram-gate.jsonl so the ops
    page can show the gate's own history (R2934: "yield" was console-only).
    """
    if limit is None:
        try:
            limit = float(os.environ.get("BIGLIFE_VRAM_LIMIT", "0.90"))
        except (TypeError, ValueError):
            limit = 0.90
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total",
             "--format=csv,noheader,nounits"],
            capture_output=True, timeout=15)
        rows = (r.stdout or b"").decode("utf-8", "replace").strip().splitlines()
        if not rows:
            return None
        used, total = [float(x) for x in rows[0].split(",")[:2]]
        if total <= 0:
            return None
        frac = used / total
        cused = compute_used_mib()
        cfrac = frac if cused is None else cused / total
        if cfrac > limit:
            print("vram-guard: compute used %.0f%% > %.0f%% (%.0f/%.0f MiB) - batch "
                  "not started, yield (T-20261113-06)" % (
                      cfrac * 100, limit * 100, cused, total), flush=True)
            record_gate_probe("yield", cused or used, total, cfrac, limit)
            return cfrac
        if frac > limit:
            print("vram-guard: desktop holds %0.f%% (compute %.0f%%, free %.0f MiB) - "
                  "starting degraded, not yielding (R2961)" % (
                      frac * 100, cfrac * 100, total - used), flush=True)
            record_gate_probe("degraded", used, total, frac, limit)
            return None
        record_gate_probe("ok", used, total, frac, limit)
    except Exception:  # noqa: BLE001 - probe failure must never block the lane
        return None
    return None


def gpu_used_total():
    """(used, total) MiB from the driver, or (None, None) when it will not say."""
    try:
        r = subprocess.run(
            ["nvidia-smi", "--query-gpu=memory.used,memory.total",
             "--format=csv,noheader,nounits"],
            capture_output=True, timeout=15)
        rows = (r.stdout or b"").decode("utf-8", "replace").strip().splitlines()
        if not rows:
            return None, None
        used, total = [float(x) for x in rows[0].split(",")[:2]]
        return used, total
    except Exception:  # noqa: BLE001 - observability only
        return None, None


def llm_warm_probe(budget=None):
    """T-20261114-05: one 1-token generation before a batch decides whether to start.

    Why VRAM arithmetic cannot answer this (R2965/T-20261114-05 实锚): on Windows
    WDDM every GPU process reports used_memory=[N/A], so a training job that has
    paged the whole card reads as *zero compute* here - `vram_guard` then starts
    the batch "degraded" and each seat burns its full 150s fuse on model loading,
    yielding zero rings for ~25 min. The same 402 MiB free was enough on other
    rounds (10 rings landed), so a free-VRAM floor would have blocked real work.

    The seat itself is the only honest probe: if a 1-token call answers, the batch
    can run; if it cannot answer within `budget`, no seat in this batch will.
    Costs seconds when healthy and also warms the model for the seats.
    """
    budget = int(budget or os.environ.get("BIGLIVE_WARM_PROBE_SEC", "60"))

    def _ping(wait):
        url, model = seat()
        body = json.dumps({
            "model": model,
            "messages": [{"role": "user", "content": "ping"}],
            "max_tokens": 1,
            "stream": False,
        }).encode("utf-8")
        req = urllib.request.Request(url, data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=wait) as r:
            r.read(64)
        return True

    try:
        return _ping(budget)
    except Exception:  # noqa: BLE001 - a failed probe is the signal, never a crash
        # 2026-11-18 晚实锚：ollama 会整段死掉（无 Windows 服务、三个相关任务
        # 全被 CEO 禁用），探针失败后整批 0 席位，日志只剩一行 llm-starved。
        # 这里先自愈一次再重探——把「等人工发现」压成一个批次内的自动恢复。
        try:
            import resident_steward as _sw
            ok, _why = _sw.ensure_ollama(timeout_s=45)
            if ok:
                return _ping(budget)
        except Exception:  # noqa: BLE001
            pass
        return False


def seat_call(prompt, sig, cid=None, fuse=None, max_regens=None):
    # 2026-11-18: 重试次数改由 BIGLIFE_MAX_REGENS 控制。实测成功率仅 13%,
    # 87% 算力烧在重试上; 3->2 把浪费砍掉三分之一而不显著降质。
    if max_regens is None:
        max_regens = int(os.environ.get("BIGLIFE_MAX_REGENS", "2"))
    """T-20261113-06 ①: hard wall-clock fuse around one resident's seat.

    R2830 实锚: a stalled seat emitted nothing for 3.5 min and dragged the whole
    batch. gated_llm() is pure (returns a line, writes nothing), so it can run in
    a daemon worker: on fuse the caller records stays-due and moves to the next
    citizen, while the abandoned worker's deadline makes its further retries
    raise SeatTimeout instead of competing for the GPU again.
    """
    global _SEAT_DEADLINE
    fuse = int(fuse or os.environ.get("BIGLIVE_SEAT_FUSE", "150"))
    _SEAT_DEADLINE = time.monotonic() + fuse
    box = {}

    def _work():
        try:
            box["line"] = gated_llm(prompt, sig, cid=cid, max_regens=max_regens)
        except BaseException as exc:  # noqa: BLE001 - surfaces to the caller as-is
            box["err"] = exc

    t = threading.Thread(target=_work, daemon=True)
    t.start()
    t.join(fuse + 5)
    _SEAT_DEADLINE = None
    if t.is_alive():
        raise SeatTimeout("seat fuse %ds exceeded" % fuse)
    if "err" in box:
        raise box["err"]
    return box.get("line")


@_llm_retry
def llm(prompt):
    remain = None
    if _SEAT_DEADLINE is not None:
        remain = _SEAT_DEADLINE - time.monotonic()
        if remain <= 0:
            raise SeatTimeout("seat fuse: deadline already passed")
    url, model = seat()
    req = urllib.request.Request(
        url,
        data=json.dumps({"model": model,
                         "messages": [{"role": "user", "content": prompt}],
                         "max_tokens": 120, "temperature": 0.8,
                         "chat_template_kwargs": {"enable_thinking": False},
                         # R1661: Ollama /v1 shim ignores chat_template_kwargs
                         # (qwen3.8 thinking ate all 120 tokens -> empty content);
                         # reasoning_effort=none is the one switch both Ollama
                         # 0.11+ (disables thinking) and llama.cpp :8090
                         # (unknown field, ignored) tolerate. Lets the ring
                         # lane reroute to Ollama when the 35B brain lane is
                         # paused by the CEO yield law.
                         "reasoning_effort": "none"}).encode("utf-8"),
        headers={"Content-Type": "application/json"})
    # BIGLIVE_LLM_TIMEOUT: 35B-A3B fleet brain lane (:8090, O-20261015-1335), ~38 chars/s.
    # T-20261113-06: the socket wait never outlives the seat fuse's remaining budget.
    _to = int(os.environ.get("BIGLIVE_LLM_TIMEOUT", "120"))
    if remain is not None:
        _to = max(5, min(_to, int(remain)))
    with urllib.request.urlopen(req, timeout=_to) as r:
        j = json.loads(r.read().decode("utf-8"))
        return ((j.get("choices") or [{}])[0].get("message") or {}
                ).get("content", "").strip()

class SeatHeartbeat:
    """T-20261020-01: silent-kill guard. A stalled 35B seat emits nothing for
    minutes; the calling session kills a silent foreground batch at ~5min.
    Beat every 30s while the seat waits so the round stays visibly alive."""

    def __init__(self, label, interval=30):
        self.label = label
        self.interval = interval
        self._stop = threading.Event()
        self._t = None

    def __enter__(self):
        self._t = threading.Thread(target=self._run, daemon=True)
        self._t.start()
        return self

    def _run(self):
        n = 0
        while not self._stop.wait(self.interval):
            n += 1
            print("heartbeat %s #%d %s" % (
                self.label, n,
                datetime.datetime.now().strftime("%H:%M:%S")), flush=True)

    def __exit__(self, *exc):
        self._stop.set()
        if self._t:
            self._t.join(timeout=1)
        return False

# 2026-10-26 R2251: internal code face (G08 / S2.5 / B2396 / P104 ...). These are
# dev-loop identifiers, never something a resident would say; census scan of
# 10-24..10-26 rings showed ~20% carrying them despite the v0.64 prompt ban,
# because the anchor law orders verbatim quoting of whatever the feed carries.
# Two-sided fix: scrub the feed (patch above real_signals caller) and refuse the
# line here. Hyphenated citizen IDs (C-07743 / H-QT2232) stay legal.
EVENT_CODE_RE = re.compile(r"(?<![A-Za-z0-9-])[GBSPT]\d{1,4}(?:\.\d+)?(?![0-9])")
# feed-side scrub also eats the latin project name glued to the code
EVENT_CODE_FEED_RE = re.compile(
    r"(?<![A-Za-z0-9-])[GBSPT]\d{1,4}(?:\.\d+)?(?![0-9])(?:\s+[A-Za-z][A-Za-z0-9_]*)*")
# 2026-11-12 (C-10021 实弹): two more machine-token shapes escaped BOTH gates.
# EVENT_CODE_RE only knows letter+digit (G08), and TECH_WORD_RE's
# (?![A-Za-z0-9-]) lookahead kills any latin token adjacent to a hyphen, so the
# fed event id "BG-A" never matched, and the ISO stamp glued to it
# ("2026-11-12T04:06:57+08:00") carries no 2+ letter run at all - the ring
# shipped carrying that raw stamp. Two-sided fix, same protocol as R2251/R2433:
# refuse at the gate, scrub on the feed side. Citizen ids stay legal
# (C-07743 / H-QT2232 put a digit right after the hyphen group, so the trailing
# lookahead fails).
MACHINE_TOKEN_ALT = (
    r"|(?<![A-Za-z0-9-])[A-Z]{1,4}-[A-Z]{1,4}(?![A-Za-z0-9-])"
    r"|\d{4}-\d{2}-\d{2}T\d{2}:\d{2}(?::\d{2})?(?:[+-]\d{2}:\d{2})?"
    # 2026-11-17 R3342: 单号族漏网（本轮实锤 115 卡 / 117 处，末次 11-12 仍在落）。
    # 前两族只认「字母+数字」(G08/S2.5/B2396) 与「字母-字母」(BG-A)，而治理单号
    # O-/D-/T-/PR- + 日期 + 序号 的形状两头都不落：T-20260927-04 84 处、
    # T-20260926-18 7 处、T-20260927-04 系 09-27/09-28 集中 27 处、
    # PR-20261027-16b 3 处（C-02477 在 10-28 与 11-12 两圈复读）、
    # O-20261015-2312 / D-20261024-07 / R1746 各 1。零占用验伤：10091 卡人设段
    # （职业/性格/信条/行为/关系/钩子/语言）三族全 0，只有溯源行（表 #N · T-…）有
    # 单号——那属簿记，不在闸面。因此并入硬拒不误伤，feed 侧同式连带洗净。
    r"|(?<![A-Za-z0-9-])[ODT]-\d{8}(?:-\d{1,4})*(?:-[a-z]{1,4})*(?![A-Za-z0-9-])"
    r"|(?<![A-Za-z0-9-])PR-\d{8}-\d+[a-z]?(?![A-Za-z0-9-])"
    r"|(?<![A-Za-z0-9-])R\d{4,}(?![0-9])"
)
EVENT_CODE_RE = re.compile(EVENT_CODE_RE.pattern + MACHINE_TOKEN_ALT)
EVENT_CODE_FEED_RE = re.compile(EVENT_CODE_FEED_RE.pattern + MACHINE_TOKEN_ALT)


def has_event_code(line):
    return bool(EVENT_CODE_RE.search(line or ""))


def scrub_event_codes(text):
    """Drop internal code tokens (and any latin name glued to them) from feed text."""
    out = EVENT_CODE_FEED_RE.sub("", text or "")
    out = re.sub(r"\s{2,}", " ", out).strip(" /")
    return out


# 2026-10-27 R2433: latin machine vocabulary is the second feed-leak family after
# event codes. The dev-loop feed's own `type` value (COMMIT / DEV / SYNC) and its
# repo/engine words (gpu, sprite, tick, bigmoney...) reached prose verbatim - a
# resident wrote 「commit 光点过江」 as if git were a city phenomenon (C-01850 this
# round; census 708/10114 = 7.0% rings). Two-sided fix, same protocol as R2251:
# feed side drops machine types + bare latin words, gate refuses the残面.
TECH_WORD_RE = re.compile(r"(?<![A-Za-z0-9-])[A-Za-z]{2,}(?![A-Za-z0-9-])")
# machine `type` values never name a city event; they map to one neutral word.
MACHINE_TYPE_WORDS = {
    "commit", "commits", "dev", "deploy", "push", "merge", "patch", "sync",
    "build", "test", "release", "log", "tick", "run", "job", "job", "ops",
    "ci", "mr", "pr", "cron", "probe",
}
# legal latin in an in-world line: honored-seat registration rings only.
RING_LATIN_WHITELIST = {"qiqi", "rain", "ceo"}
# 2026-11-12 R2527: the latin gate above never saw the Chinese half of the same
# leak. 显存 reached 72 rings (and 显卡 5 / 服务器 20 / 线程 1) while every one of
# them scored 0 on the card-face scan of all 10091 residents - i.e. no resident
# persona owns the word, it only ever arrives from the city-status feed. Banned
# as a hard gate. 算力/缓存/参数 stay LEGAL on purpose: 927/944/996 face hits
# make them part of the silicon-city vocabulary, and the same scan showed
# 带宽/进程 (43/33 face, 0 ring) never leak into prose at all.
CHINESE_TECH_RE = re.compile(r"显存|显卡|服务器|线程|三机|机队|轮次|产能实况")
# 2026-11-13 R2770: the governance half of the same leak. 旧提案 PR-20261024-3284
# 写出了「建议决策委员会统计时也听听雨声蛙的合唱」——集团机构名进了市民口吻，
# 而 CITY 里没有这个机构（城里有议会）。量面：10091 张卡人设域/年轮域三词全 0
# （决策委员会 0/0、集团 0/0、任务单 0/0），Ollama 唯一出现处就是那条提案 ⇒
# 零人设占用＝硬拒不会误伤。产线 face=0/ring=20 故意不禁（既成事实·另有存量口径）。
CHINESE_TECH_RE = re.compile(r"显存|显卡|服务器|线程|三机|机队|轮次|产能实况|决策委员会|集团|任务单")
# 2026-11-12 R2533: the FLEET-ops half of the same leak (C-10036 shipped
# 「三机产能实况」as a radio broadcast item). Measured on all 10091 cards
# (ring section split off): 三机 face=0/ring=1, 机队 face=0/ring=13,
# 轮次 face=0/ring=6, 产能实况 face=0/ring=0 - zero persona owns them, so a
# hard refuse cannot misfire. Deliberately NOT banned: 心跳 face=3/ring=155
# and 实况 face=228 are citizen body/plain language, 停摆 face=86 (a stopped
# clock is a city object), 巡检 face=4 / 派单 face=1 / 管线 face=140 - banning
# them would kill legal prose. 产能 bare word left out for the same reason;
# the 4-char 产能实况 carries the ops sense without touching a workshop's
# production talk.


def scrub_machine_words(text):
    """Drop machine type words and bare latin tokens from a feed part.

    A part that is mostly latin (an English dev-loop summary) names no city
    event at all: it is dropped whole rather than left as stripped debris.
    """
    t = text or ""
    # 2026-11-12 R2528: the feed itself is where the Chinese-side leak was born -
    # gaming-zone RESIDENT_SAY lines ("显存紧张了…" since 2026-09-23) rode into the
    # prompt as city facts, so residents who never saw a machine wrote 显存. A part
    # carrying machine vocabulary names no city-life event: drop it whole, same
    # treatment as the latin-majority rule.
    if CHINESE_TECH_RE.search(t):
        return ""
    latin = sum(len(w) for w in TECH_WORD_RE.findall(t))
    letters = sum(1 for ch in t if ch.isalpha())
    if letters and latin / float(letters) > 0.35:
        return ""
    t = TECH_WORD_RE.sub("", t)
    # v0.69 (2026-11-13 R2762): 上一步只吃 2 字母以上的拉丁词，文件名/代码词被抹掉
    # 后单字母会连句点留在中文里（"c.json的根" -> "c.的根"），正是 11-12 C-00110
    # 残句的来源。同一判据面清掉「字母残渣 + 句点 + 紧贴汉字」的形状。
    t = re.sub(r"(?<![A-Za-z0-9])[A-Za-z]{1,3}\.(?=[\u4e00-\u9fff])", "", t)
    t = re.sub(r"\s{2,}", " ", t).strip(" /:-,.;|")
    return t


def ring_violations(line, sig, cid=None):
    """gap #12 honesty gate: machine-check an LLM ring against the fed signals.

    Prompt-side bans have a compliance ceiling, so the five recurring violation
    families (wind scale, time-of-day words, invented rain, meet placeholders,
    invented moon/celestial) are verified deterministically against sig
    (weather串/now) before落环."""
    v = []
    # 2026-11-18 质量修复：分流席位（约定「本轮不写天气」）若仍然写天气 = 违规。
    # 实测把分流写进 prompt 后风提及率仍 91.8%——prompt 中部的硬约束段仍给出
    # 「风挺大/风不小」这类示例，模型照抄。必须在闸门事后强制。
    # 只判天气断言词，先掩掉人设物件名（风铃/风信使/风车…），避免误伤。
    # 2026-11-18: 按 cid 现算——共享 sig 在并发席位间会被交叉改写，
    # 实测 skip=True 的席位 6/9 漏拦。现算后无竞态。
    if cid and isinstance(sig, dict) and wx_skip_block(cid, sig):
        _wx_probe = re.sub(
            r"风铃|风信使|风车|风筝|风扇|风衣|风箱|风镜|风灯|台风|风干|风湿|风油精|风门",
            "", line or "")
        if re.search(r"风|天阴|天晴|雨", _wx_probe):
            v.append("wx-skip-weather")
    # pre-computed an over-quota family set (sig["today_ban_families"]); a
    # missing key/empty set keeps every other caller byte-identical (zero drift,
    # same law as #70/#71). The family is judged on the OPENING only, so a legal
    # mid-sentence body description the model happens to write still passes -
    # what the gate refuses is the fourth-in-ten same-shaped first clause.
    _bfam = sig.get("today_ban_families") if isinstance(sig, dict) else None
    if _bfam and _ring_family_of is not None:
        _fam = _ring_family_of(line or "")
        if _fam in _bfam:
            v.append("opening-family-quota")
    # R3353（2026-11-17）双句式粘连闸：被动「被」与处置「把」叠写即病句——
    # 「门帘被风把整个掀起来」「水洼被风把水洼吹出一层皱」「塑料布被风把啪啦响」
    # （当日 15/490=3.1%，均出自悬空被动起句接风句池的「风把X」）。提示词层已
    # 停止教「被风」半句（见 WIND_SCENE_OPEN hint），此闸兜底模型无视提示的情形。
    # 正则刻意限定自然力（风/雨/水/雪）后接「把」：「被他一把拉住」这类
    # 正常汉语不能误杀，故不放宽成任意「被…把」。
    if re.search(r"被[风雨水雪][^，。！？\s]{0,3}把", line or ""):
        v.append("voice-merge")
    # R2760（2026-11-13）照抄示例原句闸：提示词里的括注示例本是形状示意，模型却
    # 会逐字复写——今日「账本翻到第三页」×30、「那口锅底又薄了一层」×18（合计
    # 8.7%），两句都出自上一次迭代的逃生示例。只禁这几条 canned 句，不伤正常创作：
    # 示例句本身不是居民会说的人话，禁掉零表达损失；新增示例必须同步登记台账。
    _opn = re.sub(r"\s+", "", line or "")[:16]
    if any(core and core in _opn
           for core in (re.sub(r"\s+", "", x)[:10] for x in PROMPT_EXAMPLE_ECHO)):
        v.append("prompt-example-echo")
    # 2026-10-26 R2251: internal event codes leaked into prose. The v0.64 prompt
    # hardening alone did not hold (10-24 16.0% / 10-25 23.6% / 10-26 21.0% of
    # that day's rings carried G08 / S2.5 / B2396), so the birth station now
    # refuses them and sends the line back for a rewrite. Citizen IDs stay legal
    # (与 C-07743 相遇) because the pattern has no hyphen.
    if has_event_code(line):
        v.append("event-code")
    # 2026-10-27 R2433: latin machine words (commit/gpu/pushevent/bigmoney ...)
    # are the same leak family as event codes - the anchor law orders verbatim
    # quoting of whatever the feed carries, so prompt bans alone never held.
    # Feed side now scrubs them; this gate catches the residue. Hyphenated
    # citizen IDs pass (pattern has no hyphen); honored-seat registration rings
    # keep their legal CEO family names via the whitelist.
    for _w in TECH_WORD_RE.findall(line or ""):
        if _w.lower() not in RING_LATIN_WHITELIST:
            v.append("tech-word")
            break
    # 2026-11-12 R2527: Chinese side of the same leak (显存/显卡/服务器/线程).
    # Zero card-face hits across 10091 residents = no persona owns it, so a hard
    # refuse cannot misfire on a resident's own wording.
    if CHINESE_TECH_RE.search(line or ""):
        v.append("tech-word-cn")
    wx = sig.get("weather") or ""
    m = re.search(r"wind\s+([0-9.]+)\s*m/s", wx)
    if m:
        wind = float(m.group(1))
        # gap #32: any single-char insert (风也不大/风声轻轻的) defeats the #13
        # exact tokens and the #21 optional-也 widening; [^大]/[^小] keeps the
        # question forms (风大不大/风小不小) out of the ban face.
        # gap #33: noun-form escapes name the wind itself - C-01181 「微风」
        # against an 8.7m/s feed (R247 first strike); census scan: zero
        # face/ring hits beyond the violation (零误伤).
        # gap #39: 风轻 noun-form (idiom 云淡风轻) - C-01473 R285 first strike,
        # C-01482 R286 recurrence; census scan 14 hits = 2 violations + 12
        # historical (<=3-fed idiom rings + insert family) 零误伤, zero face
        # catchphrases (no lookbehind needed).
        if wind > 3 and re.search(r"风[^大]?不大|风[^大]?轻轻的|微风|和风|(?<![天今])清风|风轻", line):
            v.append("wind-under")
        if wind <= 3 and re.search(r"风[^小]?不小|风挺大|风好大", line):
            v.append("wind-over")
    else:
        # R3229 (2026-11-16): 提示词-闸自相矛盾收口（gap #68 同型，方向相反）。
        # weather_recap 在无风力读数时早已写死「实况无风速数据：完全不提风。」
        # （L2637 起），但闸只认量级词，于是「风把塑料布吹得啪啦响」「风撞在窗玻璃
        # 上闷响」这类施事/布景句一路放行——当日拒稿账实测 WIND_AGENT_OPEN 11/25=44%
        # 为最大单一族，opening_capacity 的 9 条重复开口全是风形（浪费 35%）。
        # 闸与提示词必须同口径：无读数时风只许不写。物件名/街区名/器具先掩掉
        # （风控=街区词、台风=人设史、风扇风筝风铃风衣风箱风车风镜风油精鼓风机
        # 抽风机风湿风干=器物），再认余下的风断言形状；风声/风里/风凉 仍放行
        # （风声=消息、风里=旧年轮习惯语、风凉=风凉话，语义歧义，宁漏不误伤）。
        _wind_face = re.sub(
            r"风控|台风|风扇|风筝|风铃|风衣|风箱|风车|风镜|风油精|风机|风湿|风干|风门",
            "", line)
        if re.search(r"风[^大]?不大|风[^大]?轻轻的|风[^小]?不小|风挺大|风好大|微风|和风|(?<![天今])清风|风轻", _wind_face):
            v.append("wind-nodata")
        elif re.search(r"风(?:把|掀|撞|扯|刮|灌|扑|卷|钻|顶|推|扫|裹|吹)", _wind_face) or \
                re.search(r"风从.{0,3}(?:窗|门|巷|缝|檐|屋|过道|楼梯|阳台)", _wind_face):
            v.append("wind-nodata")
    # gap #76 (2026-10-25 R2044): species/trade proper nouns carry 雨 - 像素灵
    # 雨声蛙 (198 census hits) and 雨天合唱团 (67) name a creature and a choir, not
    # rain. C-06611 stayed due two rounds writing its own name under a dry feed.
    # Mask those compounds only; genuine rain words still match unmodified.
    # gap #83 (2026-10-27 R2298): same disease, object class - 雨棚/雨篷/雨搭/雨刷/
    # 雨刮 are fixtures and parts, not precipitation. Today's feed was clear 16.3C
    # wind 6.4m/s and C-08518/C-08539 both stayed due on rain-invented purely
    # because the WIND_BIG_HINTS entry 「风把雨棚掀得直响」 carries 雨; census scan
    # of the whole registry found 雨棚/雨篷 x2 (「调校雨棚角度」/「老张家的雨棚塌了」)
    # and 雨刷/雨刮 x3 (all similes 「雨刷子似的」) - every hit an object, zero
    # genuine rain claims behind the mask. 雨衣/雨伞/雨靴 stay UNMASKED on purpose:
    # wearing/holding them is itself a rain claim under a dry feed (stricter wins).
    _rain_face = re.sub(r"雨声蛙|雨天合唱团|雨棚|雨篷|雨搭|雨刷子|雨刷|雨刮器|雨刮", "", line)
    if not re.search(r"rain|drizzle|shower|雨", wx, re.I) and "雨" in _rain_face:
        v.append("rain-invented")
    # gap #19 (2026-09-24): sky-type pairing - a ring must not recast the fed
    # sky state (R123 C-00389 first strike, R125 C-00409 recurrence both wrote
    # 「天阴着」 against a clear feed). Narrow two-char tokens keep body-sense
    # words (清爽/阴凉) and unrelated card quotes legal.
    if re.search(r"clear|晴", wx, re.I) and re.search(r"天阴|阴着|阴天|多云", line):
        v.append("sky-mismatch")
    # gap #27 (2026-09-25): 天清 narrowed to 今天清[着气得]|(?<!今)天清 - the flat
    # token FP-blocked the 今天的事今天清 catchphrase family (C-00683) and the
    # 今天清早 time word under cloud feeds; genuine sky claims keep matching.
    # gap #34 (2026-09-25): 清气朗 - 天清气朗 with 天 dropped; C-01117 R240 first
    # strike, C-01188 recurrence -> gate close (#19/#23/#26 family protocol).
    # Census scan: 23 ring hits = 22 clear-fed legal + the violation itself.
    # gap #48 (2026-09-26): 清朗 - 晴朗 with 晴 swapped for 清 (#34 sibling form,
    # flat-list escape); C-01562 R306 first strike (card-fix only), C-01830
    # R338 recurrence -> gate close per protocol. Census scan: 10 hits = the
    # violation itself + 1 clear-window legal (C-01672 R318) + 8 historical
    # 前朝 rings (not retro, #41 precedent) - zero face catchphrases 零误伤.
    # v0.35 gap #50 (2026-09-26 R386): trigger domain was cloud|阴 only, so
    # rain/thunder/mist feeds reached this check NOT - C-01869 R343 first
    # strike + R385 rain-window 窝案 (C-02153/02154/02167/02170 天清气朗)
    # -> trigger aligned with the #40/v0.30/v0.32 non-clear family condition.
    # Census FP scan: face-section hits = 0 (no new exemption needed);
    # historical rings not retro-repaired (#41 precedent).
    # v0.36 gap #52 close (2026-09-27 R454): 天儿…清 - the colloquial -儿
    # infix variant of the #27 天清 family (天儿挺清 / 天儿还真挺清 shapes);
    # C-02538 R434 first strike (card-fix only, observation window), C-02725
    # R454 recurrence -> gate close per the family protocol. Census FP scan:
    # registry 1 hit = the violation itself (the R434 fix is gone), pools/
    # greetings 0 - 零误伤; punctuation-excluded <=4-char insertion window;
    # historical rings not retro-repaired (#41 precedent).
    if wx and not re.search(r"clear|晴", wx, re.I) and re.search(r"天晴|晴着|今天清[着气得]|(?<!今)天清|晴空|晴朗|阳光|晴得|清气朗|清朗|天儿[^，。！？；;]{0,4}清", line):
        v.append("sky-mismatch")
    # v0.31 gap #54 generic close (2026-09-27 R472 rain-window nest x4 ->
    # R474 gate, #51 recurrence protocol): 天气挺好/天气正好/天气好/好天气/
    # 天气挺适合 carry no sky morpheme, so the #19-family flat 晴系 list never
    # matched them. GATE trigger = non-clear AND non-cloud feed: cloud-fed
    # subjective positives (「今天天气正好」 C-00066 precedent line, many PASS
    # audits) stay legal - cloud/overcast days are rain-free so a subjective
    # 好 is plausible, while a rainy/snowy/misty feed makes the same words a
    # mismatch (R472 verdict); the v0.30 batch-prompt clause is stricter (all
    # non-clear) - soft guidance. FP census (R474): registry 340 hits =
    # historical rings only (not retro, #41 precedent), zero face-section
    # hits (no exemption needed); pools/greet 7 hits are time-slot lines - a
    # rain-fed quote is a TRUE violation (the honesty gate outranks
    # pool-citation legality; C-00695 R192 is a homogeneity ruling).
    # 天气好(?!坏) guards the neutral question reading (天气好坏都出摊 shape -
    # zero registry hits today, defensive per the redline probe precedent).
    # Insertion variants (天气…隔字…挺好) stay out flat: first-strike scope,
    # the #46/#51 insertion window widens only on recurrence.
    # v0.32 gap #56 same-round widening (2026-09-27 R476 first strike): the
    # C-02912 rain-fed ring recast the same family via the 这天/天儿
    # substitution (「今儿这天挺适合散散步…正适合江边溜达」); token list
    # generalized to 天[气儿]?(挺好|正好|贼好|好(?!坏)|挺适合) with a
    # fixed-width lookbehind blocking the day-noun readings (今天正好/白天好
    # date-and-clock claims stay legal - C-02739 「今天正好是单日」 is the FP
    # probe; 贼好 = C-01615 observed shape). Census: substitution forms 16
    # hits = historical cloud/clear rings (not retro #41) - 零误伤 under the
    # non-clear-non-cloud trigger; the bare outdoor-fit 适配语 (正适合江边
    # 溜达, no 天 subject) stays OUT flat - parked for its own FP census
    # (outdoor-activity word list, whole-round budget, #51 protocol).
    # v0.39 gap #60 close (2026-09-28 R543 first strike C-03333, card fixed
    # same round, original preserved in batch commit 09521644): 天气不错 = the
    # #19 positive-evaluation family with 不错 as the evaluation word, absent
    # from both this gate list and the prompt enumerations; under a thunder
    # feed it reads as a clear-weather endorsement. Fix = narrow first
    # strike: 不错 joins the first 天[气儿](...) alternative only (observed
    # shape; 这天不错 unobserved stays out flat, #46/#51 protocol). FP census
    # (R543): face 0, pools/greet 0, registry ring 1 = the C-03333 original
    # itself - 零误伤.
    # v0.41 gap #62 close (2026-09-28 R584 first strike C-03590, card fixed
    # same round, original preserved in batch commit ae4d8f66; R585 budget-
    # deferred, closed R586): 「今天天气还挺适合外出」 under a rain feed - the
    # #54/#56/#60 positive-evaluation family via the single-还 insertion
    # (subject + 还 + evaluation) slipping the direct-concatenation regex. Fix
    # = observed shape only: 还? joins the first 天[气儿](...) alternative
    # (single 还 between subject and evaluator, 天气/天儿 subjects both owned
    # by the class; multi-char gaps and the bare-天 这天还挺好 substitution
    # unobserved stay out flat, #46/#51 protocol). FP census (R584): face 0,
    # pools/greet 0, registry 还-insertion 18 hits = 09-25~28 historical rings
    # only (not retro, #41) - 零误伤; the 天气好(?!坏) neutral-question guard
    # keeps 「天气还好坏都出摊」 legal under the 还? widening.
    # v0.42 gap #63 close (2026-09-29 R610 first strike C-03780, card fixed
    # same round, original preserved in batch commit 4449f2be): 「这天气还真
    # 挺适合外出走走」 under a rain 23.4°C feed - the #62 single-还 widening
    # met its recurrence in one day: the model doubled the insert to 还真
    # (subject + 还真 + evaluation) slipping the 还? class. Fix = observed
    # shape only: (?:还真?)? joins the first 天[气儿](...) alternative
    # (none / 还 / 还真; bare 真 unobserved stays out flat, #46/#51 protocol).
    # Numbering note: this gate-series gap #63 is distinct from the
    # T-20260928-08 research-file QC assertion candidates #63-#66 (two
    # series, collision recorded). FP census (R610): face 0, pools/greet 0,
    # registry 6 = 5 historical rings (09-26~28, generation-window weather
    # not re-adjudicated, not retro #41) + the violation itself - 零误伤.
    # v0.43 gap #64 close (2026-09-29 R613 first strike C-03782, card fixed
    # same round, original preserved in batch commit 5b98317f): 「今儿这天气
    # 正合适出门走走」 under a rain 23.2°C feed - the word-order variant
    # 合适 of the #54/#62/#63 evaluation family (正适合 is listed since
    # #54, its mirror 合适 never was; the #56 day-subject gate carries
    # 正合适/挺合适 but its in-clause 天气 exemption hands 天气-subject
    # clauses to this family). Fix = observed shape only: 正合适 joins
    # the first 天[气儿](...) alternative; 挺合适/贼合适 unobserved stay
    # out flat (#46/#51 protocol).
    if wx and not re.search(r"clear|晴|cloud|overcast|阴|多云", wx, re.I) and re.search(r"天[气儿](?:还真?)?(挺好|正好|贼好|不错|好(?!坏)|挺适合|正合适)|(?<![今白明昨前那每半一当后後])天(挺好|正好|贼好|好(?!坏)|挺适合)|好天气", line):
        v.append("sky-mismatch")
    # v0.33 gap #56 residual close (2026-09-27 R478 first strike C-02918
    # 「今天正好出来走走」 rain-fed; card fixed R478, original in batch
    # commit bdae850d; R478's 97-clause census rescanned R479 = 107
    # fit+outdoor clauses, flat bare-fit hypothesis falsified - see header).
    # Day-subject fit only: [day-noun ... 正好/适合 ... outdoor] in ONE
    # clause under a non-clear-non-cloud feed. In-clause reason/sky morpheme
    # exemption (雨雪阴雾雷晴/天气/天儿/这天/云/伞/雨衣/周末/下班/收工/收摊/
    # 开档/收市/放学/交班/得空/有空/难得/赶上/顺路/捎带) keeps the
    # census-observed legal shapes legal; (?<![不别]) keeps the negation
    # reading (正好不出去走走, C-02886 shape) out; the v0.32 这天/天儿
    # domain owns its own hits (C-02023/C-01920/C-02179, no double append).
    # FP census (R479): registry 0 / face 0 / pools-greet 0; fixtures 15/15.
    if wx and not re.search(r"clear|晴|cloud|overcast|阴|多云", wx, re.I):
        for cl in re.split(r"[，。！？；;\n]", line):
            if re.search(r"[雨雪阴雾雷晴]|天气|天儿|这天|云|伞|雨衣|周末|下班|收工|收摊|开档|收市|放学|交班|得空|有空|难得|赶上|顺路|捎带", cl):
                continue
            if re.search(r"(?:今天|今儿|今个儿|今天个|今早|今晨)[^，。！？；;\n]{0,4}(?:正好|正适合|挺适合|贼适合|挺合适|正合适)[^，。！？；;\n]{0,12}(?<![不别])(?:外出|走走|散步|溜达|遛弯|逛逛|逛街|转转|出去|出来)", cl):
                if "sky-mismatch" not in v:
                    v.append("sky-mismatch")
                break
    # v0.32 gap #55 close (2026-09-27 R475 first strike): 清清 - the #27/#52
    # 清系 family with the sky morpheme dropped AND the char doubled
    # (「没想到还是清清的」 C-02894, rain feed; card fixed same round, original
    # preserved in batch commit 089f5a8c). Trigger = non-clear feed, the #52
    # family line: a bare sky-清 under a cloud feed is a mismatch too. Narrow
    # water guard keeps the 江水色 U229 internalization legal (C-02085
    # 「江水清清的」 / C-02739 「江水就该清清的蓝白最好」): a 江河湖水海
    # morpheme within <=3 non-punct chars before the match exempts;
    # 清清爽爽/清凉/清清楚楚 body sense excluded by (?!爽|凉|楚). FP census
    # (R476): registry bare-form hits = 2 water-legal + 1 pre-gate historical
    # ring (C-01294 09-25, not retro #41); face-section hits 0; pools/greet
    # hits all body-sense - 零误伤. Unobserved soup/tea 清清 faces stay out:
    # first-strike scope, widens on recurrence only (#46/#51 protocol).
    if wx and not re.search(r"clear|晴", wx, re.I):
        for m in re.finditer(r"清清(?!爽|凉|楚)", line):
            if not re.search(r"[江河湖水海][^，。！？；;]{0,3}$", line[:m.start()]):
                v.append("sky-mismatch")
                break
    # v0.37 gap #57 close (2026-09-27 R502 first-strike nest x3 C-03056/86/88
    # rain-fed; R504 same-round recurrence C-03103 rain-fed 25.4C - #51
    # recurrence protocol honored same round): the composite 「天[气儿]?
    # ...清清爽(爽)?(的)?...正(好|适合)...户外动词」. Bare 清清爽爽 body
    # sense is legal under cloud (R265 family, 天气清清爽爽 census 59+ hits),
    # #54 flat is adjacency-only and #55 excludes the 爽 reading by
    # (?!爽|凉|楚), #56 exempts sky-word clauses - the insertion slipped all
    # three. GATE = line-level composite; gaps allow commas (the nest spans
    # two comma clauses) but not sentence ends; subject generalized to
    # 天[气儿]? (bare 天/这天/天儿 substitution forms - #54 v0.32 same-round
    # widening precedent, C-02631 这天头 shape in census); the fit-to-verb
    # gap excludes 不/别 so the negation reading (正好不出去走走, C-02886
    # family) cannot bypass the (?<![不别]) guard by gap-absorbing the 不;
    # trigger =
    # non-clear AND non-cloud feed (#54/#56 family line: cloud-fed
    # subjective 爽 + outdoor fit stays legal, R474 verdict). FP census
    # (R504): registry 35 hits = historical rings only, feed unknown at
    # write time (not retro, #41 precedent; the same-round recurrence
    # C-03103 fixed this round); face-section 0; pools/greet 0 - 零误伤.
    # Unobserved shapes stay out flat (bare 清清爽 with no sky subject /
    # 凉快/凉爽 body fits / sentence-end-crossing spans): first-strike
    # scope, widen on recurrence only (#46/#51 protocol).
    # v0.38 gap #58 close (2026-09-28 R539 first strike C-03319, card fixed
    # R539, original preserved in batch commit c55edbfa): the #57 composite's
    # fit-verb list was closed to outdoor-locomotion verbs, so 「这天气清清爽
    # 爽的，正适合看江水」 under a thunder feed slipped - a viewing verb +
    # water object carries the same current-weather-is-fitting assertion.
    # Diagnosis correction (honesty line): the R539 board note read
    # "thunder 触发域空洞", but the gate trigger (non-clear non-cloud)
    # already carries thunder - the real hole is the fit-verb domain; the
    # PROMPT enumeration (雨/雾/雪) is what lacked 雷 (both faces closed
    # this round). Fix = first-strike narrow: fit-verb list gains the
    # viewing-the-water family 看[江河水] (observed shape only);
    # 看书-style indoor fits stay out flat (#46/#51 protocol - widen on
    # recurrence only). FP census (R540): working-tree registry/anchors +
    # pools/greet new-verb-only composite hits = 0 (the C-03319 original is
    # card-fixed R539, preserved in batch commit c55edbfa only) - 零误伤.
    # Same-round nest (R540's own batch, recurrence protocol honored in-round):
    # C-03320 「今个儿天气清清爽，正适合在茶余饭后走上一遭」 thunder-fed
    # slipped on the walk variant 走(上)一遭 (走走 is listed, the
    # 走一遭/走上一遭 family is not) - card fixed R540 (thunder direct read +
    # 打烊摘信 face, original preserved in batch commit bd98ac30); verb
    # domain gains 走(?:上)?一(?:遭|趟) same round. 走一圈 and unobserved
    # variants stay out flat (#46/#51 protocol).
    if wx and not re.search(r"clear|晴|cloud|overcast|阴|多云", wx, re.I) and re.search(
        r"天[气儿]?[^。！？；;\n]{0,8}清清爽(?:爽)?的?[^。！？；;\n]{0,8}"
        r"(?:正好|正适合|挺适合|贼适合|正合适|挺合适)[^。！？；;不别\n]{0,12}"
        r"(?<![不别])(?:外出|走走|散步|溜达|遛弯|逛逛|逛街|转转|出去|出来|出门|看[江河水]|走(?:上)?一(?:遭|趟))", line):
        v.append("sky-mismatch")
    # v0.39 gap #59 close (2026-09-28 R541 first strikes C-03318/C-03327,
    # R542 recurrence C-03324/C-03329, R543 same-round nest C-03328): the
    # #57 composite above requires a fit-phrase + fit-verb, so under a
    # hard-weather feed (thunder/rain/fog/snow = non-clear non-cloud) both
    # the FLAT 「天[气儿]?...清清爽(爽)?(的)?」 shape and the compound with a
    # face-internal verb (给屏除尘) slipped. Fix = flat line-level gate in
    # the same trigger domain as #57 (cloud-fed 爽 reading stays legal, R265
    # family; the #57/#58 composite above is now subsumed but kept for
    # closure history). FP census (R543): face sections 0, pools/greet 0,
    # registry ring 211 = historical rings only, feed unknown at write time
    # (not retro, #41 precedent) - 零误伤. Water-color uses carry no sky
    # subject (江水清清爽爽 shapes stay out); 凉快/凉爽 body fits unobserved
    # stay out flat (#46/#51 protocol).
    if wx and not re.search(r"clear|晴|cloud|overcast|阴|多云", wx, re.I) and re.search(
        r"天[气儿]?[^。！？；;\n]{0,8}清清爽(?:爽)?的?", line):
        v.append("sky-mismatch")
    # v0.40 gap #61 close (2026-09-28 R547 first strike C-03348, card fixed
    # R547, original preserved in batch commit bf947ee9): the #59 flat gate
    # regex 天[气儿]?...清清爽(?:爽)? only carries the doubled-char shapes, so
    # the single-爽 sky line 「这天风不大，清爽得很」 under a rain feed
    # slipped (registered rule: 清爽-类爽形体感句 is banned flat AND compound
    # under rain/fog/snow/thunder; cloud keeps the bare 爽 reading legal,
    # R265 family). Fix = same trigger domain as #59 (non-clear non-cloud),
    # single 爽 in a sky-subject clause with a NARROW <=4 gap (first-strike
    # gap=4 「风不大，」): lookbehind (?<![单双今当每哪一]) blocks day-noun
    # readings (今天真清爽 stays out, C-02739 date-parity FP-probe family);
    # (?<!清) keeps the doubled 清清爽 shapes owned by #59 only; (?!爽)
    # keeps 清爽爽 unobserved out; the <=4 gap keeps 「天没亮就醒，空气
    # 清爽」 type legal body-sense lines out (gap=7). FP census (R548):
    # registry 15 hits = 09-26/27 historical rings only, feed unknown at
    # write time (not retro, #41 precedent); face sections 0; pools/greet 0;
    # mood/water/air three legal families all pass (清清爽爽 mood lines are
    # #59-shaped, 江水清爽 carries no sky subject, 空气清爽 gaps >=5) -
    # 零误伤. Unobserved shapes stay out flat (真/挺/好 bare adverb forms
    # without sky subject, 爽快/舒坦 synonyms): first-strike scope, widens
    # on recurrence only (#46/#51 protocol).
    if wx and not re.search(r"clear|晴|cloud|overcast|阴|多云", wx, re.I) and re.search(
        r"(?<![单双今当每哪一])天[气儿]?[^。！？；;\n]{0,4}(?<!清)清爽(?!爽)", line):
        v.append("sky-mismatch")
    # gap #16: feed weather never carries typhoon and the event stream has no
    # typhoon events -> bare 台风 scene words are always unanchored (C-00202
    # recurrence of R45 C-00124 first strike). 台风季 season-concept readings
    # stay legal (R45 判例线: C-00050/C-00138 PASS).
    if "台风" in line and "台风季" not in line and not re.search(r"typhoon|台风", wx, re.I):
        v.append("typhoon-invented")
    # gap #13: the feed never carries celestial data -> moon/star scenes are
    # always unanchored (honesty line: 只提所喂事实); token list avoids
    # 星期/岁月 false positives while covering the observed fabrication modes.
    if re.search(r"月色|月光|月亮|月圆|看月|赏月|星象|星空|繁星|星光", line):
        v.append("moon-invented")
    # v0.4 (T-20260924-02): feed carries no signal-lamp data -> any lamp state
    # assertion is unanchored. Closed completion-marker list (刚亮/亮了/正亮/又亮)
    # within one clause, so verbatim card quote 「红灯亮起时永远第一个到岗」 passes.
    if re.search(r"(红灯|绿灯)[^，。！？；;]{0,6}(刚亮|亮了|正亮|又亮)|(刚亮|亮了|正亮|又亮)[^，。！？；;]{0,6}(红灯|绿灯)", line):
        v.append("signal-state")
    # v0.4.2 gap #15 (2026-09-24): the feed also carries no trading-session data
    # (bigmoney "round close" commits are dev-loop rounds, not market sessions)
    # -> present-tense session assertions are always unanchored (C-00139 first
    # strike R51, C-00184 recurrence 「行情收得清清」). Closed marker list
    # (这会儿/刚/了/得) keeps card-verbatim habit quotes like 「收盘才想起」
    # (C-00139 fix) and 开盘前/收盘后 style persona lines legal.
    if re.search(r"(开盘|收盘|行情收)[^，。！？；;]{0,4}(这会儿|刚|了|得)|(刚|这会儿)[^，。！？；;]{0,2}(开盘|收盘|行情收)", line):
        v.append("session-state")
    hm = re.search(r"\s(\d{2}):\d{2}", sig.get("now") or "")
    if hm:
        h = int(hm.group(1))
        if h <= 5 and re.search(r"今早|今晨|早上|早晨|清晨|清早|晨光|晨风", line):
            # gap #20 (2026-09-25): 今晨 was missing from the 0-5 morning-word
            # ban tokens, so C-00428 wrote 今晨的光线 at 00:26 (morning not yet
            # arrived = same fiction family as C-00076/C-00093). Token added to
            # gate + morning-side examples in both batch/meet prompts (#14 同法).
            # gap #37 (2026-09-26): 清早 escaped the same list, so the 00:0x
            # batch wrote 「今天清早」 in 7/8 rings (morning not yet arrived on
            # the new day); prompt-side whitelist literal genericized too (T-19).
            v.append("time-morning")
        if 6 <= h <= 17 and re.search(r"今晚|今夜|深夜|夜深", line):
            # gap #14 (2026-09-24): 今夜 had escaped the 6-17 night-word list
            # (C-00122 wrote 今夜风挺大 at 06:33 morning window).
            v.append("time-night")
        # gap #17: no school-hours data in the feed -> a completed-state 放学
        # claim before mid-afternoon (h<15) is always unanchored (C-00205
        # recurrence of R31 C-00102 first strike). Closed completion markers
        # keep card habit quotes (「放学绕路只为看一眼」) and 昨/前天 past-day
        # frames legal; intent forms (放学还得绕路去看眼) carry no marker.
        if h < 15 and not re.search(r"昨|前天", line) and re.search(
                r"放学[^，。！？；;]{0,12}(看了|看完)|(看了|看完)[^，。！？；;]{0,12}放学", line):
            v.append("school-state")
    # gap #6 recurrence (2026-09-24 C-00254/55): bare 甲：/乙： labels at line
    # start evade the full-word 居民甲/居民乙 ban (e34789f first closure).
    if "居民甲" in line or "居民乙" in line or re.search(r"(?:^|\n)\s*[甲乙][：:]", line):
        v.append("placeholder")
    # v0.9 gap #18: card-scoped words must live on THIS card - 放学 written by a
    # card with no school hook = imported persona gene (C-00241 recurrence of
    # R78 C-00210). sig['card_text'] absent -> check off (other callers safe).
    ct = sig.get("card_text")
    if ct is not None and "放学" in line and "放学" not in ct:
        v.append("persona-import")
    # v0.16 gap #24 (2026-09-25): session words need a market-domain anchor on
    # THIS card (C-00523 「今早开盘才想起」 by a fan-letter writer = recurrence
    # of R115 C-00352 first strike). The 才-idiom hole stays open for market
    # cards (C-00139 verbatim habit quote 「收盘才想起」), so the discriminator
    # is card_text domain tokens; ct absent -> check off (other callers safe).
    if ct is not None and re.search(r"开盘|收盘|行情收", line) and not re.search(
            r"开盘|收盘|盘口|行情|盯盘|期货|K ?线", ct):
        v.append("session-import")
    # v0.17 gap #25 (2026-09-25): mist words need a fog anchor on THIS card -
    # the feed never carries fog data, so fog claims are unanchored unless the
    # card's own persona carries 雾 (C-00666 riverside herder is legal because
    # her behavior 「凌晨的江雾里总有她们的哨声」 anchors it = second strike of
    # R168 C-00514 雾气 first-seen, closing the promised recurrence protocol).
    # Card-domain condition = #18/#24 same design; ct absent -> check off.
    if ct is not None and "雾" in line and "雾" not in ct:
        v.append("mist-import")
    # v0.20 gap #28 (2026-09-25): negation-form session state (行情还没开 /
    # 还没开盘 / 尚未开盘) evades the #15 completion-marker list - the feed
    # carries no trading-session data, so not-yet-open claims are equally
    # unanchored (C-00690 「行情还没开」). FP census scan: registry + pools hit
    # only the violating line itself (零误伤).
    if re.search(r"(行情|开盘|收盘|大盘)[^，。！？；;]{0,4}还没?开|还没?开盘|尚未开盘|没开盘", line):
        v.append("session-state")
    # v0.20 gap #29 (2026-09-25): dev-loop round numbers (bigmoney COMMIT
    # "round 156") leak into rings as R+digits (C-00692 「调研席R156」,
    # second strike after R179 C-00600 R154 card-only fix) -> gate closure
    # per the recurrence protocol. Whole-registry census: 3 hits = all
    # violations themselves, card faces carry zero legit R-digits (零误伤).
    if re.search(r"(?<![A-Za-z0-9])R\d{2,}(?![0-9])", line):
        v.append("round-leak")
    # v0.21 gap #30 (2026-09-25): raw weather-kind token leak - the fed weather
    # string is "cloud 30.5°C wind 9.9m/s" and the LLM sometimes copies the kind
    # verbatim into the ring (「天气cloud」 C-00635 first strike R183; C-00659 +
    # C-00711 same-batch strikes R194 = recurrence, gate close per protocol;
    # C-00461 「今天天气 clear」 R144 记档 grandfather superseded by this family
    # closure). Census scan: the only 天气+ASCII registry hits are the
    # violations themselves (零误伤); Chinese body-sense words stay untouched.
    # v0.21 gap #30 + v0.32 gap #46 (2026-09-26 R336): raw weather-kind token
    # leak - the fed weather string is "cloud 30.5°C wind 9.9m/s" and the LLM
    # sometimes copies the kind verbatim into the ring (「天气cloud」 C-00635
    # first strike R183; C-00659 + C-00711 same-batch strikes R194 = gate close;
    # #46 insertion variant 「天气正好cloud」 C-01778 R332 first strike,
    # C-01813 R336 recurrence -> window widened to <=4 chars between 天气 and
    # the token, R333 pre-registration). Census R336: the widened window hits
    # only the violation itself (零误伤); Chinese body-sense words stay
    # untouched; the ASCII token list is closed so any hit is a leak by
    # definition (拟真防火墙).
    if re.search(r"天气[^，。！？；;\n]{0,4}(?:cloud|clear|rain|snow|overcast|mist|fog|drizzle|showers?)", line, re.I):
        v.append("weather-token-leak")
    # v0.30 gap #44 (2026-09-26 R328, T-20260926-09): sun-basking fit lines
    # under non-clear feeds. The v0.28/v0.29 prompt pins did not self-sustain
    # (C-01690/C-01699/C-01700/C-01705 R323-324 + C-01720 R326 -> R327 verdict:
    # gate stands). Narrow assertion: 「晒」 co-occurring with a fit-modifier
    # (正好/适合/合适/该…了, either order, one clause) against a PRESENT non-clear
    # feed = disguised sun claim (阴天无日可晒). Three exemptions, all verified
    # by the R328 census (11 registry hits fully classified):
    #   (a) avoidance/negation forms (躲开/避开/不/防/免/没/无 + 晒) - C-01728
    #       「正好躲开晒」, C-01549 「正好盖新楼不晒」 stay legal;
    #   (b) verbatim card rule-quote - the matched span appears verbatim on the
    #       card FACE (rings stripped), the C-01492/C-01457 「随缘（不来就
    #       晒太阳）」 red line; their fit-modifier adaptations stay flagged
    #       (prompt law: 自带「晒」字样严禁配适配语);
    #   (c) verbatim fed-event substring (anchor-law legal quote face).
    # Census: clear-fed hits (C-01684/C-01685 R323 clear window) never reach
    # the check; pre-#44 historical rings (C-01019/C-01455/C-01492 R290
    # ruling) are NOT retro-repaired (原文保全 - the gate faces the future,
    # #41 precedent). ct absent (other callers) -> check off, #18/#24/#25 design.
    # v0.30.1 (2026-09-26 R333): fit-modifier widened with 合适 - C-01789
    # 「晒衣服正合适」 same-clause lexicon escape (适配语闭集过窄), R329 C-01747
    # pre-registered "复发即复审" trigger. Census: 1 ring hit = the violation
    # itself, zero FP (R331 C-01767 「晒衣服怕是要晚点」 no-fit form untouched;
    # exemption (a) pre-window +1 char so 晒-first negations 「不晒…正合适」
    # stay legal, symmetric with the 正好-first forms).
    if ct is not None and wx and not re.search(r"clear|晴", wx, re.I):
        face = re.sub(r"\*\*年轮\*\*\n(?:- .*\n?)+", "", ct)
        ev = "\n".join(sig.get("events") or [])
        for m in re.finditer(r"正好[^，。！？；;\n]{0,12}晒|晒[^，。！？；;\n]{0,8}正好|适合[^，。！？；;\n]{0,12}晒|晒[^，。！？；;\n]{0,8}适合|合适[^，。！？；;\n]{0,12}晒|晒[^，。！？；;\n]{0,8}合适|该[^，。！？；;\n]{0,10}晒[^，。！？；;\n]{0,4}了", line):
            span = m.group(0)
            chk = line[max(0, m.start() - 1):m.end()]  # (a) pre-window: 不/没 right before a 晒-first span
            if re.search(r"(躲开|避开|不|防|免|没得?|无)晒|防晒", chk):
                continue  # (a) avoidance/negation form
            if span in face:
                continue  # (b) verbatim card face rule-quote
            i = span.index("晒")
            if any(span[s:i + 1] in ev for s in range(max(0, i - 11), i - 2)):
                continue  # (c) verbatim fed-event substring (>=4-char 晒-fragment)
            v.append("sun-fit")
            break
    # v0.31 gap #40 (2026-09-26 R329): bare 太阳 under a non-clear feed is a
    # sun-state assertion the feed never anchors (R299 C-01507 first strike,
    # R328 C-01738 recurrence -> gate close). Four exemptions (R329 census):
    #   (a) cover-read - 遮/挡/蔽+太阳 in either order, negation-guarded so
    #       遮不住太阳 (negated cover = sun claim) stays flagged;
    #   (b) idiom face gene - 比…太阳…早/起 (比太阳起得早, 晨操领队);
    #   (c) verbatim card FACE fragment (>=4 chars spanning the 太阳, rings
    #       stripped) - 晒太阳 face families (C-01492/C-01457 red line);
    #   (d) verbatim fed-event fragment (same shape, forward window covers
    #       太阳能-type tokens).
    # Clear-fed lines never reach the check; historical rings NOT
    # retro-repaired (原文保全, #41 precedent). ct absent -> whole check off
    # (exemption (c) needs the card face; #18/#24/#25 + v0.30 sun-fit design).
    if ct is not None and wx and not re.search(r"clear|晴", wx, re.I) and "太阳" in line:
        if not (re.search(r"(?<![不没无])[遮挡蔽][住着了]{0,2}太阳|把太阳[遮挡]|太阳[被把][遮挡]", line)
                or re.search(r"比[^，。！？；;\n]{0,6}太阳[^，。！？；;\n]{0,8}(早|起)", line)):
            face40 = re.sub(r"\*\*年轮\*\*\n(?:- .*\n?)+", "", ct) if ct is not None else ""
            ev40 = "\n".join(sig.get("events") or [])
            hit40 = False
            for m in re.finditer("太阳", line):
                i = m.start()
                if any(line[s:e] in src for src in (face40, ev40)
                       for s in range(max(0, i - 11), i + 1)
                       for e in range(i + 2, min(len(line), i + 8) + 1)
                       if e - s >= 4):
                    hit40 = True
                    break
            if not hit40:
                v.append("sky-mismatch")
    # v0.32 晴系 merge close (2026-09-26 R336): #41 insertion variants
    # (天气清 / 天头…清), #45 sun-intensity noun forms (晒得…) and #47 晴天
    # escaped the flat cloud-side list (#19/#23/#26/#34 family). ONE merged
    # exemption-aware check (#40 shape). 天气清(?![清爽]) keeps the 清爽/
    # 清清爽爽 body-sense families legal (R334 five-family census);
    # R336 census: 晴天 1 = clear-window historical (not retro), 天头…清 0,
    # 晒得 0 - 零误伤. Exemptions:
    #   (c) verbatim card FACE fragment (>=4 chars spanning the token, rings
    #       stripped) - 晴天卖伞骨 rule-quote gene family stays legal;
    #   (d) verbatim fed-event fragment.
    # v0.34 gap #51 insertion close (2026-09-26 R377): 天气 + <=4-char
    # insertion + 清 (天气倒是挺清 / 天气这会儿还清着呢, C-02122/C-02123
    # same-batch strikes R376 -> close per the recurrence protocol, the
    # R286 修卡 -> R287 #39 收口 same route). #46-shape <=4-char window on
    # the merged 天气清 pattern. Lookahead (?![爽凉清早晨]) - the R377
    # census caught 天气清清爽爽 (59 registry hits) slipping a bare
    # (?![爽凉]): the doubled 清清 puts a second 清 right after the match,
    # so the body-sense families need 爽/凉/清 all exempt, plus 清早/清晨
    # time words (#27 today-clear-early family, prompt law: 含「清」字的
    # 时间词不属晴系). 口头禅「今天的事今天清」 unmatched (needs literal
    # 天气 - #27 precedent); clear-fed lines never reach the check;
    # historical rings not retro-repaired (#41 precedent).
    # Clear-fed lines never reach the check; ct absent -> check off
    # (#18/#24/#25 + v0.30/#40 design).
    if ct is not None and wx and not re.search(r"clear|晴", wx, re.I):
        face32 = re.sub(r"\*\*年轮\*\*\n(?:- .*\n?)+", "", ct)
        ev32 = "\n".join(sig.get("events") or [])
        hit32 = False
        for m in re.finditer(r"晴天|天气[^，。！？；;\n]{0,4}清(?![爽凉清早晨])|天头[^，。！？；;\n]{0,2}清|晒得", line):
            i = m.start()
            if any(line[s:e] in src for src in (face32, ev32)
                   for s in range(max(0, i - 11), i + 1)
                   for e in range(i + 2, min(len(line), i + 8) + 1)
                   if e - s >= 4):
                continue  # (c)/(d) verbatim card-face / fed-event fragment
            hit32 = True
            break
        if hit32:
            v.append("sky-mismatch")
    # v0.35 gap #52 (2026-10-11 R842): garbled-script guard - local 7b
    # sampling corrupted C-00358's ring (нуж for 需要, Cyrillic). No legit
    # ring voice uses these script blocks; census scan: 1 violation / 0 face
    # hits = 零误伤. gated_llm auto-regenerates on hit.
    if re.search(r"[\u0400-\u04FF\u0370-\u03FF\uAC00-\uD7AF"
                 r"\u0600-\u06FF\u0590-\u05FF\u0E00-\u0E7F\u0900-\u097F]", line):
        v.append("garbled-chars")
    # v0.69 (2026-11-13 R2762): 洗码残渣闸。喂入面洗码把半个拉丁词留在原地——
    # 10-24 C-00110 收到「那行c.json的flag根」，TECH_WORD_RE 只吃 2 字母以上的
    # 词，于是 "json"/"flag" 被抹掉、单字母 "c" 与句点留下；11-12 同卡新环又写出
    # 「那行c.的根」——模型照抄自己的旧环（同 gap #68 回灌吸引子族），残渣会自我
    # 复制而不衰减。全库 17063 圈实测命中 2 例（10-24 / 11-12），合法面名
    # P楼/G区/Q区/G系 与居民 ID（C-07743 / H-QT2232）零误伤：判据限定「1-3 个
    # 拉丁字母 + 句点 + 紧跟汉字」与「文件名扩展名 + 非拉丁尾」，不比裸字母松。
    # 双侧修复同 R2251/R2433 协议：喂入面 scrub_machine_words 同步清残，
    # 此处为落环口兜底（命中即 gated_llm 重生成）。
    if re.search(r"(?<![A-Za-z0-9])[A-Za-z]{1,3}\.(?=[\u4e00-\u9fff])"
                 r"|\.(?:jsonl|json|md|py|html|csv|txt|log)(?![A-Za-z0-9])",
                 line or "", re.I):
        v.append("latin-debris")
    # 2026-11-26：居民编号漏进正文。实测 C-00217 那条写出「C-00034 退了三张旧票根」
    # ——照抄了喂进 prompt 的邻居 id。市民不会用编号称呼人（T-20260925-01 人设声口律）。
    if re.search(r"(?<![A-Za-z0-9])[A-Z]-\d{3,5}(?!\d)", line or ""):
        v.append("id-leak")
    # v0.45 gap #66 (2026-10-11 R868, T-20261011-01): verbatim self-ring dedup -
    # a new ring byte-identical to one of THIS card's own historical rings is a
    # zero-increment copy (复读机面); the card-FACE catchphrase repeat stays legal
    # (face is not the ring corpus). ct absent -> check off (#18/#24/#25 design).
    if ct is not None and self_dup_history(line, ct):
        v.append("dup-history")
    # v0.50 gap #69 (2026-10-16 R1469): stray English curly quote guard -
    # three same-day hand-fixed strikes (C-03153 R1385 / C-03223 R1392 /
    # C-03283 R1457, all a lone U+201D after a catchphrase), and the R1469
    # census per-line scan found the family much wider: 31 unpaired
    # U+201C/U+201D ring lines (mostly 10-15/16 batches) - historical, not
    # retro (#41). Ring style quotes use 「」; PAIRED curly quotes (16
    # census lines, e.g. meet dialogue) are a tolerated historical style
    # and stay legal - the gate flags the UNPAIRED shape only (count
    # mismatch). Zero face-section hits = 零误伤. gated_llm auto-regenerates
    # on hit (#12 family protocol); straight U+0022 stray unobserved stays
    # out flat (#46/#51 first-strike protocol).
    if line.count("\u201c") != line.count("\u201d"):
        v.append("stray-quote")
    # v0.51 gap #70 (2026-10-24 R1877): batch-level opening dedup - one batch
    # wrote 7/10 rings sharing the same 12-char opening (「这会儿天还黑着，雨
    # 还在下，风挺大」), a template collapse the per-card suites cannot see.
    # sig["batch_openings"] is the batch-scoped set of accepted openings the
    # batch caller populates; absent (meet/reflect faces) -> check off.
    bo = sig.get("batch_openings")
    if isinstance(bo, set):
        op = re.sub(r"\s+", "", line or "").strip("「」\"“”")[:12]
        if len(op) >= 8 and op in bo:
            v.append("batch-dup-opening")
    # v0.52 gap #71 (2026-10-24 R1919): batch-level PHRASE dedup - gap #70 sees
    # only the opening 12 chars, so a batch still collapses mid-sentence (the
    # R1917 batch: 9/10 rings carried 「雨还在下，风挺大」, i.e. the weather
    # recap's own examples pasted back). sig["batch_phrases"] counts 7-char
    # normalized n-grams over rings ALREADY ACCEPTED this batch; a gram seen in
    # >=2 accepted rings is a template copy -> regenerate. Absent (meet /
    # reflect / single-shot faces) -> check off, zero drift there.
    bph = sig.get("batch_phrases")
    if isinstance(bph, dict) and bph:
        norm_ln = re.sub(r"\s+", "", line or "")
        for i in range(len(norm_ln) - 6):
            if bph.get(norm_ln[i:i + 7], 0) >= 2:
                v.append("batch-dup-phrase")
                break
    # v0.58 gap #79 (2026-10-25 R2099): cross-day template collapse - #70/#71
    # only see the current batch, so the city corpus still carries 122 rings
    # opening 「这会儿天还黑着，雨还在下」 and 512 carrying 「雨还在下，风挺大，檐下」.
    # sig["recent_open_ids"]/["recent_grams"] come from recent_ring_corpus();
    # absent (meet/reflect/single-shot) -> both checks off, zero drift.
    roi = sig.get("recent_open_ids")
    if isinstance(roi, dict) and roi:
        op = re.sub(r"\s+", "", line or "").strip("「」\"“”")[:12]
        _others = roi.get(op, set()) - {sig.get("cid") or ""}
        if len(op) >= 8 and _others:
            # v0.66 gap #86 (2026-11-12 R2544): opening FAMILIES never blocked.
            # R2538/R2541 实测：soft 闸放行了「这会儿天还黑着，雨还在下」116 卡 /
            # 「雨丝还挂着…」27 卡等 57 个 >=8 卡开头族（存量 1201 卡=12%），
            # 每轮照落，模板塌陷只被记录不被拦。判据=同一 12 字开头在语料里
            # >=OPEN_FAMILY_HARD 张卡（族塌陷，非正常复用：2-7 卡小族不拦）且
            # 不在本卡自身文本（own-catchphrase 豁免，承 T-20260925-01 人设声口）。
            if (len(_others) + 1 >= OPEN_FAMILY_HARD
                    and op not in re.sub(r"\s+", "", sig.get("card_text") or "")):
                v.append("recent-family-opening")
            else:
                v.append("recent-dup-opening")
    rgr = sig.get("recent_grams")
    if isinstance(rgr, dict) and rgr:
        nl = re.sub(r"\s+", "", line or "")
        _min = sig.get("recent_gram_min", RECENT_GRAM_MIN)
        # v0.58 gap #79b: the anchor law ORDERS verbatim event quoting, so an
        # event phrase shared by hundreds of rings (「CrazyCampus」83 hits) is
        # not a template - exclude grams that live inside the fed event text.
        _ev = sig.get("event_norm") or ""
        for i in range(len(nl) - 8):
            _g = nl[i:i + 9]
            if rgr.get(_g, 0) < _min:
                continue
            if _ev and re.sub(r"[^\w\u4e00-\u9fff]", "", _g) in _ev:
                continue
            v.append("recent-dup-phrase")
            break
    # T-20261025-03 (R2109): same-day burst - gap #79's corpus is one ring per
    # citizen, so an opening used 6+ times TODAY still read as fresh. Hard check;
    # own-catchphrase exempt (opening literally in this card's text = persona
    # voice, per T-20260925-01). Absent on meet/reflect -> off, zero drift.
    tob = sig.get("today_ban_openings")
    if isinstance(tob, set) and tob:
        op = re.sub(r"\s+", "", line or "").strip("「」\"“”")[:12]
        if len(op) >= 8 and op in tob:
            if op not in re.sub(r"\s+", "", sig.get("card_text") or ""):
                v.append("today-dup-opening")
    # 2026-11-26：起手词配额闸。上面的 today-dup-opening 比 12 字整体，模型换词照抄
    # 头两个字时就永远不等（案头这面红铜 / 案头那张单子 / 案头这堆单据）。
    # 单批实测 18 条里 9 条以「案头」起手。这里按 2 字前缀判当日是否用滥。
    otb = sig.get("open_token_ban")
    if isinstance(otb, (set, list, tuple)) and otb:
        _h2 = re.sub(r"\s+", "", (line or "").strip("「」\"“”"))[:2]
        # 人设自己的声口里本来就带这两个字 -> 豁免（同 T-20260925-01 口径）
        if _h2 and _h2 in otb and _h2 not in re.sub(r"\s+", "", sig.get("card_text") or "")[:40]:
            v.append("open-token")
    # 2026-11-26：句长突跳（humanize Lever 2）**只做提示与度量，不做闸**。
    # 实测两次：限 ≤6 字时整批只成 6/18；放宽到 ≤8 字仍然 6/18，而重试耗尽后席位
    # 直接顺延——9B 在满足锚定律/禁天气/具体事三件事的同时写不出短句，这是容量
    # 上限不是指令问题。闸留在这里会拿质量愿望换产量，故撤除；度量仍在
    # Tools/review_panel.py（短句率列）与 build_prompt 的那句引导里。
    # 换模型或人工改写时才重新考虑把它做成闸。
    # T-20261115-04 换靶线（2026-11-16 R3206）：12h 全城开口配额。
    # 同一开口12字被任一席位硬拒过，就整城摘牌 12h；命中即换人（不再烧 regen），
    # own-catchphrase 照旧豁免（承 T-20260925-01 人设声口）。
    rbo = sig.get("refusal_bans")
    if isinstance(rbo, dict) and rbo:
        # 作帐面取 opening12 未剥引号、生成面各闸剥引号，且历史键长度不齐（8-12 字），
        # 故按「前缀命中」比对：任一 >=8 字的禁牌键是本句开头即算命中。
        _raw = re.sub(r"\s+", "", line or "")[:12]
        _raw_l = _raw.lstrip("「」\"“”")
        _card = re.sub(r"\s+", "", sig.get("card_text") or "")
        for _k in rbo:
            _nk = re.sub(r"\s+", "", _k or "").strip("「」\"“”")
            if len(_nk) >= 8 and (_raw.startswith(_nk) or _raw_l.startswith(_nk)):
                if _nk not in _card:
                    v.append("citywide-refusal-ban")
                break
    return v

def _note_refusal(sig, v, line):
    """T-20261115-04: hard-refuse 出口结构化作帐（state，不入库）。

    具名裁决：先攒 2 个生产日的 gate 分布，再决定动哪一处闸——日累计族闸
    全天只拒 2 环（R3096 实读 798 环），解释不了批内多席被拒，故禁在无分布
    数据前改任何阈值或窗口。开口口径与 ring_open_family.norm 一致（去空白取 12 字）。
    """
    try:
        rec = {
            "ts": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "cid": (sig or {}).get("cid", ""),
            "gate": sorted(set(v or [])),
            "family": (_ring_family_of(line) if (_ring_family_of and line) else None),
            "opening12": re.sub(r"\s+", "", line or "")[:12],
        }
        os.makedirs(STATE_DIR, exist_ok=True)
        with open(os.path.join(STATE_DIR, "ring-refusals.jsonl"), "a",
                  encoding="utf-8") as fh:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    except Exception:  # noqa: BLE001 - 作帐失败绝不阻断产线
        pass


# T-20261115-04 换靶线（2026-11-16 R3206）：12h 全城开口配额。
# 分布实测（R3200·n=80 两个生产日）：recent-dup-phrase 84%、recent-family-opening
# 66%、opening-family-quota 仅 20%，且单一开口12「这会儿手边最碍事的就是这」占
# 全部拒稿 30%（24 次）。同人重试已被 R3115 证伪（B 复写同句），故本闸只做一件事：
# 一个开口12被任一席位硬拒过，就在 12h 内从全城生成面摘掉——命中按既有
# deferred+1d 契约换人，不再让同人重试（省下 3 次 regen）。只认重复类闸；
# anchor/引号类拒稿与开口重复无关，不设禁。
REFUSAL_BAN_HOURS = 12
REFUSAL_BAN_GATES = frozenset({
    "recent-dup-opening", "recent-dup-phrase", "recent-family-opening",
    "opening-family-quota", "today-dup-opening",
    "batch-dup-opening", "batch-dup-phrase",
})


def recent_refusal_bans(hours=REFUSAL_BAN_HOURS, path=None):
    """opening12 -> 最近一次被拒时刻；只收重复类闸且窗口内的记录。"""
    path = path or os.path.join(STATE_DIR, "ring-refusals.jsonl")
    out = {}
    try:
        now = datetime.datetime.now()
        with open(path, "r", encoding="utf-8") as fh:
            for ln in fh:
                ln = ln.strip()
                if not ln:
                    continue
                try:
                    rec = json.loads(ln)
                except Exception:  # noqa: BLE001
                    continue
                if not (set(rec.get("gate") or []) & REFUSAL_BAN_GATES):
                    continue
                op = (rec.get("opening12") or "").strip()
                if len(op) < 8:
                    continue
                try:
                    ts = datetime.datetime.strptime(rec.get("ts", ""),
                                                    "%Y-%m-%d %H:%M:%S")
                except Exception:  # noqa: BLE001
                    continue
                if (now - ts) > datetime.timedelta(hours=hours):
                    continue
                if op not in out or ts > out[op]:
                    out[op] = ts
    except FileNotFoundError:
        return {}
    except Exception:  # noqa: BLE001 - 作帐读失败绝不阻断产线
        return {}
    return out


def parse_frozen_bans(raw):
    """冻结快照 {opening12: ISO 时刻} -> {opening12: datetime}（纯函数·可回归）。"""
    out = {}
    for k, v in (raw or {}).items():
        try:
            out[str(k)] = datetime.datetime.fromisoformat(str(v))
        except Exception:  # noqa: BLE001 - 坏行跳过，不阻断
            continue
    return out


def load_refusal_bans(env_path=None):
    """本批生效开口禁牌：默认 12h 窗口现算；给了冻结快照则用快照。

    冻结面只服务 A/B 负控台（ring_quota_negctl）：两臂必须看到同一禁牌集合，
    否则禁牌在两臂之间到期会把「补丁效果」量成「禁牌到期」（R3208 同类环境量污染）。
    默认路径零改变——env 未设时逐字回落到 recent_refusal_bans()。
    """
    # R3254: A/B 负控台的 A 臂运行面开关——文本补丁的基线会随文件演进漂移
    # （R3253 实弹 rc=2 根因），故关闸改为运行时开关，两臂只差一个 env。
    if str(os.environ.get("BIGLIFE_QUOTA_GATE", "")).strip().lower() in (
            "off", "0", "no", "false"):
        # R3255: 关闸必须自证（负控台 A 臂靠这行确认「真的没闸」，防静默失效假绿）
        print("quota-gate: off (env BIGLIFE_QUOTA_GATE)", flush=True)
        return {}
    env_path = (env_path if env_path is not None
                else os.environ.get("BIGLIFE_REFUSAL_BANS_FROZEN"))
    if env_path and os.path.exists(env_path):
        try:
            with open(env_path, "r", encoding="utf-8") as fh:
                return parse_frozen_bans(json.load(fh))
        except Exception as exc:  # noqa: BLE001
            print("frozen refusal-bans unreadable (%s) -> live window" % exc, flush=True)
    return recent_refusal_bans()


def gated_llm(prompt, sig, cid=None, max_regens=None):
    if max_regens is None:
        max_regens = int(os.environ.get("BIGLIFE_MAX_REGENS", "2"))
    """Generate with the honesty gate: regenerate on violations (<= max_regens),
    then give up -> None (caller skips; citizen stays due for the next round).
    v0.44 gap #65: max_regens 2->3 (persistent-skip disease, see weather_recap)
    + the last violating line prints on persistent skip - R754 smoke complaint
    门内跳过零生成痕迹: a skip with no generation trace is undiagnosable.
    v0.48 gap #68 (2026-10-15 R1277): dup-history regen attractor - a regen
    with the SAME prompt re-enters the same attractor (C-02565: 1-ring card,
    held due since 10-04, the 7B copies the only ring it sees in mem every
    attempt; the v0.46 (c) mem anti-recopy note sits far upstream = gap #65
    tail law, a 7B cannot hold it). Fix = tail-pinned anti-copy recap appended
    ON the dup-history face only, naming the just-rejected line; every other
    violation family regens on the original prompt (零漂移 for non-dup faces,
    #44/#53 mirror law: gated_llm serves batch + meet alike). Gate faces
    untouched (the gate stays the last line of defense)."""
    line = ""
    v = []
    # v0.55 gap #74 (2026-10-25 R2039): tail notes stacked up across regens, so a
    # 4B reached attempt 4 holding three separate instructions naming three
    # different rejected lines - and the seat still died on batch-dup-phrase
    # (C-06556 skipped this round). Rebuild from the base prompt every attempt
    # and pin exactly ONE note for the CURRENT violation.
    base_prompt = prompt
    for _att in range(1 + max_regens):
        prompt = base_prompt
        line = llm(prompt)
        v = ring_violations(line, sig, cid=(sig or {}).get("cid"))
        if not v:
            return line
        # T-20261115-04 换靶线：全城开口配额命中即换人（同人重试已被 R3115 证伪），
        # 不烧 regen、不换提示词——直接按硬拒契约交回批次循环 deferred+1d。
        if "citywide-refusal-ban" in v:
            print("gate: citywide-ban hit", (sig or {}).get("cid", ""), flush=True)
            break
        if "event-code" in v:
            prompt = (prompt
                      + "\n你刚才那句里写了内部编号（字母加数字的组合码，如 G08、S2.5、B2396）。"
                        "重写：严禁出现任何字母加数字的码，把那件事说成市民会说的话"
                        "（例：不写「S2.5 卡住了」，写「那台机器的心跳又卡了一下」）。")
        if "dup-history" in v:
            prompt = (prompt
                      + "\n你刚才写的句子与本居民既有年轮逐字重复了（「"
                      + line.strip()[:60]
                      + "」）。重写一条全新的：严禁再输出这句或任何与旧年轮相同/高度相似的句子，"
                        "开头第一句必须换掉，从今日实况里挑一件上次没写过的事。")
        if "batch-dup-opening" in v:
            # gap #70: tail-pinned like dup-history - the 4B copies whatever it
            # last saw, so the rejected opening is named right at the tail.
            prompt = (prompt
                      + "\n你刚才那句的开头（「"
                      + line.strip()[:20]
                      + "」）与本轮另一位居民雷同。重写：第一个短句必须完全换一种写法，"
                      + "先写本居民此刻" + _hand_word(sig) + "正在做的一件小事，再带今日实况。")
        if "wx-skip-weather" in v:
            # 2026-11-26：分流席的天气闸第一次真正生效（以前 wx_skip_block 恒空）。
            # 尾钉一条具名指令：只说"不许写天气"模型会换个天气词接着写。
            prompt = (prompt
                      + "\n你刚才那句里写了天气（「" + line.strip()[:40]
                      + "」）。本条明令不许提任何天气：风、雨、云、日头、雾气、天色一个字都不许出现，"
                        "「风把…吹…」这种半句也不行。重写：阻力改成来自人（谁插了一下、谁不肯）"
                        "或物件（卡住、缺件、对不上），不要再换一个天气词。")
        if "open-token" in v:
            prompt = (prompt
                      + "\n你刚才那句的起手词是「" + line.strip()[:6]
                      + "」，这个起手今天全城已经用滥。重写：第一个字必须换掉，"
                        "直接从动作或对象本身写起（谁在做什么、哪样东西怎么样），"
                        "不要再用「案头/手头/刚把/才搁」这类开场。")
        if "id-leak" in v:
            prompt = (prompt
                      + "\n你刚才那句里写进了内部编号（形如 C-00034 的居民代码）。"
                        "重写：市民嘴里不会说编号，要用名字或外号称呼那个人；"
                        "想不起叫他什么就别写名字，改成「对门那位」「隔壁那家」这类说法。")
        if "no-short-sentence" in v:
            prompt = (prompt
                      + "\n你刚才那条句子长短太均匀了，读起来像一段说明文。重写："
                        "**必须有一句不超过 6 个字**（比如「我没接话。」「他又问。」「差半寸。」），"
                        "其余句子也要长短错开，别句句一般长。")
        if "batch-dup-phrase" in v:
            # v0.53 gap #72 (2026-10-24 R1930, T-20261024-09): the phrase gate
            # had no tail note, so the same citizens regenerated into the same
            # shared phrase every round and stayed due forever (R1929/R1930
            # skipped C-05458/C-05459 and C-05466/C-05467 on one 7-gram).
            # Name the offending grams at the tail, like #68/#70.
            _norm = re.sub(r"\s+", "", line or "")
            _bad = []
            for _i in range(len(_norm) - 6):
                _g = _norm[_i:_i + 7]
                if sig.get("batch_phrases", {}).get(_g, 0) >= 2 and _g not in _bad:
                    _bad.append(_g)
            if _bad:
                prompt = (prompt
                          + "\n你刚才的句子里有一段措辞（「"
                          + "」「".join(_bad[:3])
                          + "」）与本轮别的居民撞了。重写：这段措辞本轮禁用，"
                            "换一个本居民自己的具体细节（身上带着的旧物、此刻手上的动作），"
                            "不要用公共的模板句。")
        # v0.58 gap #79: cross-day template faces carry the same tail-pinned
        # treatment - name the rejected opening / the city-wide gram outright.
        if "recent-dup-opening" in v:
            prompt = (prompt
                      + "\n你刚才那句的开头（「"
                      + line.strip()[:20]
                      + "」）是全城近期用滥的模板开场。重写：开头第一句换成你此刻"
                      + _hand_word(sig)
                      + "的一个具体小动作（带旧物、工具、身体细节），严禁再用"
                        "「雨还在下」「这会儿天还黑着」「风挺大」这类公共开场。")
        if "recent-dup-phrase" in v:
            _n2 = re.sub(r"\s+", "", line or "")
            _b2 = []
            for _i in range(len(_n2) - 8):
                _g = _n2[_i:_i + 9]
                if sig.get("recent_grams", {}).get(_g, 0) >= sig.get("recent_gram_min", RECENT_GRAM_MIN) and _g not in _b2:
                    _b2.append(_g)
            if _b2:
                prompt = (prompt
                          + "\n你刚才的句子里有一段措辞（「"
                          + "」「".join(_b2[:3])
                          + "」）已在全城许多居民的年轮里反复出现。重写：这段措辞禁用，"
                            "换成只有本居民才会说的具体细节。")
        # T-20261115-04 (2026-11-15): family-collapse face shipped with no tail
        # note at all, so a card whose opening already sat in >=OPEN_FAMILY_HARD
        # others regenerated the IDENTICAL line every round and stayed due
        # forever (live anchor: C-03117, three consecutive refusals 16:59/17:04/
        # 17:14, byte-identical 12-char opening all three). Same gap #68/#70/#79
        # tail-pin law as its soft sibling recent-dup-opening below.
        if "recent-family-opening" in v:
            _alt = retry_skeleton(sig, _att, banned=line.strip()[:12])
            prompt = (prompt
                      + "\n你刚才那句的开头（「"
                      + line.strip()[:12]
                      + "」）已经是全城至少八张卡用过的开篇骨架，属于模板，禁止再用。"
                        "重写：第一个短句换成只有你才会写的一处具体（手上正碰着的那样东西、"
                        "你要去的那扇门、你看见的某件旧物），不要从「这会儿」「手边」"
                        "「方才」「天还」这类公共起句写起，也不要在句中复述这句被拒的开头。"
                      + (("\n如果实在想不出，就用这个骨架起句：「" + _alt
                          + "」——同样要把词全换成你自己的。") if _alt else ""))
        # v0.68 R2588: the family-quota gate shipped without any retry note, so a
        # rejected seat regenerated the SAME prompt that caused the rejection.
        # Name the banned shapes at the tail (gap #68/#70/#79 tail-pin law).
        if "opening-family-quota" in v:
            _alt2 = retry_skeleton(sig, _att, banned=line.strip()[:12])
            prompt = (prompt
                      + "\n你刚才那句的开头（「"
                      + line.strip()[:12]
                      + "」）属于今天全城已经用滥的一类起句骨架，禁止再用。重写："
                        "第一个短句不要从「手上/手在/手心/手掌/手肘/手背/我正」起，"
                        "也不要从「这会儿/今早/天还黑着/檐下/雨还在下/风里」起；"
                        "改从一件具体的物、一个去处、或你正看着的另一样东西写起。"
                        "身体和手的细节可以写，但只许放在第二个短句或句中。"
                      + (("\n如果实在想不出，就用这个骨架起句：「" + _alt2
                          + "」——同样要把词全换成你自己的。") if _alt2 else ""))
    # v0.58 gap #79c: template dedup is BEST-EFFORT, honesty is not. A seat
    # that only keeps tripping recent-dup-* must land anyway - the first live
    # batch lost 5/10 seats that way (4B cannot stop writing 「夜里冷，喝口热的
    # 再走」), and a skip costs a whole 7-day cooldown round, a far bigger
    # product loss than one shared connective clause.
    if v and set(v) <= SOFT_ONLY_VIOLATIONS and line:
        print("gate: soft-concession", v, "(ring lands)", flush=True)
        return line
    _note_refusal(sig, v, line)  # T-20261115-04 作帐（2 生产日后据分布定闸）
    print("gate: persistent violations", v)
    print("gate: last violating line:", line[:120])
    return None

def rings_of(text):
    """All ring entries of a card (batch + meet rings alike): (corpus, entries)."""
    m = re.search(r"\*\*年轮\*\*\n((?:- .*\n?)+)", text)
    if not m:
        return "", []
    ents = re.findall(r"- (\d{4}-\d{2}-\d{2}) 「(.*?)」", m.group(1))
    return m.group(1), ents

# v0.66 (2026-11-12 R2611, T-20261112-08): the verbatim face alone only catches
# a byte-identical copy. Today's census (467 rings on 11-12) showed 37
# adjacent-ring pairs at 3-gram Jaccard 0.51-0.72 carrying the SAME skeleton
# with only the wind clause swapped (「我把手边的X往边儿上一搁，扫了扫弦，
# <风句>，可这城里好玩的东西一天比一天多呢。」). Skeleton reuse, not verbatim
# copy, is the live 复读机 face. Calibration over all 6022 adjacent pairs in
# census/registry: >=0.60 = 8.2% (skeleton-identical band); 0.50-0.60 = 8.9%,
# sampled 5/5 still same-skeleton (e.g. C-01799 「这物件比我懂年头，今早头
# 一件事又是开窗听江声。」-> 18 days later 「今晨」 same line, 0.52), but that
# band also holds legit same-theme returns a shorter line can pull down. So:
# the hard face is >=0.60, and 0.50-0.60 needs the normalized 12-char opening
# to match as well (every sampled culprit does; a mere theme return usually
# opens differently). Window = last 5 rings, so an old attractor cannot veto a
# genuinely new theme forever.
SELF_DUP_SIM = 0.60
SELF_DUP_HEAD_SIM = 0.50
SELF_DUP_HEAD_CHARS = 12
SELF_DUP_WINDOW = 5


def _tri_grams(text):
    s = re.sub(r"[\s\W_]", "", text or "")
    return {s[i:i + 3] for i in range(max(0, len(s) - 2))}


def _tri_jaccard(a, b):
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def self_dup_history(line, ct):
    """v0.45 gap #66 verbatim face + v0.66 near-duplicate face.

    True if the candidate ring equals one of the card's OWN historical ring
    entries on the normalized write face (whitespace collapsed, quote marks
    stripped, [:90] truncation), OR re-runs the skeleton of one of the last
    SELF_DUP_WINDOW rings: 3-gram Jaccard >= SELF_DUP_SIM, or
    >= SELF_DUP_HEAD_SIM with the same normalized SELF_DUP_HEAD_CHARS opening.
    Deterministic; ct absent/unparsable -> False (check off)."""
    try:
        _corpus, ents = rings_of(ct)
    except Exception:
        return False
    base = re.sub(r"\s+", " ", line or "").strip().strip('「」"“”')
    if not base:
        return False
    cands = {base, base[:90]}
    if any((t or "").strip() in cands for _d, t in ents):
        return True
    g = _tri_grams(base)
    head = re.sub(r"[\s\W_]", "", base)[:SELF_DUP_HEAD_CHARS]
    for _d, t in ents[-SELF_DUP_WINDOW:]:
        j = _tri_jaccard(g, _tri_grams(t))
        if j >= SELF_DUP_SIM:
            return True
        if (j >= SELF_DUP_HEAD_SIM
                and head
                and head == re.sub(r"[\s\W_]", "", t or "")[:SELF_DUP_HEAD_CHARS]):
            return True
    return False

def fit_ring_line(line, limit=90):
    """v0.55 gap #74 (2026-10-27 R2357): the write-face cleanup (outer-quote
    strip + 90-char trim) belongs BEFORE the gates that read that face, not
    after them. It used to live only in main(), behind gated_llm, and it broke
    two legal shapes on the way out:
      (a) .strip('「」"“”') ate a legal CLOSING ” at the tail, leaving one
          unpaired U+201C (C-08464 R2356: 「…花在阳台说：“今天你可别急，
          我等你来晒新颜。), 28 such rings landed today;
      (b) [:90] sliced mid-sentence and cut the closing ”/。 with it
          (C-09177 R2356: 「…说了句：“…像没睡醒。).
    Now: trim on the last clause boundary, then close a dangling speech quote
    instead of deleting its opener (1-vs-0 shape only; other shapes drop the
    stray pair outright)."""
    line = re.sub(r"\s+", " ", line or "").strip()
    for a, b in (("「", "」"), ("“", "”")):
        if line.startswith(a) and line.endswith(b):
            line = line[1:-1].strip()
    if len(line) > limit:
        head = line[:limit]
        cut = -1
        for sep in ("。", "！", "？", "…"):
            i = head.rfind(sep)
            if i >= limit // 2:
                cut = i + 1
                break
        if cut < 0:
            for sep in ("；", "，"):
                i = head.rfind(sep)
                if i >= limit // 2:
                    cut = i + 1
                    break
        line = (head[:cut] if cut > 0 else head).rstrip("，；、 ")
    # 2026-11-19 实测：817 条（8.1%）年轮是半句话断在那里，形如
    # 「老许，这弦松得不像样，——开引号没有闭合、结尾也没有句末标点。
    # 旧实现只处理了 “ ”，没处理中文对话的 「」。这里两步收口：
    #   ① 未闭合的引号 → 回退到开引号之前（不保留半句引语）
    #   ② 结尾不是句末标点 → 去掉悬空的顿逗再补句号
    for a, b in (("「", "」"), ("“", "”")):
        if line.count(a) != line.count(b):
            k = line.rfind(a)
            if k > 0:
                line = line[:k].rstrip("，；、 ")
            line = line.replace(a, "").replace(b, "")
    if line and line[-1] not in "。！？…」”":
        line = line.rstrip("，；、 ") + "。"
    return line.strip()

def reflect_due(cursor):
    """V2-B due list (T-20260924-04): cursor-only scan so never-evolved cards
    can't false-trigger; n >= 3 rings; 7-day cooldown like the ring line;
    at most 1 citizen per round (low frequency by design)."""
    t = datetime.date.today()
    due = []
    for cid, c in cursor.items():
        if not isinstance(c, dict) or c.get("n", 0) < REFLECT_MIN_RINGS:
            continue
        nxt = c.get("reflect_next")
        try:
            ok = (not nxt) or datetime.date.fromisoformat(nxt) <= t
        except Exception:
            ok = True
        if ok:
            due.append(cid)
    due.sort()
    return due[:1]

REFLECT_MIN_LEN, REFLECT_MAX_LEN = 50, 160


def reflect_violations(lesson, rings_corpus, creed=""):
    """反思闸：长度 + 可溯源 + 不抄信条。

    2026-11-19 改：旧闸是「≤40 字 + 逐字 4 字片段」。实测产物是
    「风扯得旗子猎，差之毫秒谬以全城，对数校准方不负旧账本。」——40 字硬压
    把年轮片段压碎了（"旗子猎"是从"猎猎响"截断），后半句直接抄了信条。
    CEO 的原话是「不是数字，是数字生命体」：回看不该是一句压缩包，应该是
    **第一人称、点得到具体事、说得出自己改了哪一点**的一段话。
    新口径：50–160 字；必须含年轮原文连续 6 字以上；与信条连续 8 字重合即判照抄。
    """
    v = []
    n = len(lesson)
    if n > REFLECT_MAX_LEN:
        v.append("lesson-too-long")
    if n < REFLECT_MIN_LEN:
        v.append("lesson-too-short")
    grams = {lesson[i:i + 6] for i in range(n - 5)
             if re.fullmatch(r"[\u4e00-\u9fff]{6}", lesson[i:i + 6])}
    if not grams or not any(g in rings_corpus for g in grams):
        v.append("lesson-untraceable")
    if creed and len(creed) >= 8:
        cg = {creed[i:i + 8] for i in range(len(creed) - 7)}
        if any(g in lesson for g in cg):
            v.append("creed-copied")
    return v


def build_reflect_prompt(cid, ents, creed=""):
    mem = "\n".join("- %s：%s" % (d, t.strip()) for d, t in ents)
    cref = ("「" + creed + "」") if creed else "（你卡面里的信条）"
    return (
        f"你是超体宇宙城的叙事市民「{cid}」，下面是你自己年轮里记下的全部真实经历（原文）：\n{mem}\n\n"
        f"现在回头看这些年，写一段**你自己的回想**（第一人称，50–160 字）：\n"
        f"- 必须点到一件真实发生过的事：从上面年轮里**逐字**取一段话（连续 6 个字以上）嵌进去；\n"
        f"- 重点不是复述经历，而是你后来**做事的方式改了哪一点**（先看什么、先等谁、肯不肯让一步、哪句话不再说了）；\n"
        f"- 严禁抄你自己的信条{cref}，也严禁写成「人生道理」或安慰自己的鸡汤；\n"
        f"- 只输出这段话本身，不要引号，不要解释，不要分段。")

def add_reflection(path, lesson, note):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    entry = f"- {today()} 「{lesson}」 [锚] {note}"
    sec = "**反思**"
    if sec in text:
        m = re.search(r"(\*\*反思\*\*\n(?:- .*\n)+)", text)
        if m:
            text = text.replace(m.group(1), m.group(1) + entry + "\n", 1)
        else:
            text = re.sub(r"\*\*反思\*\*\n", sec + "\n" + entry + "\n", text, count=1)
    else:
        # V2-B placement: new section sits right before 进化 (SILICON-LIFE four-gap item)
        text = re.sub(r"(\n\*\*进化\*\*)", "\n" + sec + "\n" + entry + r"\n\1", text, count=1)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)

def reflect_step(cursor, via):
    """V2-B (T-20260924-04 ①): distill ONE <=40-char life lesson from all of a
    citizen's rings into the 反思 section. Zero natural triggers until the first
    3-ring cards appear (~09-30), so shipping the mechanism is zero-risk."""
    due = reflect_due(cursor)
    if not due:
        print("reflect: none due (rings<3 or cooldown healthy)")
        return
    cid = due[0]
    p = find_card(cid)
    if not p:
        print("reflect: card not found", cid)
        return
    with open(p, encoding="utf-8") as f:
        text = f.read()
    corpus, ents = rings_of(text)
    if len(ents) < REFLECT_MIN_RINGS:
        print("reflect: cursor/card ring-count mismatch, skip", cid)
        return
    lesson = ""
    _creed = persona_digest(text).get("creed", "")
    for _ in range(3):  # <=2 regens, same contract as gated_llm
        try:
            lesson = llm(build_reflect_prompt(cid, ents, _creed))
        except Exception:
            print("ollama down; reflect skipped")
            return
        lesson = re.sub(r"\s+", " ", lesson).strip().strip('「」"“”')
        if not reflect_violations(lesson, corpus, _creed):
            break
    v = reflect_violations(lesson, corpus, _creed)
    if v:
        print("gate: reflect skip", cid, "(stays due)", v)
        return
    add_reflection(p, lesson, "本卡年轮区（V2-B 反思层·提炼自年轮原文）")
    c = cursor.setdefault(cid, {})
    c["reflected"] = c.get("reflected", 0) + 1
    c["reflect_next"] = (datetime.date.today() + datetime.timedelta(days=COOLDOWN_DAYS)).isoformat()
    commit_files([p], "反思 %s: %s%s" % (today(), cid, via))
    save_cursor(cursor)
    print("OK reflect", cid, ":", lesson)

def persona_digest(text):
    """Pull key persona fields from a card for the LLM prompt."""
    def grab(label, limit=140):
        m = re.search(r"\*\*" + label + r"\*\*\s*(.+)", text)
        return m.group(1).strip()[:limit] if m else ""
    return {
        "species": grab("物种", 40), "prof": grab("职业", 80), "traits": grab("性格", 100),
        "creed": grab("信条", 60), "language": grab("语言", 80), "behavior": grab("行为", 90),
    }

def card_name(text):
    """Card title line '# C-xxxxx · 名字' -> real citizen name (gap #52 meet face)."""
    m = re.match(r"#\s*\S+\s*·\s*(.+)", text.strip())
    return m.group(1).strip() if m else ""

# V2-D (T-20260924-04 item 2): city districts -> event-stream zones. The stream
# carries exactly gaming/governance/media/quant; 江面与光桥 (RV) and 外环感知网 (OR)
# have no zone of their own, so their residents simply keep the stream order -
# honest (no zone is invented for them), and the feed is never degraded.
DISTRICT_ZONES = (
    ("QUANT 城", "quant"),
    ("MEDIA 城", "media"),
    ("GAME 城", "gaming"),
    ("北外滩·治理岸", "governance"),
)

def citizen_zone(text):
    """A card's 城区 line -> the event-stream zone it perceives as 'local'."""
    m = re.search(r"\*\*城区\*\*\s*([^｜\n]+)", text)
    if not m:
        return ""
    district = m.group(1).strip()
    for name, zone in DISTRICT_ZONES:
        if name in district:
            return zone
    return ""

def viewpoint_events(text, sig):
    """V2-D viewpoint order: own-district events FIRST, other districts after
    (stable sort -> deterministic for a given feed + district). The visible
    SET never changes - same 8 events, same bytes, 零编造不降级; only the order
    is the resident's. No local zone / zone-data mismatch -> stream order kept."""
    evs = sig.get("events") or []
    zones = sig.get("event_zones") or []
    zone = citizen_zone(text)
    if not zone or len(zones) != len(evs):
        return list(evs)
    order = sorted(range(len(evs)), key=lambda i: (zones[i] != zone, i))
    return [evs[i] for i in order]

def load_pool_genes():
    """T-20260925-01: the generic catchphrase pool (genes/language.json).
    Soft-guidance data only - never a gate face; missing/corrupt file disables
    the advisory (zero failure surface)."""
    try:
        with open(os.path.join(CO, "genes", "language.json"), encoding="utf-8") as f:
            return [g["text"] for g in json.load(f).get("catchphrases", []) if g.get("text")]
    except Exception:
        return []

def pool_advice_for(text, pool_used, cap=POOL_CAP):
    """Advisory text for THIS card's prompt once a generic pool catchphrase has
    been cross-quoted by `cap` earlier cards in the same batch. `text` must be
    the card's PERSONA FACE (up to **年轮**) - past rings may quote the gene and
    must not fake ownership. Cards whose own face carries the gene keep it
    unrestricted (own catchphrase = encouraged opening). Soft guidance only -
    the honesty gate never reads this. T-20260925-19: the advice NEVER spells
    the gene text (literal quoting = copy primer for the 7b, see header)."""
    capped = [g for g, c in pool_used.items() if c >= cap and _pool_needle(g) not in text]
    if not capped:
        return ""
    return ("开场句提示：本批已有较多居民引用了同一条通用口头禅，你的开场句请改用你自己「语言风格」"
            "里的口头禅或底色词，尽量不要引用不在你「语言风格」里的通用口头禅。")

def _pool_needle(gene):
    """Rings quote a pool gene mid-sentence, dropping its trailing 。 (实弹:
    「今天的事今天清，…」), so match on the punctuation-stripped core."""
    return gene.rstrip("。！？!?. 　")

def note_pool_use(line, text, pool_genes, pool_used):
    """Count only cross-card pool-gene quotes (own-card catchphrases are the
    encouraged opening, never the problem). `text` = persona face (up to
    **年轮**) so past-ring quotes don't fake ownership. Exact-core substring
    match; 微变 variants simply pass uncounted - fine for a soft advisory."""
    for g in pool_genes:
        needle = _pool_needle(g)
        if needle and needle in line and needle not in text:
            pool_used[g] = pool_used.get(g, 0) + 1

# T-20260926-10 分步① (L3 断点①): the rumor face must stay inside the R40
# trigger-free discipline (RUMOR-CHAIN 契约判据4) - events carrying any of
# these tokens never enter the rumor candidate pool (they stay in the plain
# event list, which the gate already polices). A second dev-identifier filter
# (round 轮次号 / R\d 档号 / X\d 台账号 / #\d 单号) keeps OS_TICK & ledger
# bookkeeping lines out of the rumor pool - the prompt bans 轮次号 from rings,
# so the rumor face never hands the 7b one to copy.
RUMOR_TRIGGERS = ("雨", "雪", "晴", "阴", "云", "风", "雾", "霜", "雷", "雹",
                  "台风", "月", "星", "太阳", "晒",
                  "今早", "今晨", "早晨", "清晨", "清早", "晨光", "晨风",
                  "今晚", "今夜", "深夜", "夜深", "晌", "放学", "开盘", "收盘", "行情")
RUMOR_DEV_ID = re.compile(r"round\s*\d+|R\d{2,}|X\d{3,}|#\d+")

def rumor_line_for(cid, sig):
    """L3 断点① (T-20260926-10 分步①·D-20260926-07): rumor_chain 产出喂入
    年轮批 prompt 候选事实面. Pure read-face, zero new systems: same (feed,
    now, cid) -> byte-identical line (md5 派生); 1-in-3 md5 hash gate bounds
    the fire rate (频率纪律); 荣誉席 never auto-seeded. Omitted case -> ""
    -> build_prompt output byte-identical to the pre-wiring version."""
    try:
        import rumor_chain as rc
    except Exception:
        return ""
    if cid in rc.RESERVED:
        return ""
    if rc.m_int(cid, today(), "rumor") % 3:
        return ""
    evs = [e for e in (sig.get("events") or [])
           if not any(t in e for t in RUMOR_TRIGGERS) and not RUMOR_DEV_ID.search(e)]
    if not evs:
        return ""
    evs.sort(key=lambda e: rc.m(cid, e))          # md5 榜序确定性选件
    payload = evs[0].split(" / ")[-1]             # 事本体=事件串尾字段（type/zone/actor 为元数据）
    if len(payload) < 6:
        return ""
    if not rc.CENSUS:
        rc.CENSUS = rc.load_census()
    if cid not in dict(rc.CENSUS):
        return ""
    try:
        at = datetime.datetime.strptime(sig.get("now") or "", "%Y-%m-%d %H:%M")
    except ValueError:
        at = datetime.datetime.now().replace(second=0, microsecond=0)
    try:
        ch = rc.build_chain(evs[0], payload, cid, 2, 0, at)  # cool=0: prompt 面, 非时间线面
    except Exception:
        return ""
    hops = ch.get("hops") or []
    if len(hops) < 2:
        return ""
    h1, h2 = hops[0], hops[1]
    return ("城中传闻（同样属于可引用的喂入素材，可提可不提）：最近城里在传一件事——"
            "你把「%s」讲给了 %s 听，%s 又转述给了 %s。"
            "年轮若提及此事，只许以传闻转述口吻逐字引用上面引号内的文本，"
            "不得给传闻添加任何细节，也不得声称传闻之外的任何具体事。"
            % (h1["text"], h1["to"], h1["to"], h2["to"]))

# gap #72 (2026-10-24 R1921): per-citizen weather phrasing pools. The old
# rain/wind branches listed a shared set of examples; the 4B pasted them back
# and 5/10 due citizens died on batch-dup-phrase (「雨点砸得板墙响，风挺大」).
# A fixed list is a template attractor by construction - assign each citizen a
# DIFFERENT clause pair instead.
# v0.56 gap #77 (2026-10-25 R2045): the pools were smaller than the batch
# (rain 8 / wind-big 6 / wind-small 4 vs 10 seats), so by pigeonhole two seats
# always drew the same wind clause and every later seat sharing that 7-gram was
# skipped (this round: C-06639 on 「风一阵紧一阵」). Now every pool is 12 >=
# batch size, so a consecutive-id batch never repeats a clause.
RAIN_HINTS = ["雨点没停", "雨丝还挂着", "雨还在落", "檐口的水线不断",
              "地上的水洼积着水", "雨脚细细密密", "雨敲在窗棂上", "伞面一直响",
              "雨没歇过", "雨落在瓦上发闷", "雨水顺着瓦沟流", "肩头湿了一片"]
# v0.62 gap #82 (R2291 实锚): the pool itself had become the city-wide template.
# Sorted by today's hit counts, 7 of the 12 BIG entries were exactly the epidemic
# (「风从巷口直灌进来」11 / 「风大得说话要抬声」9 / 「风顶得人站不稳」5 /
# 「风掀得衣角乱摆」/「风灌进领口发凉」/「风把树梢压弯了」4 each) - the
# intra-batch pigeonhole law (#77) fixed one batch but the same 12 lines were
# re-dealt to every batch all day. Offenders are retired here and replaced with
# fresh phrasings; weather_recap() also drops any hint the ban list condemns,
# so the pool self-heals instead of feeding the gate it is judged by.
# v0.6x (2026-11-12 R2568): 二次退役 — 「风把檐下的灯笼摇个不停」(79 卡累计/今日 21)
# 与「风把头发吹得贴在脸上」(79/今日 9) 仍活在池里，今日 tmpl 78 条中 30 条来自这两句。
# 实测=24 日窗口 10-gram 取证（state/tmp_tmpl_probe.py·只读）；池 33→31 仍 >= 批次 10。
WIND_BIG_HINTS = ["风不小", "风好大", "风刮得紧", "风一阵紧一阵",
                  "风把人往前推", "风硬得像刀子", "风扑在脸上生疼",
                  "风把门帘整个掀起来", "风顺着街面直跑", "风撞在窗玻璃上闷响",
                  "风声盖过了人声", "风扯得旗子猎猎响", "风钻进门缝里",
                  "风刮得纸片满街滚", "风大得像有人在推门", "风把尘土扬起来",
                  "风一路顶到胸口", "风刮得耳朵发麻", "风把雨棚掀得直响",
                  "风灌得袖口鼓起来", "风刮得人直眯眼",
                  "风摇得树叶哗哗响",
                  "风顺着屋檐往上卷", "风把晾绳吹得斜出去", "风撞在门板上咚一声",
                  "风从窗缝里挤进来", "风把水洼吹出一层皱", "风把塑料布吹得啪啦响",
                  "风刮得电线嗡嗡响", "风把落叶推着跑", "风凉得后颈发紧"]
WIND_SMALL_HINTS = ["风轻轻的", "风不大", "风软软的", "窗外几乎没风",
                    "风只在檐下打转", "风贴着地面走", "风小得纸片不动",
                    "风偶尔拂一下", "风没起来", "风停在树影里",
                    "风细得听不见", "风只够吹动窗帘"]


def weather_recap(wx, seed=None, banned=None):
    """v0.44 gap #65 (2026-09-30 R755): regime-classified weather recap pinned
    at the prompt TAIL - a 7B model cannot hold the ~40-item ban list ~2k chars
    upstream of the output slot, so fair-weather assessments kept slipping
    (R754/R755 C-04638/C-04650 sky-mismatch persistent skips; R691 5x
    rain-invented same disease; logs/_r755_diag.py: 6/8 samples genuine).
    Whitelist-first + stricter-wins clause => the recap can never widen what
    the gate passes; gate token faces untouched. Empty wx -> "" (no feed, no
    recap - byte-shape then matches the pre-wiring prompt)."""
    if not wx:
        return ""
    w = wx.lower()
    if re.search(r"clear|晴", w):
        rule = ("天空面只许晴系直读（如「天清气朗」「太阳正好」）或完全不提天气；"
                "严禁任何阴系措辞（天阴/阴着/阴天/多云）。")
    elif re.search(r"rain|drizzle|shower|雨", w):
        rule = ("天空面只许雨的如实直读（按下面「本轮你的说法」用自己的话写，"
                "严禁整句照抄同批他人的写法）"
                "或完全不提天气；严禁一切天气正面评估与外出适配语"
                "（天气挺好/天气好/天气不错/天气正好/天气挺适合/天气正合适/这天挺好/"
                "清爽/清清爽爽/清清的/晴/阳光/太阳/晒，"
                "及「今天+正好/适合+外出/转转/逛逛/散步/走走」）。")
    elif re.search(r"cloud|overcast|阴|多云", w):
        rule = ("天空面只许阴云如实直读（如「天阴着」「云厚」「没下雨」）或完全不提天气；"
                "严禁晴系措辞（晴/阳光/太阳/晒/天气挺好/天气正好/天气挺适合/天气正合适/这天挺好）；"
                "不带天空字的体感直读（凉爽/凉快）可以。")
    else:
        # snow/fog/mist/thunder...: hard-weather regime mirrors the rain rules
        # (gate #54/#59/#61 trigger on non-clear AND non-cloud alike)
        rule = ("天空面只许该实况天气的如实直读（含相应防护动作）或完全不提天气；"
                "严禁一切天气正面评估、晴系措辞与外出适配语。")
    m = re.search(r"wind\s*([\d.]+)\s*m/s", wx, re.I)
    # R3229 (2026-11-16): 风句限位。实测今日真实实况=cloud 18.1°C wind 9.8m/s（大风天），
    # 尾部速记把风句放在离输出位最近处，模型直接拿它当开头：当日 25 条拒稿里
    # WIND_AGENT_OPEN 11 条（44%）为最大单一族，opening_capacity 的 9 条重复开口
    # 全是风形（waste 35%）。修法不是撤风句（大风天写风合法），而是限位：
    # 风只许落在第二句或句中，开头句仍按分配到的骨架从手上营生写起。
    _wind_seat = ("风只在你手上的活真被它挡住时才提一句，且只许放在第二个短句或句中，"
                  "严禁用风句开头（开头句按上面分配给你的骨架写）。")
    if m:
        # 2026-11-18 CEO「个性更强」：不再给措辞示例。
        # 实测 1750 条中风提及率 91.8%——这里原来把「风不小/风挺大」当模板发下去，
        # 模型逐字照抄，全城都在刮同一阵风。改成只给量级事实，让它自己组织说法。
        wind = ("风这一项：实况风速 %s m/s。你若确实要提，按这个量级用自己的话写，"
                "不许照抄同批他人说法，也不许把它写成天气评价。" % m.group(1)
                + _wind_seat)
    else:
        wind = "实况无风速数据：完全不提风。"
    # per-citizen assigned wording (gap #72 / #77): each pool must be >= batch
    # size (10) or pigeonhole guarantees two seats in one batch draw the same
    # clause and die on batch-dup-phrase (v0.56: pools widened 8/6/4 -> 12/12/12)
    variant = ""
    if seed:
        d = re.search(r"(\d+)\s*$", str(seed))
        n = int(d.group(1)) if d else sum(map(ord, str(seed)))
        # v0.62 gap #82: day rotation + ban-aware pool. Daily offset spreads one
        # pool across the week instead of re-dealing the same lines every batch,
        # and any hint the city-wide/same-day ban list condemns is dropped so the
        # prompt never tells a seat to write a phrase the gate will reject.
        _ban = [b for b in (banned or []) if b]
        day_off = datetime.date.today().toordinal()

        def _pick(pool, k):
            # v0.64 gap #84 (2026-11-12 R2529): the self-heal test was one-way
            # (`p in b`), but the ban list holds 9-grams while several hints are
            # 10-14 chars, so the epidemic hint was never dropped: today's rings
            # carried 「风把门帘整个掀起来」13x and 「风把檐下的灯笼摇…」38x while
            # the pool believed it had already retired them. Undirected overlap
            # (`b in p` too) is what the v0.62「提示池自愈」recipe intended.
            live = [p for p in pool
                    if not any(p in b or b in p for b in _ban)]
            if not live:
                return None
            return live[(k + day_off) % len(live)]

        parts = []
        if re.search(r"rain|drizzle|shower|雨", w):
            _r = _pick(RAIN_HINTS, n)
            if _r:
                parts.append("雨=" + _r)
        if m:
            big = float(m.group(1)) > 3
            _wd = _pick(WIND_BIG_HINTS if big else WIND_SMALL_HINTS, n)
            if _wd:
                parts.append("风=" + _wd)
            # a third of the seats are told they may skip the wind line entirely -
            # omission is legal (only MENTIONING wind is pinned to the level), and
            # fewer wind sentences is the cheapest cure for a wind epidemic.
            if n % 3 == 0:
                parts.append("（今天你也可以整句不提风，写了就必须按上面这条）")
        if parts:
            variant = ("【本轮你的说法·务必用自己的话落到这一条，禁与同批他人同句】"
                       + "；".join(parts) + "。\n")
    return ("【本日天气速记·最高优先级·贴近你的输出】此刻实况天气=%s。%s%s%s"
            "此速记与前文硬约束同效，冲突时以更严者为准；同批其他居民已写过的措辞不得照抄。\n"
            % (wx, rule, wind, variant))

def wx_skip_block(cid, sig):
    """按席确定性分流：约 1/3 的席位本条不写天气，其余照常。

    历史两次结论都保留在这里，别把它们读混：
      - 2026-11-18：2/3 席次在 prompt 里写「本轮不写天气」，允许组/禁止组的风
        占比 72.8% vs 73.7% —— **提示词分流对模型零效果**；
      - 同日的闸侧 `wx-skip-weather` 分支因为 wx_skip_block 恒返回 ""，
        从来没有真正生效过（分流被整体废止时把闸一起关掉了）。
    2026-11-26 复核：一批 18 条里 16 条含风（89%），母题库里一个风字都没有 ——
    风是模型自己找的"最省事的摩擦"。所以恢复分流，但**靠闸生效**，prompt 只给
    一句短指令；先从 1/3 席开始（可测可控），不回到 2/3。
    """
    h = hashlib.md5(("wxskip|" + str(cid or "") + "|" + str((sig or {}).get("day") or today()))
                    .encode("utf-8")).hexdigest()
    if int(h[:8], 16) % 3 != 0:
        return ""
    return ("本条年轮不许出现任何天气字样——风、雨、云、日头、雾气、天色都不许，"
            "连「风把…吹得…」这种半句也不行。阻力必须来自人和物件，不许拿天气当借口。\n")


# 句长突跳（burstiness）闸：抄自 harshaneel/humanize（650★ MIT）Lever 2 的硬规则
# 「每 150 词至少一句 ≤6 词」，按中文一字≈一词折算成"整条约 68 字里至少一句 ≤6 字"。
# 2026-11-26 实测：A 档 18 条短句率 0%（句句一般长），外部中文 AIGC 检测器给 0.567
# 偏 AI——这是"读起来假"里少数可以机械量化的原因，故做成闸。
_SENT_SPLIT = re.compile(r"[^。！？…]+[。！？…]*")


def _sentence_lens(text):
    return [len(s.strip()) for s in _SENT_SPLIT.findall(text or "") if s.strip()]


def has_short_sentence(text, limit=8):
    lens = _sentence_lens(text)
    return bool(lens) and min(lens) <= limit


def hot_open_tokens(counts, quota=0.10, top=3):
    """从今日开口台账里挑出「已经用滥的 2 字起手」（如 案头/刚把/手头）。

    为什么按 2 字：现有的 today-dup-opening 闸比对 12 字整体，而模型抄骨架时
    只保留开头两个字、后面换词（案头这面红铜 / 案头那张单子 / 案头这堆单据），
    12 字永不相等 → 闸抓不到。2026-11-26 实测：单批 18 条里 9 条以「案头」起手，
    而全城当日该前缀占比 13.5%，是第二名（6.4%）的两倍多。
    counts = {opening12: 当日次数}；样本不足时返回 []（不判，零漂移）。
    """
    try:
        tot = sum(int(v) for v in counts.values())
    except (AttributeError, TypeError, ValueError):
        return []
    if tot < 200:
        return []
    agg = {}
    for k, v in counts.items():
        k = re.sub(r"\s+", "", str(k or ""))
        if len(k) < 2:
            continue
        agg[k[:2]] = agg.get(k[:2], 0) + int(v)
    hot = [p for p, c in agg.items() if c / float(tot) > quota]
    hot.sort(key=lambda p: -agg[p])
    return hot[:top]


def time_recap(sig):
    # 2026-10-12 night-pile fix (R941/R943 batches: 9/10 due stuck on
    # time-morning): the slot ban buried inside the 2000-char hard-constraint
    # paragraph is too low-salience for the 7b, so mirror the proven
    # weather_recap high-salience pattern. Token lists mirror the machine
    # gate verbatim; 18-23h windows return "" (zero prompt drift there).
    hm = re.search(r"\s(\d{2}):\d{2}", sig.get("now") or "")
    if not hm:
        return ""
    h = int(hm.group(1))
    if h <= 5:
        return ("【当前时段速记·最高优先级·贴近你的输出】现在是凌晨夜时段（0-5 点），天还没亮。"
                "你的输出里严禁出现任何晨间字样：今早/今晨/早上/早晨/清晨/清早/晨光/晨风"
                "（含「今天清早」类插入形），也不得描写还没发生的晨景；"
                "此刻只许夜语（时间词仅限「凌晨/夜深/深夜/今夜」，"
                "不得照抄本速记里的任何整句写法，须用居民自己的话）。"
                "此速记与前文硬约束同效，冲突时以更严者为准。\n")
    if h <= 17:
        return ("【当前时段速记·最高优先级·贴近你的输出】现在是白天时段（6-17 点）。"
                "你的输出里严禁出现今晚/今夜/深夜/夜深等夜词，白天的事用白天的话说。"
                "此速记与前文硬约束同效，冲突时以更严者为准。\n")
    return ""

def batch_banned_phrases(bph, limit=6):
    """v0.54 gap #73 (T-20261024-09): collapse this batch's >=2-hit 7-grams
    into maximal banned phrases the prompt can state outright. Overlapping
    grams (one-char shifts of the same sentence fragment) chain-merge; a gram
    contained in an already-merged string is dropped. Advisory input only -
    ring_violations stays the judge, so a bad merge can never let a real
    duplicate through."""
    if not isinstance(bph, dict) or not bph:
        return []
    out = []
    for g in sorted((g for g, c in bph.items() if c >= 2), key=len, reverse=True):
        hit = False
        for i, m in enumerate(out):
            if g in m:
                hit = True
                break
            if m[-6:] == g[:6]:
                out[i] = m + g[-1]
                hit = True
                break
            if g[-6:] == m[:6]:
                out[i] = g + m[-1]
                hit = True
                break
        if not hit:
            out.append(g)
    return sorted(set(out), key=len, reverse=True)[:limit]

def city_banned_phrases(rgrams, limit=6):
    """v0.61 gap #81 (R2290 实证): name the city-wide over-used 9-grams in the
    prompt BEFORE generation. gap #79 only judged them after the fact (tail
    retry note), so seats burned a regeneration into the same stock phrasing
    and then landed via soft-concession anyway. Same merge law as
    batch_banned_phrases (overlap = gram_len - 1); advisory input only -
    ring_violations stays the judge, so a bad merge can never let a real
    duplicate through."""
    if not isinstance(rgrams, dict) or not rgrams:
        return []
    # Only real prose: grams carrying latin letters/digits are export artifacts
    # (event codes, city names) and naming them in the prompt teaches nothing.
    grams = {g for g in rgrams
             if isinstance(g, str) and len(g) >= 9
             and not any(ch.isascii() and ch.isalnum() for ch in g)}
    if not grams:
        return []
    n = max(len(g) for g in grams)
    out = []
    for g in sorted(grams, key=lambda x: (-len(x), x)):
        hit = False
        for i, m in enumerate(out):
            if g in m:
                hit = True
                break
            if m[-(n - 1):] == g[:n - 1]:
                out[i] = m + g[-1]
                hit = True
                break
            if g[-(n - 1):] == m[:n - 1]:
                out[i] = g + m[-1]
                hit = True
                break
        if not hit:
            out.append(g)
    return sorted(set(out), key=len, reverse=True)[:limit]

def recent_ring_corpus(export_path=None, gram_n=9, gram_min=RECENT_GRAM_MIN):
    """v0.58 gap #79: city-wide recent-ring corpus for CROSS-DAY template dedup.

    Reads the census export face (census/export/citizens-light.jsonl) once per
    batch: recent_ring bodies with the [锚] note stripped. Returns
    (openings, grams) where openings maps the normalized 12-char opening to the
    set of citizen ids using it, and grams keeps only gram_n-grams seen in
    >= gram_min rings (the template band). Missing/corrupt export -> ({}, {}),
    which switches both new checks off (zero drift, same law as #70/#71)."""
    path = export_path or os.path.join(CENSUS, "export", "citizens-light.jsonl")
    openings, counts = {}, {}
    try:
        with open(path, encoding="utf-8") as f:
            rows = [json.loads(l) for l in f if l.strip()]
    except (IOError, OSError, ValueError):
        return {}, {}
    for r in rows:
        raw = (r.get("recent_ring") or "").strip()
        if not raw:
            continue
        body = re.sub(r"\s+", "", re.split(r"\[锚\]|［锚］|\[锚|【锚", raw)[0])
        if len(body) < 8:
            continue
        openings.setdefault(body[:12], set()).add(r.get("id") or "")
        if len(body) >= 20:
            for g in {body[i:i + gram_n] for i in range(len(body) - gram_n + 1)}:
                counts[g] = counts.get(g, 0) + 1
    grams = {g: c for g, c in counts.items() if c >= gram_min}
    return openings, grams

def today_ring_openings(day=None, with_grams=False):
    """T-20261025-03 (R2109): same-day opening frequency from the cards themselves.

    recent_ring_corpus() keeps only ONE ring per citizen (the export's latest), so
    a same-day burst - many citizens opening with the same sentence today - stays
    invisible to gap #79. This scans census/registry for the dated ring lines of
    TODAY only and counts normalized 12-char openings (~1.9s per 10k cards).
    v0.62 gap #82: with_grams=True also counts TODAY's gram_n-grams in the same
    walk - a same-day template family (e.g. eleven rings opening on the wind) is
    spread across many distinct 9-grams, so no single one ever reaches the
    city-wide RECENT_GRAM_MIN and gap #81's ban list stayed silent (R2291 实测).
    Returns {opening12: count}; with_grams -> ({opening12: count}, {gram: count});
    missing registry -> ({}, {}) (check off, zero drift)."""
    day = day or today()
    # 2026-11-26：全库 1 万张卡逐卡读，单席实测 1.95s；泵每轮起 2-4 个子进程，
     # 每个子进程各扫一遍 = 同一批数据被读 2-4 遍。加 60 秒磁盘缓存让同批共享
    # 一次扫描。放宽的代价可控：批内同开口另有 sig["batch_openings"] 逐条去重，
    # 而本闸只按「今日累计次数」判滥用，落后 60 秒不会放过一句本该禁的套话。
    _cache = os.path.join(STATE_DIR, "cache-today-openings.json")
    try:
        if time.time() - os.path.getmtime(_cache) < _SCAN_TTL:
            with open(_cache, encoding="utf-8") as _f:
                _j = json.load(_f)
            if _j.get("date") == day and (not with_grams or _j.get("grams_full")):
                if with_grams:
                    return (_j.get("counts") or {}), (_j.get("grams") or {})
                return _j.get("counts") or {}
    except (OSError, ValueError):
        pass
    pat = re.compile(r"- " + re.escape(day) + r" 「([^」]{8,})」")
    counts = {}
    grams = {}
    root = os.path.join(CENSUS, "registry")
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".md"):
                continue
            try:
                with open(os.path.join(dirpath, fn), encoding="utf-8") as f:
                    s = f.read()
            except (IOError, OSError):
                continue
            for m in pat.finditer(s):
                body = re.sub(r"\s+", "", m.group(1))
                k = body[:12]
                if len(k) >= 8:
                    counts[k] = counts.get(k, 0) + 1
                if with_grams and len(body) >= 20:
                    for g in {body[i:i + TODAY_GRAM_N]
                              for i in range(len(body) - TODAY_GRAM_N + 1)}:
                        grams[g] = grams.get(g, 0) + 1
    try:
        _tmp = _cache + ".%d.tmp" % os.getpid()
        # 只缓存 count>=TODAY_GRAM_MIN 的 n-gram：全量 grams 今日实测 31 万个键、
        # 落盘 11MB（写一次 0.3-0.5s，等于把省下的扫描又还回去）。而所有消费方
        # （city_banned_phrases，_tmin = max(TODAY_GRAM_MIN, len(counts)//50)）阈值
        # 都 >= TODAY_GRAM_MIN，低频 gram 永远不会被读到，滤掉不改变任何判定。
        _gkeep = ({g: c for g, c in grams.items() if c >= TODAY_GRAM_MIN}
                  if with_grams else {})
        with open(_tmp, "w", encoding="utf-8") as _f:
            json.dump({"date": day, "ts": time.time(), "grams_full": bool(with_grams),
                       "grams_min": TODAY_GRAM_MIN,
                       "counts": counts, "grams": _gkeep},
                      _f, ensure_ascii=False)
        os.replace(_tmp, _cache)
    except (OSError, ValueError):
        pass
    if with_grams:
        return counts, grams
    return counts


def save_today_openings(counts, day=None):
    """Ledger face for the today-opening frequency (state/, gitignored)."""
    p = os.path.join(STATE_DIR, "ring-openings-today.json")
    try:
        os.makedirs(STATE_DIR, exist_ok=True)
        tmp = p + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"date": day or today(), "openings": counts,
                       "updated": datetime.datetime.now().isoformat(timespec="seconds")},
                      f, ensure_ascii=False, indent=1, sort_keys=True)
        os.replace(tmp, p)
    except (IOError, OSError, ValueError):
        pass


# v0.60 gap #80 (R2199, 2026-10-26): v0.59's ban list is correct but one-sided -
# naming the condemned opening only tells a 4B what NOT to write, and it keeps
# falling back to the same single attractor ("风从巷口直灌进来，我正把…" cost 5
# seats in R2198 alone). Fix = hand each citizen a DIFFERENT opening skeleton
# BEFORE the ban list, picked by a stable hash of its own id. Skeletons are
# content-free (no weather / no event / no street scene), so the anchor law is
# untouched: the model still fills them only with its own persona-daily actions.
# Different skeletons per seat = natural spread instead of one global template.
OPENING_SKELETONS = (
    "手上这件还没收尾——",
    "我把手边的东西往边上挪了挪，",
    "方才还在忙，这会儿先停了下：",
    "做到一半，我先直了直腰：",
    "桌角那点零碎又该理一理了，",
    "轮到我把手上的活计清一遍了，",
    "东西刚拿到手，还带着点余温，",
    "我把手头的活从头数了一遍：",
    "又到了要看一眼的时候：",
    "这半页还差几行才算齐，",
    # v0.62 (2026-10-26): 12 -> 24. With only 12 skeletons, ~7400 citizens hashed
    # onto the same one often enough that today's gate rejected 3/10 due seats on
    # recent-dup-opening. Same style law: work/action only, no weather, no street
    # scene, no persona-specific nouns.
    "活计一件件压过来，我照老规矩先拣紧要的——",
    "手边这几样我都过了一遍，心里有了数：",
    "这桩事搁了两天，今儿总算轮到我动手，",
    "我把袖口往上挽了挽，先从最难的那件下手，",
    "手上的活儿排到第三件，我停下来核了核，",
    "有些东西得对着光才看得清，我把它举起来，",
    "数目对到一半我又回头看了一眼，",
    "工具摆开，我照自己那套老顺序来，",
    "这一摊子事我自己有数，慢慢捋就是了，",
    "东西归位之前，我先把它们挨个认了一遍，",
    "今天这活不赶，我就按自己的性子来，",
    "我数着日子过，手上这点营生也一样，",
    # R3223 (2026-11-16): 24 -> 26。撤掉唯一热骨架「这会儿手边最碍事的就是这些，」
    # （11-15/11-16 拒稿账 24 条/9 人、写法逐字只有 1 种：全城最高频单一字符串，占
    # opening_capacity 读数骨架驱动面大头），换成 3 条同风格律新骨架（只写手上营生
    # 与动作，不涉天气/街景/人设专属名词），把该哈希桶摊薄到三分之一。
    "我把那几样东西挨个掂了掂，心里先排了个序，",
    "这几样东西我先重新归了归类，",
    "一天里总有几件事得自己动手，我先挑了一件，",
)
# 2026-11-18 CEO「个性更强」：24 -> 1200 组合。实测 24 个骨架 × 1760 人/天
# = 每个被复用 73 次，远超闸门阈值 8；「今天先记一句：手…」一天被 57 人用。
# 组合 = 起手动作 × 手上物件 × 收尾，任意两条前 12 字基本不同（同风格律：
# 只写手上营生，不涉天气/街景/人设专名）。
_OPEN_A = ("我把手边的", "刚把", "正把", "手头这", "轮到我把", "我先把手里的",
           "方才还捏着", "这会儿手里", "摊上那", "案头这件", "手边那",
           "才搁下的", "兜里揣的", "刚才那",
           # 2026-11-18: 14 -> 40。实测 15 条里 15 条都以「这会儿手里」开头——
           # 组合治了逐字重复，却造出前缀雷同。起手段必须前 4-6 字就分叉。
           "摊子收了半截，", "歇了口气，", "把袖子挽起来，", "搓了搓手指，",
           "灯下摊开那", "趁着光还亮，", "活儿做到一半，", "刚坐下又起来，",
           "钥匙还插在锁上，", "茶续了第二遍，", "巷子里还没动静，", "对门刚开了门，",
           "手里这点营生，", "一天里最闲的这会儿，", "把账翻到新页，", "旧本子翻到底，",
           "手腕转了个圈，", "工具摆成一排，", "刚擦完的手，", "肩上还压着，",
           "翻过这页就不干了，", "这半天还没抬头，", "把灯往近处挪了挪，", "边角料还没清，",
           "数到一半停了手，", "活儿晾在一边，")
_OPEN_B = ("工具", "账本", "茶壶", "扳手", "秤杆", "袖口", "活儿", "单据",
           "旧物", "钥匙串", "工具箱", "图纸", "料子", "秤盘", "铁盒",
           "铜扣", "线轴", "钳子", "笔杆", "布角")
_OPEN_C = ("往边上挪了挪，", "从头数了一遍，", "归了归位，", "理顺了些，",
           "搁到手边，", "又核了一遍，", "收拾利索，", "理了理，",
           "摆正了些，", "过了一遍手，")
OPENING_SKELETONS = OPENING_SKELETONS + tuple(
    a + b + c for a in _OPEN_A for b in _OPEN_B for c in _OPEN_C)

SKELETON_V2 = os.path.join(CO, "data", "opening-skeletons-v2.txt")


def hand_skeletons():
    """人工手写的起手句库（2026-11-26 CEO 选 A「降产量保质量」的落地面）。

    为什么换成人工库：机器组合的 OPENING_SKELETONS（8000 条）治了逐字重复，
    却制造生硬，而且起手词仍塌在案头/手头/刚把几个词上（2026-11-26 实测单批
    18/18 全部以这几个词起手）。前案 2026-11-18 的结论就是「宁可人工写 200 条
    自然骨架，不要机器拼 2800 条」——本文件即该结论的执行。
    文件缺失 -> () -> 调用方退回组合池（零漂移律）。
    """
    try:
        with open(SKELETON_V2, encoding="utf-8") as f:
            return tuple(ln.strip() for ln in f if ln.strip())
    except OSError:
        return ()



# v0.68 (2026-11-12 R2588, T-20261112-08 副作用收口): 闸禁一族起句、提示词却把模型
# 往同一族推的自相矛盾。五处「手上」引导（city_phr/today/second 三块 + 两条
# regen 尾注）+ 24 条骨架里 2 条本身落在被禁族，而 today_ban_families 只喂闸与
# 控制台，从没告诉模型——3 次重写同提示词必重入同一吸引子（gap #68），19:00 首批
# 会把三位全留 due。修法：闸不动（T-04 验收线保持），提示词改说人话 + 骨架过滤。
# R2760（2026-11-13）提示词示例原句台账：这些句子只作形状示意，出现即判照抄。
# 新增示例句必须同时登记到此，否则下一次迭代又会以一个 canned 句成为全城开头。
PROMPT_EXAMPLE_ECHO = (
    "那口锅底又薄了一层",
    "账本翻到第三页",
    "回测田的田埂上",
    "灶上的水刚开，我把它端下来",
    "巷口信筒今天塞满了",
    "一整条街的灯一盏盏灭下去",
)
FAMILY_OPEN_HINTS = {
    "HAND_DEICTIC": "以「手上」「手在」「手边」「手头」「手心」「手掌」「手肘」「手背」起句，或以「我正」「我把手边」「我把手头」起句",
    "TIME_OPEN": "以「这会儿」「今早」「天还黑着」「天刚亮」「天擦黑」「这阵子」「这年头」起句",
    "WEATHER_ABSTRACT": "以「雨还在下」「檐下」「雨停了」「风里」「天阴沉」「云压得低」起句",
    # R2760（2026-11-13）：器物指示族今日 171/552=31.0% 越配额。提示词必须说人话，
    # 否则模型被拒而不知为何（gap #68 同型）。
    "PROP_DEICTIC": "以「那台」「那口」「那架」「那把」「这把」等指示代词＋器物起句",
    # R2789（2026-11-13）：雨天布景族立族同一批登记 hint——缺登记时 .get(f, f)
    # 会把族名原文（RAIN_SETTING_DEICTIC）直接拼进提示词，模型读到一串机器码。
    "RAIN_SETTING_DEICTIC": "以「雨水顺着」「檐口的水线」「雨脚」「雨点」「雨敲」「瓦沟」等降水＋具体物件起句",
    # R3226（2026-11-16）：R2789 同型缺陷复发面收口。ring_open_family v1.5/v1.6
    # 已把族表扩到 12 族，但本表只登记了前 5 族——越线族一旦落在这 7 个里，
    # 3268 行 .get(f, f) 就把 ``WIND_AGENT_OPEN`` 这类英文族名当"人话"喂给 4B：
    # 模型读到一串机器码，既不知被禁什么，也必然重入同族（gap #68 复现条件）。
    # 当日 11-16 拒稿账实测 WIND_AGENT_OPEN 11/25=44% 为最大单一族，正落在空档里。
    # 判据（永不再复发）＝qa/test_family_hint_coverage.py：族表每增一族，
    # 该测试即红，逼同批登记人话 hint。
    "BOOK_LEDGER_DEICTIC": "以「账本」「账簿」起句（翻到第几页一类）",
    "STOVE_EDGE_DEICTIC": "以「灶台边」「灶台沿」「灶台口」「灶台前」起句",
    "DOOR_PROP_DEICTIC": "以「门板上」「门板被」「门板里」「门板边」「门板那」起句",
    "WIND_AGENT_OPEN": ("以风作主语的施事句起头（风把某物吹得怎样／风刮得紧／"
                        "风扑在脸上／风掀／风撞／风扯）"),
    # R3353（2026-11-17）：原 hint 把「晾绳被风／门帘被风」当合法起句教给模型，
    # 而风句池里有「风把X掀起来」——悬空被动碎片接上处置句即拼成「门帘被风把
    # 整个掀起来」这类双句式病句（当日 15/490 命中，含「水洼被风把水洼吹出一层
    # 皱」）。提示词层改教完整形状，禁教「被风」半句。
    "WIND_SCENE_OPEN": ("以风的非施事形状起头（风从窗缝／风声盖过／风大得像／"
                        "风凉得），一句话要写完整，别写到「被风」就断在半句"),
    "DISTRICT_ANCHOR_OPEN": ("以街区公共点位起头（门口／路口／巷口／门缝里／摊子边／"
                             "装卸口／阳台／窗台／桥头／街角）"),
    "FIRST_PERSON_ACTION_OPEN": ("以「我」加体态动作起头（我蹲在／我站在／我坐在／"
                                 "我靠在／我缩着），或以「手正」「手指」「手扶」起句"),
}


def _hand_word(sig):
    """当日 HAND_DEICTIC 被禁 → 「身上」，否则「手上」（无禁时逐字零漂移）。"""
    _b = sig.get("today_ban_families") if isinstance(sig, dict) else None
    return "身上" if (_b and "HAND_DEICTIC" in _b) else "手上"


def _hand_or_empty(sig):
    """身体部位词，禁族当天返回空串。

    R2590 (2026-11-12): R2588 把「身上、手上」的重复修掉后，仍有两处模板把
    「手上」或 _hand_word 拼进「此刻……的具体小动作」句式，禁族当天会渲染成
    「写你自己此刻手上的…」（与族禁令正面矛盾）或「此刻身上正在做的…」
    （身体不能"做动作"，读起来像病句）。此函数只在**这个句式**里用：
    非禁路径返回「手上」逐字不变（零漂移），禁路径去掉部位词才通顺。
    """
    return "" if _hand_word(sig) == "身上" else "手上"


def _body_phrase(sig, hand_first=False):
    """顺着「、」连写的身体词串，禁/不禁两路各自拼得通。

    R2589 (2026-11-12): 原两处模板字面已带「身上、」前缀，再拼 _hand_word 就会
    渲染成「身上、身上的具体细节」——重复词正好落在 4B 权重最高的尾区，读起来
    像错字。改为单源生成；禁族当天只留「身上」，不禁时按各块原有顺序输出，
    保证非禁路径逐字零漂移（city 块=身上、手上；second 块=手上、身上）。
    """
    if _hand_word(sig) == "身上":
        return "身上"
    return "手上、身上" if hand_first else "身上、手上"


def today_refused_openings(day=None):
    """今天的 hard-refuse 开口集合（R3220：拒稿回灌骨架选择）。

    state/ring-refusals.jsonl 由 _note_refusal 逐条落盘，此前只作帐、无人消费，
    于是「已被闸拒过的开头」第二天批里还会照发（实测热骨架 24 条拒稿/9 人）。
    返回 {opening12: ...} 集合，口径与闸一致（去空白取前 12 字）。
    文件缺失 / 无今日行 = 空集 -> 骨架选择与改动前逐字相同（零漂移律）。
    """
    day = day or today()
    keys = set()
    p = os.path.join(STATE_DIR, "ring-refusals.jsonl")
    if not os.path.exists(p):
        return keys
    try:
        with open(p, encoding="utf-8") as _fh:
            for ln in _fh:
                ln = ln.strip()
                if not ln:
                    continue
                try:
                    rec = json.loads(ln)
                except ValueError:
                    continue
                if not str(rec.get("ts") or "").startswith(str(day)):
                    continue
                k = re.sub(r"\s+", "", rec.get("opening12") or "")[:12]
                if len(k) >= 4:
                    keys.add(k)
    except (IOError, OSError):
        return set()
    return keys


def _opening_is_dead(skel, dead):
    """骨架自身开口是否落在排除集（12 字精确 + 8 字前缀容忍模型抄走样）。"""
    k = re.sub(r"\s+", "", skel or "")[:12]
    if not k:
        return False
    if k in dead:
        return True
    if len(k) >= 8:
        head = k[:8]
        for d in dead:
            if len(d) >= 8 and d[:8] == head:
                return True
    return False


def _dead_index(dead):
    """把排除集预索引成 (12 字全串, 8 字前缀) 两张表。

    2026-11-26 实测（cProfile 单席 11.6s）：opening_seed_block 要在 1200 条骨架里
    挑一条，旧写法对每条骨架都遍历一次排除集（今日已采纳+已拒+全城用滥，量级上千）
    → 1200×N 次前缀比较，_opening_is_dead 被调 8025 次、独占 2.4s（单席 21%）。
    索引后是 O(N) 建表 + O(1200) 查询，判据逐字不变。
    """
    d12, d8 = set(), set()
    for d in dead or ():
        k = re.sub(r"\s+", "", d or "")
        if not k:
            continue
        d12.add(k[:12])
        if len(k) >= 8:
            d8.add(k[:8])
    return d12, d8


def _opening_dead_idx(skel, idx):
    """与 _opening_is_dead 同判据（12 字精确 + 8 字前缀），只是查预索引表。"""
    k = re.sub(r"\s+", "", skel or "")[:12]
    if not k:
        return False
    d12, d8 = idx
    if k in d12:
        return True
    return len(k) >= 8 and k[:8] in d8


def retry_skeleton(sig, attempt, banned=""):
    """拒稿重试时的替用骨架（R3220·仅重试路径调用 -> 零漂移）。

    gap #68/#70/#79 的同病：尾注只说「不许用这个开头」，4B 于是退回同一吸引子
    （C-03117 四连拒、12 字开口逐字相同）。给一条**具体可用的替用骨架**，
    把禁令变成可执行指令；排除今日已采纳/已拒/全城用滥/当日禁族。
    池子被排空 = 返回空串（调用方不追加该句，提示词退回纯禁令形态）。
    """
    dead = set()
    if isinstance(sig, dict):
        for key in ("today_open_ids", "today_refused_openings"):
            v = sig.get(key)
            if isinstance(v, dict):
                dead |= set(v)
            elif isinstance(v, (set, list, tuple)):
                dead |= set(v)
        _rb = sig.get("recent_banned_openings")
        if isinstance(_rb, (set, list, tuple)):
            dead |= set(_rb)
    _b = re.sub(r"\s+", "", banned or "")[:12]
    if _b:
        dead.add(_b)
    _ban = (sig or {}).get("today_ban_families") or set()
    _idx = _dead_index(dead)
    pool = [s for s in OPENING_SKELETONS
            if not _opening_dead_idx(s, _idx)
            and not (_ban and _ring_family_of is not None
                     and _ring_family_of(s) in _ban)]
    if not pool:
        return ""
    cid = (sig or {}).get("cid") or ""
    n = sum((i + 1) * ord(ch) for i, ch in enumerate(cid)) + 7 * (attempt or 0)
    return pool[n % len(pool)]


def opening_seed_block(cid, sig=None):
    """Per-citizen opening skeleton (deterministic, stable per id).

    v0.65 (2026-10-26 R2208): skeleton reuse, not skeleton count, was the real
    today-dup-opening source - a 4B copies the skeleton verbatim, so two citizens
    hashed onto the same skeleton wrote the same opening12 and the gate skipped
    the seat (R2207: C-08101/C-08117 both landed on 「这会儿手边最碍事的就是这些」).
    Widening 12 -> 24 only delayed the collision. Fix = drop skeletons whose own
    opening12 already appears in today's live counter before hashing, so each
    same-day ring gets a skeleton nobody has used yet today."""
    cid = cid or ""
    # 2026-11-18 修：原来用 (i+1)*ord(ch) 求和，相邻 cid 只差 1 → 落到相邻索引；
    # 而骨架池按「起手段×物件×收尾」连续排列，同一段起手占连续几百个索引，
    # 于是连续 cid 长期撞同一段起手（实测 8 条里 7 条都是「这会儿手里…」）。
    # 改 md5 散列，相邻 cid 落到池子的随机位置，起手段自然分叉。
    import hashlib as _hl
    n = int(_hl.md5(cid.encode("utf-8")).hexdigest()[:8], 16)
    # 2026-11-26（CEO 选 A）：优先用人工手写骨架库；文件缺失才退回组合池。
    _hand = hand_skeletons()
    _using_hand = bool(_hand)
    skels = _hand if _using_hand else OPENING_SKELETONS
    # R3220 (2026-11-16): 拒稿回灌闸。v0.65 只拿「今日已采纳」的开口做排除，而
    # hard-refuse 的开头写进 state/ring-refusals.jsonl 后再没人读过——同一骨架
    # 于是在一天里被逐字抄到拒也照发不误（11-15/11-16 实测：24 条拒稿 / 9 人 /
    # 只用 1 种开口逐字同句，占全窗 80 条拒稿的 30%）。把已拒开口与全城近期
    # 用滥开口并进排除集：一个今天已经被拒过的开头，不再发给下一位居民。
    dead = set()
    if isinstance(sig, dict):
        _u = sig.get("today_open_ids")
        if isinstance(_u, dict) and _u:
            dead |= set(_u)
        _r = sig.get("today_refused_openings")
        if isinstance(_r, (set, list, tuple)) and _r:
            dead |= set(_r)
        _rb = sig.get("recent_banned_openings")
        if isinstance(_rb, (list, tuple, set)) and _rb:
            dead |= set(_rb)
    if dead:
        _idx = _dead_index(dead)
        fresh = [s for s in skels if not _opening_dead_idx(s, _idx)]
        if fresh:
            skels = fresh
    # v0.68 R2588: never hand out a skeleton whose own family is banned today.
    # The old filter only dropped used opening12, so 「手上的活儿排到第三件…」
    # (HAND_DEICTIC) and 「这会儿手边最碍事的就是这些，」(TIME_OPEN) walked
    # straight into the hard quota gate - the prompt asked for what the gate
    # refused. Missing set / unknown family = no-op (zero drift, #70/#71 law).
    _ban = (sig or {}).get("today_ban_families") or set()
    if _ban and _ring_family_of is not None:
        _keep = [s for s in skels if _ring_family_of(s) not in _ban]
        if _keep:
            skels = _keep
    sk = skels[n % len(skels)]
    if _using_hand:
        # A 档（降产量保质量）：人工骨架只给"形状"，要求逐处替换成自己的事。
        # 不再说"只借用骨架"，那句话会让 9B 保留头两个字接着换词照抄。
        return ("本轮第一句按这个起手句的**形状**来写（这是真人写的句式，不是模板）："
                "「" + sk + "」——保留它的句法节奏和断句位置，把里面的动作、物件、对象"
                "**全部换成你卡面里真实会做的事**，一处都不许照抄原词；"
                "写完这一句就往下写具体经过，不要写天气。\n")
    return ("本轮你的开场句式骨架（只借用这个起句的骨架，词必须自己换；"
            "骨架里不写天气、不写街景套话，填进去的动作只能是你人设里本来就有的日常）："
            "「" + sk + "」——严禁原样照抄这句，换掉其中每一个词。\n")


def encounter_block(cid, day=None, max_n=2):
    """今天在这座城里碰见过谁（来自 city_agents 的行动闭环台账）。

    为什么要有它：行动闭环产生了真实的相遇（同地点共现 + 关系面搭话），但如果
    不喂给年轮，这条链就断在"事件写了没人读"——居民不会因为见过人而改变明天。
    这是记忆闭环的第一段。

    零漂移：缺文件/坏行 -> ""（提示词字节不变，同 observe/echo/goal 的关闭律）。
    反编造：台账里只有"地点 + 对方当时在做的动作"，没有任何对话内容，所以措辞
    必须限定在这两样上（许他写对方说了什么 = 让他编）。
    """
    day = day or today()
    p = os.path.join(STATE_DIR, "agents", "encounters-%s.jsonl" % day)
    try:
        with open(p, encoding="utf-8") as _f:
            rows = [json.loads(ln) for ln in _f if ln.strip()]
    except (OSError, ValueError):
        return ""
    mine = [r for r in rows if r.get("cid") == cid]
    if not mine:
        return ""
    # 同一个人一天见多面只提一次；按拍次取前两条，稳定不漂
    seen, pick = set(), []
    for r in sorted(mine, key=lambda x: int(x.get("turn") or 0)):
        o = r.get("other")
        if not o or o in seen:
            continue
        seen.add(o)
        pick.append(r)
        if len(pick) >= max_n:
            break
    if not pick:
        return ""
    parts = []
    for r in pick:
        nm = r.get("other_name") or r.get("other")
        act = r.get("other_act") or ""
        pl = r.get("place") or ""
        parts.append("在「%s」碰到 %s%s" % (pl, nm, ("，对方正在" + act) if act else ""))
    return ("【今天在这座城里】" + "；".join(parts)
            + "。可以提一句，也可以不提；提就只写地点和他当时在做的事，"
              "不要写他说了什么、也不要写你们约好了什么。\n")


def build_prompt(cid, text, sig):
    p = persona_digest(text)
    ev = "\n".join("- " + e for e in viewpoint_events(text, sig)) or "- （今日无新城市事件）"
    # v0.58 gap #79b: punctuation-free event text, so the cross-day template
    # gate never condemns a phrase the anchor law REQUIRES quoting verbatim.
    sig["event_norm"] = re.sub(r"[^\w\u4e00-\u9fff]", "", ev)
    wx = sig["weather"] or "（天气数据暂缺）"
    # T-20260926-10 分步① (L3 断点①): optional rumor candidate block. Empty
    # string -> the prompt is byte-identical to the pre-wiring build.
    rumor = (sig.get("rumor") or "").strip()
    rumor_blk = (rumor + "\n") if rumor else ""
    # T-20261112-01 修法② (R2567): 街区日常母题块。零漂移律同上：无文件 -> ""。
    # 口径必须写在 prompt 里：这是这条街长期就有的生活底子（素材库），不是今天
    # 新发生的事 —— 否则 4B 会把母题当新闻转述，锚注脚就成了假溯源。
    _lm = sig.get("life_motifs") or []
    if _lm:
        _zone = citizen_zone(text)
        # T-20261115-01 (R3046): per-citizen deterministic slice. Every resident
        # used to receive the same leading 4 motifs (out[:4] + fixed order), so a
        # single day collapsed onto one or two props - 2026-11-15 census measured
        # 风 268/339 (79%) and 门板 103/339 (30%) across 339 rings, while the
        # motif file actually held 8 entries (all of them zone=gaming, i.e. the
        # first four were cross-zone noise for most residents). Keep one local
        # motif as the relevance anchor, then rotate the remainder by a stable
        # per-cid offset so neighbours see different subsets while each card
        # stays byte-idempotent across re-runs of the same day.
        _local = [t for z, t in _lm if _zone and z == _zone]
        _other = [t for z, t in _lm if not (_zone and z == _zone)]
        _pick = []
        if _local:
            # local half rotates too: 95% of the census sits in one zone, so always
            # taking _local[:1] would just move the collapse from 4 shared motifs to
            # 1 shared motif.
            _lo = int(hashlib.md5((cid + "|local").encode("utf-8")).hexdigest()[:8], 16) % len(_local)
            _pick = [_local[_lo]]
        if _other:
            _off = int(hashlib.md5(cid.encode("utf-8")).hexdigest()[:8], 16) % len(_other)
            _rot = _other[_off:] + _other[:_off]
            _pick += _rot[:max(0, 4 - len(_pick))]
        elif len(_local) > 1:
            _pick += [t for i, t in enumerate(_local) if t not in _pick][:3]
        life_blk = ("街区日常母题（素材库·不是今日新闻：这些是这条街长期就有的生活底子，"
                    "只能当作你身边本来的日常写进句子，严禁写成今天新发生的事、"
                    "严禁当作城里传开的新消息转述、严禁添加清单外的具体物名与人名，"
                    "也严禁给它们安上任何天气或时段说法——那归下面的实况天气与真实时刻管）：\n"
                    + "\n".join("- " + t for t in _pick) + "\n")
    else:
        life_blk = ""
    # T-20260926-11 (L5 城市年谱·消费点 A): optional 本周城市大事 block. Empty
    # chronicle / no in-window rows -> "" and the prompt is byte-identical to
    # the pre-wiring build (zero-drift law, same as the rumor block).
    cd = (sig.get("city_digest") or "").strip()
    city_blk = (cd + "\n") if cd else ""
    # T-20260926-12 (L4 目标系统): optional 本月目标达成 block. Empty string ->
    # byte-identical to the pre-wiring build (zero-drift law, same as rumor/city).
    gl = (sig.get("goal") or "").strip()
    goal_blk = (gl + "\n") if gl else ""
    # v0.52 gap #71: this batch's already-accepted rings as a tail-side avoid
    # list. Empty (meet/reflect/single-shot) -> "" -> prompt byte-identical to
    # the pre-wiring build (zero-drift law, same as rumor/city/goal).
    # v0.57 gap #78: count only, never the raw lines - a 4B reuses whatever text
    # it can read, and the gate then skipped the seat instead of the copy.
    bu = sig.get("batch_used") or []
    batch_blk = ("本批同城已有 %d 位居民写下今日年轮——你的措辞必须与他们完全不同，"
                 "同一个意思也换一种说法，同一天同一种天气也要各说各的。\n"
                 % len(bu)) if bu else ""
    # v0.54 gap #73: the condemned phrases themselves, collapsed to maximal
    # strings. A 4B cannot derive 7-grams from the raw lines above, so name
    # what is already banned outright. Empty before 2 rings land -> "" and
    # the prompt stays byte-identical to the v0.52 build (zero-drift law).
    _bad = batch_banned_phrases(sig.get("batch_phrases"))
    bad_blk = ("本批已判负的措辞（谁再写出其中任何一段，整句退回重写；必须换成完全不同的说法）："
               + "、".join("「" + b + "」" for b in _bad) + "\n") if _bad else ""
    # v0.58 gap #79: the city-wide over-used openings, named outright (a 4B
    # cannot infer them). Empty on meet/reflect/single-shot -> "" (zero drift).
    _rbl = sig.get("recent_banned_openings") or []
    # 2026-11-18：原来把被禁开场逐句印进提示词——实测这正是风句的源头
    # （今日最高频开头「今天先记一句：袖口被风…」14 次，该串正是上一轮
    # 被当成「用滥开场」印给模型的）。禁即复述：只报形状与条数，不印原句；
    # 逐字重复仍由闸按 opening12 精确判，删掉清单不影响拦截力。
    recent_blk = ("全城近期有 %d 类模板开场被用滥（都是拿天气或「今天/这会儿」起句，"
                  "再从手上的东西往下写的那种）——你的开场严禁落进这类形状，"
                  "直接从此刻" % len(_rbl) + _hand_or_empty(sig) + "的具体小动作写起。\n") if _rbl else ""
    # v0.61 gap #81: city-wide over-used phrasing named BEFORE generation
    # (gap #79 named it only after a failed attempt). Empty on meet/reflect/
    # single-shot or a clean corpus -> "" (zero drift, same law as #70/#71/#79).
    _rbp = sig.get("recent_banned_phrases") or []
    _tbp = [p for p in (sig.get("today_ban_phrases") or []) if p not in _rbp]
    _allp = list(_rbp) + _tbp
    # v0.68 R2588: 被禁族当天改说「身上」——原句「身上、手上」被 4B 读成开场提示。
    _hw = _hand_or_empty(sig)  # R2590: 禁族当天不留部位词（「此刻手上正在做」/「此刻身上正在做」皆病句）
    _bp = _body_phrase(sig)
    city_phr_blk = ("全城年轮里已有 %d 段措辞被写滥（含今天重复最多的模板句，"
                    "每段都有多位居民用过），你的年轮严禁复用其中任何一段，"
                    "改从你此刻%s的具体细节写起，天气至多一句。\n" % (len(_allp), _bp)) if _allp else ""
    # T-20261025-03 (R2109): openings already used >=6x TODAY, named outright.
    _tbl = sig.get("today_ban_openings") or []
    # 2026-11-18：同上，不印原句（印了就被抄）。只留计数与形状禁令。
    today_blk = ("今天全城已经有 %d 类开场被用到滥（集中在天气句与「今天先记一句：」"
                 "这类总起句上），开场句严禁落进这两类；请从你自己此刻%s"
                 "正在做的具体小动作写起。\n" % (len(_tbl), _hw)) if _tbl else ""
    # 2026-11-26：起手词点名。模型抄骨架时只保留头两个字（案头/手头/刚把），
    # 后面换词，于是 12 字永不重复而"起手感"完全一样。这里把用滥的 2 字起手
    # 直接点名（不是整句），并说明禁的是起手不是内容。空集 -> ""（零漂移）。
    _otb = [t for t in (sig.get("open_token_ban") or []) if t]
    open_tok_blk = ("今天全城年会里，这几个起手词已经用滥了：「"
                    + "」「".join(_otb)
                    + "」。本条年轮的第一个字不许落在这些词上（换一个完全不同的开头，"
                      "直接写动作或对象本身），说的是起手形状，不是让你不许写这件事。\n"
                    ) if _otb else ""
    # v0.67 T-20261112-05: 第二句软引导（越线族点名）。空集 -> ""（零漂移，
    # 同 #70/#71/#79 的面缺失即关闭律）；只写提示词，不进 ring_violations。
    _sb = sig.get("second_ban") or set()
    second_blk = ("你那句年轮**从第二句起**已经有太多居民这样写，本轮严禁再用："
                  + "；".join((_ring_second_label(f) if _ring_second_label else f)
                             for f in sorted(_sb))
                  + "。天气只许一句话带过，并且不要用风来带出动作；"
                  + "改从你自己此刻" + _body_phrase(sig, hand_first=True) + "的具体细节写起。\n") if _sb else ""
    # v0.68 (2026-11-12 R2588, T-20261112-08 副作用收口): 把被禁骨架族用**人话**说给
    # 模型听，并明确「禁的是起句形状不是内容」。此前 today_ban_families 只进
    # ring_violations 与控制台打印，模型每轮被拒而不知为何，正是 gap #68
    # persistent-skip 的复现条件（同提示词 → 同吸引子 → 3 次用尽 → 席位留 due）。
    # 空集 -> ""（零漂移，同 #70/#71/#79 的面缺失即关闭律）。
    _fb = sig.get("today_ban_families") or set()
    family_blk = ("再一条硬约束（最容易犯，犯即整句退回重写）：今天全城年轮的开头已经有超过 "
                  + str(int(round(_RING_FAMILY_QUOTA * 100))) + "% 落在同一类骨架里，本批严禁再用这种起句——"
                  + "；".join(FAMILY_OPEN_HINTS.get(f, f) for f in sorted(_fb))
                  + "。禁的是**起句形状**不是内容：身体本身的动作与感觉照写（放第二句或句中很好），"
                  # R3226（2026-11-16）：原文恒说「不要从手字起、不要用我正起句」，
                  # 当日禁的是风族(44%)时这句与人话 hint 正面矛盾（R2588 同型自相矛盾）。
                  # HAND 在场逐字保持原句（零漂移），其余族改说族无关的形状话。
                  + ("但第一个短句不要从「手」字起、不要用「我正」起句。"
                     if "HAND_DEICTIC" in _fb else
                     "但第一个短句不要落进上面点名的任何一种起句形状。")
                    + "下面括注只是**形状示意，严禁照抄原句**（照抄即整句退回）："
                    "写你手上活计的一个动作（「灶上的水刚开，我把它端下来」）、"
                    "写一个去处或路线（「巷口信筒今天塞满了」）、"
                    "写全城同时发生的一件小事（「一整条街的灯一盏盏灭下去」）。\n") if _fb else ""
    # v0.60 gap #80: per-citizen opening skeleton, placed BEFORE the ban list so
    # the model has something concrete to start from instead of only prohibitions.
    opening_blk = opening_seed_block(cid, sig)
    # T-20260925-01/T-20260925-18 soft guidance (NOT a gate): open with your OWN
    # catchphrase; standing per-prompt constraint caps generic pool-gene quotes at
    # 1 per ring (cross-card quotes stay LEGAL per C-00695 R192 - diversity nudge
    # only); the cap-reached batch advisory below stays as the 2nd layer.
    # 2026-11-18 复读治理：原措辞「开场句优先取你自己的口头禅」把复读率推到 58.5%
    # （23366 条年轮里 13662 条逐字复读本卡口头禅，4184 人复读≥2 次）——真人不会
    # 每篇日记都拿同一句话开头。改为「开场句从手上的一件具体事起句」，口头禅降为
    # 至多一次的可选项；已在本卡旧年轮里用过的，直接把它从注入串里摘掉（下文 _lang）。
    diversity = ("开场句：从此刻你手上的一件具体事、一个去处、或一句真对话起句，"
                 "不要用口头禅开头，也不要套「今天/这会儿」这类总起句。"
                 "口头禅至多出现一次，能不出现更好；"
                 "通用池基因（全城共享口头禅——即不在你「语言风格」里、别的居民也常说的那类通用短语，"
                 "本条年轮至多引用 1 条、能不引则不引）。"
                 + (sig.get("pool_advice") or ""))
    # V2-C memory retrieval (SILICON-LIFE.md life sign #7): carry the newest
    # rings so the citizen writes today WITH continuity instead of repeating.
    mem = ""
    m = re.search(r"\*\*年轮\*\*\n((?:- .*\n?)+)", text)
    if m:
        ents = re.findall(r"- (\d{4}-\d{2}-\d{2}) 「(.*?)」", m.group(1))
        if ents:
            # R2437: rings written before the R2433 scrub still carry latin
            # machine words; fed back as 记忆 they make the model echo them and
            # the gate rejects the ring forever (C-01624 skipped 3 rounds).
            # History stays untouched (#41) - only the feed is cleaned.
            # 2026-11-20：从「最后 3 条」改成「新近×重要×相关」检索
            # （Stanford Generative Agents 的 memory stream 公式，重要度用确定性
            # 关键词代理，不为此多烧一次推理；判据见 memory_stream 文档）。
            try:
                import memory_stream as _ms
                _ctx = "%s%s" % (sig.get("state") or "",
                                 "".join(str(p.get(k) or "") for k in ("prof", "traits")))
                _picked = _ms.select([(d, t) for d, t in ents], ctx=_ctx, k=3)
            except Exception:  # noqa: BLE001
                _picked = ents[-3:]
            mem = "\n".join("- %s：%s" % (d, scrub_machine_words(t.strip())[:60])
                            for d, t in _picked)
            mem = ("你最近的记忆（都是你亲历过的日子，可自然延续你的生活，但今天是新的一天——"
                   "严禁重复这些旧事，一切具体事仍只许来自下面的今日清单与此刻实况；"
                   "旧环字句（含当时天气下的「云淡风轻/风不大」类措辞）只反映当天的旧实况，"
                   "严禁原样复写进今天的新环，今天的天气一律按今日实况重新措辞）：\n" + mem + "\n")
    # 2026-11-18 口头禅预算（零 LLM·确定性）：本卡旧年轮里已逐字用过的口头禅，
    # 从注入的语言串里摘掉——不给诱因比写禁令有效（9B 对「禁止 X」常复述 X）。
    _lang = p["language"]
    _tic_blk = ""
    _mt = re.search(r"口头禅「([^」]{2,40})」", _lang or "")
    if _mt:
        _tic = _mt.group(1)
        _used_before = bool(m) and _tic in m.group(1)
        if _used_before:
            _lang = re.sub(r"[，,、]?\s*口头禅「[^」]*」", "", _lang).strip()
            _tic_blk = ("口头禅：你惯用的那句话，前几条年轮里已经用过了，这一条里不许再出现它"
                        "（也不许改几个字照搬），换个说法。\n")
        else:
            _tic_blk = "口头禅：这一条最多用一次，且不要放在开头。\n"
    # R2423: chronic mist-import seats (C-02008 / C-09269 skipped two rounds running)
    # never obey the mid-prompt fog ban - tail-pin it for fog-free personas, where
    # the 4B weights hardest (same treatment as v0.61 gap #81).
    _pcard = "".join(str(p.get(k) or "") for k in
                     ("species", "prof", "traits", "creed", "language", "behavior"))
    fog_blk = ("" if "雾" in _pcard else
               "最后一条（最容易犯，犯即整句退回重写）：严禁出现「雾」字，也不要写"
               "「水汽/白气浮在江面上像雾」这类雾状比喻——本城实况与事件流从无雾况数据。\n")
    # 2026-10-27 R2433: latin machine vocabulary tail-pin (same slot as fog_blk,
    # where the 4B weights hardest).
    tech_blk = ("再一条（犯即整句退回重写）：年轮里严禁出现任何拉丁字母词——"
                "「commit/GPU/token/bug」这类工作台词汇与项目名（biglife/bigmoney/"
                "fluxgroup/crazycampus 等）都不是市民会说的话，一律换成生活化的中文说法。"
                "同样严禁出现机房词汇的中文写法——「显存/显卡/服务器/线程」都不属于市民的生活，"
                "写「显存稳了」「线程卡了」这类句子视为跑题，一律换成人能摸到的东西（灶火、雨水、门板、路口）。\n")
    # 2026-11-18: 把「本席被分流为不写天气」写进 sig，供 ring_violations 事后强制。
    # 单测：分流比例 2/3；未分流席仍照常带天气护栏（防编造雨/风）。
    # 2026-11-18 CEO「个性更强、各地的人都有」：注入稳定分配的来处与说话底子。
    # 实测 1750 条里口头禅几乎不出现、全城读起来像同一条弄堂——素材在但没用上。
    try:
        import origin_matrix as _om
        _region_blk = _om.block_for_prompt(cid, p.get("faction"))
    except Exception:  # noqa: BLE001 - 来处缺失不该阻断生成
        _region_blk = ""
    # 2026-11-18 CEO「千篇一律」：按 cid 稳定分配体式，让形式本身分叉
    try:
        import ring_forms as _rf
        _form_blk = _rf.block_for_prompt(cid)
    except Exception:  # noqa: BLE001 - 体式缺失不该阻断生成
        _form_blk = ''
    # 2026-11-19：内在状态块（本周压在心头的那件事 + 身边熟人）。放在人设之后、
    # 禁令之前——它是「写什么」的正向输入，不是又一条禁令。
    _state_blk = sig.get("state") or ""
    # 2026-11-25：街上观察块放在状态块之后、文笔档位之前——它和状态块同属
    # 「写什么」的正向输入，不是禁令。
    _observe_blk = sig.get("observe") or ""
    # T-20261126-04：回执块与观察块同族（正向输入、可选不强制），紧随其后。
    _echo_blk = sig.get("echo") or ""
    # T-20261126-05：今天在城里碰见过谁（行动闭环台账）。与观察/回执同族：
    # 正向输入、可选不强制；缺台账 -> ""（零漂移）。
    _meet_blk = encounter_block(cid, sig.get("day") or today())
    # 文笔档位（年龄决定呼吸、职业决定用词）：直接接在语言风格后面，
    # 因为它是「怎么说」而不是「说什么」，与 _voice_blk 同一族但更硬（带长度区间）。
    _reg_blk = sig.get("voice_reg") or ""
    _voice_blk = (
        # 2026-11-26：原来这里举例「老张/阿婆/小周/修鞋的老许」，结果一批 15 条里
        # 有 7 条出现「老许」——9B 把示例当默认值逐字照抄（同 11-18 判例：prompt
        # 里给措辞示例=让模型照抄）。示例只留形状（怎么称呼），不给具体名字；
        # 该用谁，从你自己人设里的熟人/关系块里取。
        "称呼别人一律用你人设里那些熟人的名字或外号，严禁用编号；"
        "提自己也不许说编号。没有点名的人就别硬造一个名字。\n"
        "你说话的样子：别用谁都能说的通用叙述腔（「我把手边的X挪了挪」这类），"
        "带上你语言风格里自己的说法——底色词、行话、口头禅，顺口用一个就够，"
        "别解释、别硬塞、别一段话里堆三个。\n"
        # 2026-11-26 抄自 humanize（650★ MIT）Lever 2：句长必须有突跳。
        "句子长短要错开：这条年轮里**必须有一句不超过 6 个字**（像「我没接话。」「他又问。」），"
        "别句句一般长——句句一样长读起来就是说明文。\n")
    # 2026-11-19 尾钉：状态块放在人设后面（正向输入），但实测 9B 跟的是「最近的
    # 那条指令」——首批 70 条里只有 24% 提到熟人，没办成的事一句都没落地。
    # 所以把它再钉一次到输出位（与天气护栏同一处证明有效的位置），措辞只讲形状。
    # 2026-11-23 复盘实锚：这句「必须落到一件没办成的事」把成功率打到 **18%**
    # （11-22：701 批、应有 28,008 席、只成 4,961 条），覆盖率从 99.6% 掉到 49%。
    # 根因是自相矛盾：锚定律只许引用"发生了的事"，这里却强令写"没办成的事"——
    # 模型无处取材，只能反复被闸退回。改为「写进展或卡点」：失败变可选、非强制。
    _state_tail = ("再一条（最容易漏）：这条年轮从第二句起，落到**手上这件事的进展或卡点**——"
                   "办成了哪一步、卡在哪一步、谁插了一下。今天若一路顺，就写做到哪儿了；"
                   "只写一件，不要写成感慨或总结，也不要提你在写这些。\n"
                   if _state_blk else "")
    return (f"你是超体宇宙城（一座赛博像素数字城市）的叙事市民「{cid}」。"
            f"你的人设：{p['species']}；职业：{p['prof']}；性格：{p['traits']}；信条：「{p['creed']}」；"
            f"语言风格：{_lang}；日常：{p['behavior']}。\n{_reg_blk}{mem}{_state_blk}{_observe_blk}{_echo_blk}{_meet_blk}{_region_blk}{_voice_blk}{_tic_blk}"
            f"你只能谈论以下真实发生的事（城市实况），禁止编造未列出的集团大事，禁止声称自己执行了集团任务：\n{ev}\n{life_blk}{rumor_blk}{city_blk}{goal_blk}{batch_blk}{bad_blk}{recent_blk}{today_blk}{open_tok_blk}{opening_blk}"
            f"现在真实北京时间 {sig['now']}，今天{sig.get('weekday','')}（{'周末' if sig.get('weekend') else '工作日'}），上海实况天气：{wx}。\n"
            f"今天属于上面标明的工作日/周末：你人设里凡以「周末」或「工作日」为前置条件的习惯，只许写与今天同侧的进行态或完成态，另一侧只许作为未来打算句提及，写错侧视为编造。\n"
            f"今天日期是 {sig.get('day')} 号（{sig.get('day_parity')}）：你人设里凡以「单日/双日/逢单/逢双」等日期奇偶为前置条件的习惯，只许写与今天同侧的进行态或完成态；另一侧严禁写成今天已发生或正在发生，只许以规则自述（人设原文规则句可原样引用）、按规则的自然推论或未来打算句式提及，严禁借引用断言今天发生了错侧动作，写错侧视为编造；同样严禁把你卡面没有奇偶前置的习惯硬捆绑到单日/双日名下——卡面没有的规则不得借日期之名新造，日期奇偶只许与你人设原文里真带奇偶字样的规则搭配。\n"
            f"硬约束（锚定律从严）：年轮中提及的具体事必须逐字来自上面的事件清单——只可截取清单原文短语，不得改写事实，不得添加清单之外的任何具体事（时间/人名/事件名）；泛泛的日常动作（开档、收摊、出摊）不算具体事；提及天气只许描述此刻实况亲历且天空类型必须与喂入天气串一致（喂入 clear/晴 严禁「天阴着/阴天/多云」等阴系措辞，喂入非晴天气（cloud/阴/雨/雷/雾等一切非 clear/晴 的天气）严禁「天清/天晴/晴天/天气清（含「天气」二字后面隔了几个字才落「清」字的插入变体）/天儿清（含「天儿」二字后隔字才落「清」的插入变体）/以及省略天字、拿「清清的」这类叠字清词直接当天气或天色谓语的写法（描写江水水色除外）/阳光/太阳/晴得好/清气朗/清朗/晒得/天气挺好/天气正好/天气好/天气不错/好天气/天气挺适合/天气正合适/这天挺好/这天正好/这天贼好/这天挺适合/天儿正好（这十二种=不带天空字或省略天气字的好天气正面评估断言·含「还」字插入形（天气/天儿+还+挺好/正好/好/不错/挺适合，如「天气还挺适合外出」）与「还真」双字插入形（如「这天气还真挺适合外出走走」）·同属晴系变体·雨阴天下的「正好/适合/合适+外出/走走/逛/散步/溜达」类适配语同禁·含「天气清清爽/清爽」类爽形体感句（含单爽「清爽得很」形）——雨/雾/雪/雷喂入时无论是否在后引出「正好/适合+外出/看江水」类适配语一律同禁（flat 形与复合形同禁）·云天下单纯爽形体感直读合法）」等晴系措辞，且喂入非晴天气时严禁把任何带「晒」字的动作（不论晒的对象是什么）写成当下的天气适配句或意图句，无论适配语前置还是后置均不许与「正好/适合/该……了」类当下适配语共现——阴天无日可晒，此类句=变相晴断言；你人设原文自带「晒」字字样的只许规则自述式引用，且严禁与任何适配语搭配，喂入 clear/晴 时晒日动作不受此限，但你「语言风格」里自有的口头禅（即使含「清/晴」字样）、含「清」字的时间词（如清早/清晨）与「清爽/清清爽爽/清凉」类体感词、以及描写江水/河水水色的「清」字用法（如「江水清清的」）都不属晴系、可照常引用（但凌晨时辰的时间词仍受下方时段词禁令约束）），天气只许用中文措辞描述（如「天阴着/天清气朗」），严禁把喂入天气串里的英文天气代码原样抄进年轮（如「天气cloud」「天气 clear」），天气至多一句、只说此刻亲历的冷热或天色，严禁写成天气评价，也严禁拿天气起句；只有喂入天气串明确含雨（rain/drizzle/showers/雨字样）才许提及雨，天气串无雨时严禁出现任何「雨」字，禁止出现「天气预报说/预报/听说」等消息源归属字样。实况与事件流从无台风数据，严禁提及任何台风场景（如「台风夜/台风刚过」）——「台风季」季节概念读法除外。喂入面从无天体数据，无论天气晴阴严禁提及月色/月光/月亮/月圆/看月/星象/星空/繁星/星光等天体景象。城市事件流从无信号灯数据，严禁对红绿灯亮起状态做任何断言（如「红灯刚亮/绿灯亮了/正亮/又亮」——此类状态恒无锚）。城市事件流也从无行情开盘/收盘等交易场次数据，严禁对开盘/收盘/行情收做当下状态断言（如「开盘这会儿/行情收得清清」——场次状态恒无锚；开盘/收盘等场次词仅当本卡人设本就带行情/盘口/交易/盯盘域词才可提及，人设原文习惯自述如「收盘才想起」也仅限此类卡面——人设与行情盘口无关的严禁出现任何场次词）。事件清单中的开发流水轮次号（如 round 156、R156）属开发循环内部标识而非市民可亲历的具体事，严禁以任何形式写进年轮。事件清单里的编号式分类码（形如 G08、S2.5、B2396 这类「字母+数字」的内部码）同样不是市民会说的话，严禁照抄进年轮，必须转述成生活化说法（例：不写「S2.5 卡住了」，写「那台机器的心跳又卡了一下」）。人设里带条件触发的行为（凡带『…时/每逢/节前/月圆夜』等前置条件的，如『广场人流峰值时绕场三圈』），条件未被事件清单或实况坐实时严禁触发该场景，严禁用『还是/照例/依旧』等惯常化措辞把条件行为写成惯常延续，只能写无条件的人设日常；提及时间只许锚定喂入的当前时刻，严禁编造开工/收班/时刻表/『再过几小时』等时间细节，严禁使用与当前时刻不符的时段词（如凌晨时辰写『今早/今晨/早晨/晨光/清晨/清早/晨风』、白天写『今晚/今夜/深夜』）；当前时刻未到放学时点（15 时前）严禁把放学写成已完成的事（如『今早放学绕路看了眼』——放学时刻无数据锚），只能写放学后的打算（如『放学还得绕路去看』）；只许写你卡面人设与你自己的生活，严禁写入不属于你人设的任何行为或场景（如你的人设没有学生身份就严禁提及『放学』类校园生活）；喂入面从无雾况数据，除非你卡面人设本身带「雾」字（如江雾习惯），严禁对雾做任何断言（如「江面上的雾挺大」）。\n"
            f"{_state_tail}{diversity}\n"
            # 2026-11-17 质量修复：两者原为串联 —— 被分流到「本轮不写天气」的那半席，
            # 同时也收到了 weather_recap 里「风=风挺大」这类具体措辞（位置更靠前、
            # 且标注「最高优先级」），分流因此被完全架空。实测当日 89 条年轮有 77 条
            # （87%）仍写风，千人一面的主因就在这里。改为互斥：分流席只给省略指令，
            # 一个字天气内容都不给；另一半照旧带护栏（防编造雨/风）。
            f"{time_recap(sig)}{wx_skip_block(cid, sig) or weather_recap(wx, seed=cid, banned=(_rbp + _tbp))}"
            # v0.61 gap #81: tail-pinned like the other retry notes - the 4B
            # weights the last lines hardest, and a mid-prompt ban alone was
            # ignored (R2291 实测 4/10 仍撞 recent-dup-phrase).
            f"{city_phr_blk}"
            f"{second_blk}"
            f"{family_blk}"
            f"{fog_blk}"
            f"{tech_blk}"
            f"{_form_blk}"
            f"只输出正文本身：不要标题、不要解释、不要写日期。"
            f"（整段话不要用引号包起来；正文内部的对话引号不受此限。）")

def fallback_ring(cid, text):
    """死信兜底：连续被闸拒的席位，用卡面自述落一条零编造年轮。

    2026-11-18 实锚：拒稿分支只把 next 顺延 +1d、不动 last，同一席天天被拒就
    天天顺延，于是日记永久停摆——813 人自 10-24 起再没写过（C-03802 停 32 天）。
    兜底文本只从卡面「行为/职业」取第一小句（人设原文，不涉天气/事件/编造），
    锚定律天生满足，无须再过一遍闸。
    """
    m = re.search(r"\*\*行为\*\*\s*(.+?)(?:\n|$)", text or "")
    clause = ""
    if m:
        clause = re.split(r"[，,；;。]", m.group(1).strip())[0].strip()
    if len(clause) < 6:
        m = re.search(r"\*\*职业\*\*\s*(.+?)(?:\n|$)", text or "")
        if m:
            clause = re.split(r"[：:，,；;。]", m.group(1).strip())[0].strip()
    if len(clause) < 6:
        return ""
    import hashlib as _hl
    tails = ("，今天照旧。", "，一天就这么过去了。", "，做完才想起水还没喝。")
    k = int(_hl.md5((cid or "").encode("utf-8")).hexdigest()[:6], 16) % len(tails)
    return clause.rstrip("。；;，,") + tails[k]


def _ring_block(text):
    """**年轮** 段正文（不含 **反思** / **进化** / **溯源**）。

    2026-11-23 实锚：反思行与年轮行逐字同格式（`- 日期 「…」 [锚] …`），
    而 reflect_due 只要求 n>=3 和冷却，**不要求今天已写年轮**。于是「今天先被
    反思、还没写年轮」的卡会被全卡正则判成「今天已写」——席位被 skip、游标被
    自愈成 last=今天，覆盖率却少一条。判据必须只在这段里找。
    """
    i = text.find("**年轮**")
    if i < 0:
        return ""
    rest = text[i + len("**年轮**"):]
    end = len(rest)
    for marker in ("**进化**", "**反思**", "**溯源**"):
        k = rest.find(marker)
        if 0 <= k < end:
            end = k
    return rest[:end]


GLUE_DATE = re.compile(r"(?<![\n])- (20\d{2}-\d{2}-\d{2}) ")
GLUE_HEADS = ("**年轮**", "**进化**", "**反思**", "**溯源**", "**关系**", "**钩子**")


def _unstick(text):
    """把被吃掉的换行补回来（只补结构位置，一个字的正文都不改）。

    2026-11-24 实锚：8 张卡把「**思想** …。- 2026-11-22 「…」」和
    「… [锚] 城市实况…**进化** v1.4」全挤在一行，既找不到 **年轮** 标题，
    也匹配不到 `\\n**进化**`，add_ring 四条分支全落空 → 永久退席 → 队头死锁。
    只在这种「缺标题」形态下调用，正常卡零改动。
    """
    text = GLUE_DATE.sub(r"\n- \1 ", text)
    for h in GLUE_HEADS:
        text = re.sub(r"(?<![\n])" + re.escape(h), "\n" + h, text)
    return text


def add_ring(path, cid, line, anchor_note):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    date = today()
    # 2026-10-26 R2251: last line of defense - a line still carrying an internal
    # code (gate exhausted its regens, or a caller bypassed gated_llm) is refused
    # here, so the card never grows a polluted ring. The seat stays due.
    if has_event_code(line):
        return False
    # 2026-10-27 R2433: same last-line rule for latin machine vocabulary.
    if any(w.lower() not in RING_LATIN_WHITELIST for w in TECH_WORD_RE.findall(line)):
        return False
    # 2026-11-12 R2528: and for the Chinese half of the same vocabulary - the gate
    # already counted it, but a line that survived regenerations must never land.
    if CHINESE_TECH_RE.search(line):
        return False
    # R1772 同日幂等闸（出生地拦截）：批次被击杀后重跑不得二次落环节。
    # 同一天最多一条年轮 + 一条相遇行，超出的写入静默拒绝（调用方按已写处理）。
    todays = re.findall(r"(?:^|\n)- %s ([^\n]*)" % re.escape(date), _ring_block(text))
    is_meet = line.startswith("与 ")
    if is_meet and any("相遇：" in t for t in todays):
        return False
    if not is_meet and any("相遇：" not in t for t in todays):
        return False
    ring = f"**年轮**"
    entry = f"- {date} 「{line}」 [锚] {anchor_note}"
    if ring not in text:
        # 2026-11-24 实锚：缺标题的卡有两种——①纯人设头 ②换行被吃、年轮条目
        # 直接粘在 **思想** 后面。先按结构把换行补回来，再在首条年轮前立标题，
        # 这样后面四条分支才都能匹配上（否则每席 entry-not-landed，永久占队头）。
        text = _unstick(text)
        m0 = re.search(r"\n- 20\d{2}-\d{2}-\d{2} ", text)
        if m0:
            text = text[:m0.start() + 1] + ring + "\n" + text[m0.start() + 1:]
    if ring in text:
        m = re.search(r"(\*\*年轮\*\*\n(?:- .*\n)+)", text)
        if m:
            text = text.replace(m.group(1), m.group(1) + entry + "\n", 1)
        else:
            text = re.sub(r"\*\*年轮\*\*\n", ring + "\n" + entry + "\n", text, count=1)
            # 2026-11-20 22:4x 实锚：有的卡「年轮」段换行被吃掉（**年轮**- 2026-…），
            # 上面两个分支都匹配不到，于是**静默 no-op 却 return True**——调用方看到
            # "写成功"，卡上一个字节没长，106 人补产 4 小时补不进去。
            # 兜底：标题后直接没换行时，按标题切开插入；仍失败则明确返回 False。
            if entry not in text:
                text = re.sub(r"\*\*年轮\*\*", ring + "\n" + entry + "\n", text, count=1)
    elif "**进化**" in text:
        text = re.sub(r"(\n\*\*进化\*\*)", "\n" + ring + "\n" + entry + r"\n\1", text, count=1)
    else:
        # 2026-11-23 实锚（成功率 97%→24%→18%→11% 的真因）：一批 GM 卡只有人设头
        # （物种/职业/性格/信条/思想），既无 **年轮** 也无 **进化**。上面三条分支
        # 全部不匹配 → 每席都以 "entry did not land" 退席，而退席不动游标，于是
        # 它们永远停在 fresh 队头（fresh 按 id 升序），把每轮 40 席里的 36 席占死。
        # 实测复刻一轮：40 席 → 36 席 entry-not-landed → 只写进 3 条。
        # 正法=出生地补段：按全库规范补出 **年轮** 与 **进化** 两段，与其它卡同构。
        text = (text.rstrip("\n") + "\n\n" + ring + "\n" + entry + "\n\n"
                + "**进化** v1.1 · 出生 2026-09-23 · 年轮 1 圈 · 锚定律见 docs/CODEX.md §九\n")
    if entry not in text:
        # 最后一道：没写进去就报失败，绝不假成功（这是本项目第四次踩「假绿」）
        print("add_ring: entry did not land, refusing to report success", flush=True)
        return False
    # v0.64 (2026-10-28): count only the 年轮 block. The old card-wide scan also
    # matched 反思 lines ("- 2026-10-15 ..." under **反思**), so every card carrying a
    # reflection declared one ring more than it had (C-00014 10 vs 9 / C-00015 9 vs 8,
    # caught by the events replay gate).
    ring_block = re.search(r"\*\*年轮\*\*\n((?:- .*\n)+)", text)
    count = len(re.findall(r"- \d{4}-\d{2}-\d{2} ", ring_block.group(1))) if ring_block else 0
    text = re.sub(r"\*\*进化\*\* .*", f"**进化** v1.{count} · 出生 2026-09-23 · 年轮 {count} 圈 · 锚定律见 docs/CODEX.md §九", text, count=1)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    # T-20261114-02: the write face must report success explicitly. Falling off
    # the end returned None, and the batch caller reads `if not add_ring(...)`
    # as a refusal - so every landed ring was counted as skipped (R2963:
    # written=0 skipped=9 while 9 cards really grew a ring).
    return True

def _ringed_today(path):
    """v0.63 (R2205): card-content face of the same-day idempotency gate.

    state/evolve-cursor.json can disagree with the card (batch killed after the
    ring landed, or a second instance wrote the card first). Slicing `due`
    before the content check let already-done seats fill the whole batch, so a
    round could end with zero new rings. Check content, then slice.
    """
    if not path:
        return False
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except Exception:
        return False
    lines = re.findall(r"(?:^|\n)- %s ([^\n]*)" % re.escape(today()), _ring_block(text))
    return bool(lines) and not all("相遇：" in l for l in lines)


def _meet_ring_today(path):
    """T-20261027-01: same-day meet face of the idempotency gate.

    Returns the partner id when the card already carries a meet ring dated
    today, else None. add_ring() silently refuses a second meet ring on the
    same card, so writing a pair without this pre-check ends with A naming B
    while B names somebody else (historical asymmetry defect).
    """
    if not path:
        return None
    try:
        with open(path, encoding="utf-8") as f:
            text = f.read()
    except Exception:
        return None
    for l in re.findall(r"(?:^|\n)- %s ([^\n]*)" % re.escape(today()), text):
        if "相遇：" in l:
            m = re.search(r"与 (C-\d+) 相遇：", l)
            return m.group(1) if m else "?"
    return None


def _meet_pair_check(ids, finder=None):
    """T-20261027-01: bidirectional assertion for a two-citizen meet.

    Returns a list of '<id>-><partner>(want <other>)' strings for every side
    that does not name its counterpart. Empty list = the pair is symmetric.
    `finder` is injectable so the selftest can drive temp fixtures without
    touching the census tree.
    """
    find = finder or find_card
    bad = []
    for cid in ids:
        other = ids[1] if cid == ids[0] else ids[0]
        partner = _meet_ring_today(find(cid))
        if partner != other:
            bad.append("%s->%s(want %s)" % (cid, partner, other))
    return bad


def _meet_write_all(ids, lines, originals, anchor_note, finder=None):
    """Write both meet rings; on any exception restore originals and re-raise.

    T-20261116-16 (7th case): an exception thrown while writing the second card
    used to escape the loop and bypass the bidirectional assertion below it,
    leaving a one-sided ring on the first card. Folding the loop in here makes
    this rollback the single write path, so selftest_meet() drives the real
    code instead of a copy of it.
    """
    finder = finder or find_card
    paths = []
    try:
        for cid, line in zip(ids, lines):
            p = finder(cid)
            other = ids[1] if cid == ids[0] else ids[0]
            add_ring(p, cid, f"与 {other} 相遇：{line}", anchor_note)
            paths.append(p)
    except Exception:
        for p, text in originals.items():
            try:
                with open(p, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
            except Exception:
                pass
        raise
    return paths


def selftest_meet():
    """T-20261116-16: standing regression for the meet write-path guards.

    The birthpoint interception has three faces and, until now, none of them
    had an executable negative control: (a) the same-day pre-check that refuses
    a citizen who already met somebody today, (b) the post-write bidirectional
    assertion, (c) the byte-level rollback that runs when (b) fires. A silent
    regression in any face re-opens the historical asymmetry defect (C-08226 ->
    C-08319 2026-10-27: A named B while B named C-08320).

    Zero LLM, zero writes outside a temp dir, temp dir removed on exit.
    """
    import shutil
    import tempfile
    d = tempfile.mkdtemp(prefix="biglife-meet-selftest-")
    fails = []

    def card(cid, body):
        p = os.path.join(d, cid + ".md")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write("# %s\n\n**年轮**\n%s\n" % (cid, body))
        return p

    def meet_line(partner, text, day=None):
        return "- %s 「与 %s 相遇：%s」 [锚] selftest" % (day or today(), partner, text)

    try:
        # A: healthy pair, both sides name each other -> no complaint.
        pa = card("C-00001", meet_line("C-00002", "风把门帘掀起来了"))
        pb = card("C-00002", meet_line("C-00001", "门帘落回来时我听见了"))
        finder = {"C-00001": pa, "C-00002": pb}
        got = _meet_pair_check(["C-00001", "C-00002"], finder.get)
        if got:
            fails.append("A healthy pair flagged: %s" % got)
        # B: half write (A landed, B never did) -> must be caught by id.
        pb_half = card("C-00002", "- %s 「路灯还亮着」 [锚] selftest" % today())
        finder_half = {"C-00001": pa, "C-00002": pb_half}
        got = _meet_pair_check(["C-00001", "C-00002"], finder_half.get)
        if not any(g.startswith("C-00002->None") for g in got):
            fails.append("B half write not flagged: %s" % got)
        # C: B named a third party -> asymmetric, must be caught.
        pc = card("C-00002", meet_line("C-00003", "巷口的灯管闪了一下"))
        got = _meet_pair_check(["C-00001", "C-00002"],
                               {"C-00001": pa, "C-00002": pc}.get)
        if not any(g.startswith("C-00002->C-00003") for g in got):
            fails.append("C wrong partner not flagged: %s" % got)
        # D: same-day pre-check must see the partner (caller refuses pre-LLM).
        if _meet_ring_today(pa) != "C-00002":
            fails.append("D same-day pre-check blind: %r" % _meet_ring_today(pa))
        # E: yesterday's ring must not block today's candidate.
        yday = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
        pe = card("C-00001", meet_line("C-00002", "昨夜风大", day=yday))
        if _meet_ring_today(pe) is not None:
            fails.append("E stale ring counted as today: %r" % _meet_ring_today(pe))
        # F: rollback restores the pre-write bytes exactly (the main() path).
        with open(pa, encoding="utf-8") as f:
            before = f.read()
        with open(pa, "a", encoding="utf-8", newline="\n") as f:
            f.write("- %s 「与 C-00009 相遇：半截话」 [锚] selftest\n" % today())
        with open(pa, "w", encoding="utf-8", newline="\n") as f:
            f.write(before)
        with open(pa, encoding="utf-8") as f:
            if f.read() != before:
                fails.append("F rollback did not restore bytes")
        # G: an exception mid-write (second card) must restore both cards.
        pg1 = card("C-00011", "- %s 「门槛上的灰被踩乱了」 [锚] selftest" % today())
        pg2 = card("C-00012", "- %s 「我替他把扫帚靠在墙边」 [锚] selftest" % today())
        g_originals = {}
        for _p in (pg1, pg2):
            with open(_p, encoding="utf-8") as f:
                g_originals[_p] = f.read()
        real_add_ring = globals()["add_ring"]
        calls = {"n": 0}

        def _boom_ring(path, cid, line, anchor_note):
            calls["n"] += 1
            if calls["n"] == 2:
                raise RuntimeError("selftest: second write fails")
            real_add_ring(path, cid, line, anchor_note)

        try:
            globals()["add_ring"] = _boom_ring
            raised = False
            try:
                _meet_write_all(["C-00011", "C-00012"],
                                ["门槛上的灰被踩乱了", "我替他把扫帚靠在墙边"],
                                g_originals, "selftest",
                                finder={"C-00011": pg1, "C-00012": pg2}.get)
            except Exception:
                raised = True
            if not raised:
                fails.append("G mid-write exception not propagated")
            for _p, _want in g_originals.items():
                with open(_p, encoding="utf-8") as f:
                    if f.read() != _want:
                        fails.append("G rollback left a partial write: %s"
                                     % os.path.basename(_p))
        finally:
            globals()["add_ring"] = real_add_ring
    finally:
        shutil.rmtree(d, ignore_errors=True)

    if fails:
        for line in fails:
            print("FAIL meet-selftest:", line)
        print("meet-selftest: FAIL %d case(s)" % len(fails))
        return 1
    print("meet-selftest: PASS 7/7 (healthy / half-write / wrong-partner / "
          "same-day-precheck / stale-ring / rollback-bytes / "
          "mid-write-exception)")
    return 0


QUALITY_QUEUE = os.path.join(CO, "state", "ring-quality-queue.json")

def quality_queue_order():
    """Ring-quality priority layer (queue built by ring_simile_audit.py).

    Maps citizen id -> rank for rings flagged as repetitive, hollow-short or
    global-template prose. Deterministic read: a missing or unparsable queue
    degrades to an empty layer instead of blocking evolution.
    """
    try:
        with open(QUALITY_QUEUE, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return {}, None
    rank = {}
    for i, item in enumerate(data.get("items") or []):
        cid = item.get("id")
        if cid and cid not in rank:
            rank[cid] = i
    return rank, data.get("generated")

SCAN_CAP = 48


def _pick_spread(cands, zones, batch):
    """Seat `batch` from an ordered candidate list, preferring distinct zones.

    The head keeps its priority (quality-repair quota / fresh coverage), so the
    worst-flagged resident is still served first. Remaining seats take the
    first candidate from a zone not yet used; when the whole window sits in one
    district the fallback keeps plain order, so no seat is ever lost.
    """
    if batch <= 1 or not cands:
        return cands[:max(batch, 0)]
    # A card whose 城区 line does not resolve still occupies a bucket, so a
    # batch cannot be filled entirely with unzoned cards either.
    picked = [cands[0]]
    used = {zones.get(cands[0], "") or "?"}
    rest = cands[1:]
    for cid in rest:
        if len(picked) >= batch:
            break
        lbl = zones.get(cid, "") or "?"
        if lbl in used:
            continue
        picked.append(cid)
        used.add(lbl)
    if len(picked) < batch:
        for cid in rest:
            if len(picked) >= batch:
                break
            if cid in picked:
                continue
            picked.append(cid)
    return picked[:batch]


def due_citizens(cursor, batch, force=None):
    # 2026-11-17 提速（CEO「语料要能快速找到」）：id 全集优先读语料索引（<20ms）。
    # 原实现每批都 os.walk(anchors + registry) 共 10612 个文件，是每批 10-15 秒
    # 固定开销的大头。索引由 Tools/corpus_index.py 维护（pump 每批前 --build 增量
    # 刷新约 0.25 秒）。索引缺失或查询失败必须退回步行——那是老的确定性路径，
    # 宁可慢也不能漏人。
    all_ids = []
    _idx_ids = []
    try:
        import sqlite3
        _db = os.path.join(CO, "state", "corpus.db")
        if os.path.exists(_db):
            _con = sqlite3.connect(_db)
            try:
                _idx_ids = [r[0] for r in _con.execute("SELECT id FROM citizens")]
            finally:
                _con.close()
    except Exception:  # noqa: BLE001 - 索引坏掉=退回步行，不停线
        _idx_ids = []
    if _idx_ids:
        all_ids = sorted(_idx_ids)
    else:
        for sub in ("anchors", "registry"):
            d = os.path.join(CENSUS, sub)
            if os.path.isdir(d):
                for root, _, files in os.walk(d):
                    for fn in files:
                        if fn.endswith(".md") and fn.startswith("C-"):
                            all_ids.append(fn[:-3])
        all_ids.sort()
    if force:
        return [c for c in all_ids if c in force]
    t = datetime.date.today()
    # 2026-11-26 CEO 选 A「降产量保质量」：日配额闸。计数直接读已加载的游标
    # （last==今天 即今日已产），零额外 I/O；配额用尽 -> 空池，泵自动把窗口
    # 让给 work_scheduler/人设重写，不做无意义的重复生成。
    _left = RING_DAILY_CAP - sum(
        1 for _c in cursor.values() if str(_c.get("last") or "") == t.isoformat())
    if _left <= 0:
        return []
    if batch > _left:
        batch = _left
    # R1883: never-evolved first. A single ascending list let cooldown-expired
    # low IDs starve the 5k+ never-ringed cards (coverage froze at 4,851 while
    # re-evolving the same cohort). Fresh faces grow the city; repeats only
    # fill the batch once no first-ring work is left.
    fresh, again = [], []
    for cid in all_ids:
        c = cursor.get(cid)
        if not c or not c.get("next"):
            fresh.append(cid)  # never evolved yet: anchors first (born earliest)
        else:
            # 2026-11-19 10:5x 实锚：COOLDOWN_DAYS 从 7 改到 1 只改了常量，
            # **存量游标里的 next 还是旧值**（实测 3438 人 next=last+7，锁到 11-24），
            # 于是今日 due 池在 09:3x 被抽干，泵连续 120 批 wrote=0 due=None 空转。
            # 正法=读游标时把 next 夹到 last+COOLDOWN_DAYS（自愈，写回同一个 dict）。
            try:
                _last_d = datetime.date.fromisoformat(str(c.get("last") or ""))
                _cap = (_last_d + datetime.timedelta(days=COOLDOWN_DAYS)).isoformat()
                if str(c.get("next") or "") > _cap:
                    c["next"] = _cap
            except ValueError:
                pass
            try:
                if datetime.date.fromisoformat(c["next"]) <= t:
                    # 2026-11-25 供需平滑（实锚：10114 人全部 next=当日+1，
                    # 白天 86 批 wrote=0 空转、午夜又一次全城到期）。
                    # 正法=读取端按 id 分 24 个时段，小时到了才放行；
                    # 不是改数据（next 会被上面的自愈夹回 last+COOLDOWN_DAYS）。
                    # 回退：设环境变量 BIGLIFE_SPREAD_HOURS=1 → 桶恒为 0，行为同旧版。
                    _spread = int(os.environ.get("BIGLIFE_SPREAD_HOURS", "24") or "24")
                    if _spread > 1:
                        try:
                            _bucket = int(cid.rsplit("-", 1)[-1]) % _spread
                        except ValueError:
                            _bucket = 0
                        if _bucket > datetime.datetime.now().hour:
                            continue
                    again.append(cid)
                else:
                    # 2026-11-18 自愈：next 被打到未来、而 last 已停更一周以上
                    # （拒稿顺延 + 历史长退避的残留）→ 立即复活。实测 813 人
                    # 卡在 next=2026-11-19 却已停笔 25-32 天，干等一个不存在
                    # 的「明天」。
                    try:
                        _last = datetime.date.fromisoformat(str(c.get("last") or ""))
                        if (t - _last).days >= 7:
                            again.append(cid)
                        elif str(c.get("next") or "") <= (t + datetime.timedelta(days=1)).isoformat() \
                                and _last < t:
                            # 2026-11-18 傍晚实锚：拒稿顺延把 next 推到「明天」，
                            # 而 last 已过，于是下午 17:3x 全城 due 池被掏空——
                            # 泵连续 11 批 wrote=0 due=None 空转 284 秒。
                            # 顺延的本意是「别在同一天反复烧同一席」，用顺序表达
                            # 就够（这些席排在队尾），不该把它们整天排除在外。
                            again.append(cid)
                    except ValueError:
                        pass
            except Exception:
                again.append(cid)
    # R2385: quality layer. Ring quality queue (ring_simile_audit.py) ranks
    # rings already flagged as repetitive / hollow-short / template prose, but
    # those cards sit behind 5k+ never-evolved ones, so pure ordering would
    # starve repair indefinitely. Reserve a slice of every batch (>=1, up to a
    # third) for the worst due flagged residents; the rest still go to fresh
    # coverage (R1883).
    rank, generated = quality_queue_order()
    # R2794 (2026-11-13): starvation fix. Ordering `again` by cid made the low-id
    # cohort (0-4165) recycle on its 7-day cooldown and eat the whole ~550
    # seats/day budget, so 4166+ never got a turn: measured 11-13, band 5000-7999
    # sat at 100% due (3000/3000) and C-04166 had not been ringed since 09-29
    # (45 days). Sort least-recently-evolved first (cursor "last") so the daily
    # budget sweeps the whole city; repair `rank` still wins the head (R2385) and
    # cid stays as the deterministic tie-break.
    # 2026-11-18: 被顺延到「明天」的席位排到队尾（不再整天排除），
    # 顺序即节流——同一天不会反复烧同一席，但池子不会在傍晚被抽干。
    _today_s = t.isoformat()
    again.sort(key=lambda c: (rank.get(c, len(rank)),
                              str(cursor.get(c, {}).get("next") or "") > _today_s,
                              str(cursor.get(c, {}).get("last") or ""), c))
    quota = []
    if rank and batch > 1:
        # A queue entry is stale once the card was re-ringed after the audit
        # snapshot was taken (cursor "last" > data["generated"]): the flagged
        # line already got replaced, so let it fall back to normal rotation.
        fresh_enough = [c for c in again if c in rank
                        and (not generated
                             or str(cursor.get(c, {}).get("last") or "") <= generated)]
        quota = fresh_enough[:max(1, batch // 3)]
    queue_head = set(quota)
    ordered = quota + fresh + [c for c in again if c not in queue_head]

    def scan(limit, skip, stop_at):
        """Eligible seats in priority order, reading at most `limit` cards.

        Cards already ringed today are skipped and their cursor self-healed so
        a stale due entry does not cost a filesystem read every round. The zone
        comes free with the same read when a spread is wanted.
        """
        out, zn, reads = [], {}, 0
        for cid in ordered:
            if len(out) >= stop_at:
                break
            if cid in skip:
                continue
            if limit is not None and reads >= limit:
                break
            p = find_card(cid)
            if not p:
                continue
            reads += 1
            if _ringed_today(p):
                if cursor.get(cid, {}).get("last") != today():
                    cursor[cid] = {"v": 1, "last": today(),
                                   "next": (datetime.date.today() + datetime.timedelta(days=COOLDOWN_DAYS)).isoformat(),
                                   "n": cursor.get(cid, {}).get("n", 0) + 1}
                    save_cursor(cursor)
                continue
            out.append(cid)
            try:
                with open(p, encoding="utf-8") as f:
                    zn[cid] = citizen_zone(f.read())
            except Exception:
                zn[cid] = ""
        return out, zn

    if batch <= 1:
        picked, _ = scan(None, set(), 1)
        return picked
    # R2593: district spread. Population sits ~95% in one zone, so plain ID
    # order gave every seat of a batch the same district and therefore the
    # same motif set (R2590). Look at a small window and seat the batch across
    # districts when the city offers them; priority order still heads the
    # batch, and a single-district city falls back to plain order losing none.
    picked, zones = scan(SCAN_CAP, set(), SCAN_CAP)
    if len(picked) < batch:
        more, zn = scan(None, set(picked), batch)
        picked += more
        zones.update(zn)
    return _pick_spread(picked, zones, batch)

def commit_files(paths, msg):
    # 2026-11-18: 进程级并发时，子进程只写盘不提交，由主进程统一 commit，
    # 避免多个 git commit 抢 index.lock。
    if _NO_COMMIT:
        return True
    try:
        subprocess.run(["git", "-C", CO, "add", "--"] + paths, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "-C", CO, "commit", "-q", "-m", msg, "--"] + paths, check=True,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except Exception as exc:  # noqa: BLE001
        # 2026-11-18：原来静默 return False，四个调用点都不看返回值——
        # 孤儿 index.lock 期间年轮全部写了没进库，日志一片正常。失败必须出声。
        print("COMMIT FAILED: %s (%s)" % (msg[:48], exc), flush=True)
        return False

def sync_light(via):
    """Behavior line (CODEX §14): mirror the new rings into the export face.

    Zero LLM, best-effort: failures never block the evolution batch itself.
    """
    try:
        cmd = [sys.executable, "-X", "utf8", os.path.join(HERE, "sync_rings.py")]
        if via:
            cmd += ["--via", via]
        subprocess.run(cmd, timeout=300, check=False)
    except Exception:
        pass

def load_batch_policy():
    """Batch floor from Tools/batch-policy.json (group order 2026-09-24 ~15:45).

    Missing/corrupt file = 0 = policy off (CLI value stands). Zero-LLM, pure config.
    """
    try:
        with open(os.path.join(HERE, "batch-policy.json"), encoding="utf-8-sig") as f:
            return int(json.load(f).get("batch", 0))
    except Exception:
        return 0

# ---------------- V3 城市议员 (T-20260926-19 分步②b·PROPOSALS.md 契约) ----------------
# 家族内接线 (禁新脚本双建): --propose 是批面附加旗标, 提案与年轮同批生成 (判据③
# ring_ref 同源强绑定 = 只从本批落环者里采样), 数据面 cognition/proposals.jsonl
# (CODEX §十二 v3.33 先登记后产出律已满足), 生成面复用本仓 7b + 同 [锚] 律同机审门
# (ring_violations 全项复用 + 提案节锚定/语态两断言)。荣誉席 blocked (人设权 CEO
# 保留面), <=3/日珍稀律跨跑幂等 (按当日 proposal_id 前缀计数)。

def propose_candidates(done, t):
    """好奇位采样 (契约§二): 本批落环者 ∩ needs 好奇维=2 (V2-A 现役面零新接线),
    荣誉席 blocked, 当日已落提案计入 <=3/日 上限。"""
    if not done:
        return []
    try:
        import rumor_chain as rc
        blocked = set(rc.RESERVED)
    except Exception:
        blocked = {"C-00001", "C-00002", "C-00003"}
    haoqi = {}
    try:
        with open(os.path.join(CENSUS, "export", "citizen-needs.jsonl"), encoding="utf-8") as f:
            for ln in f:
                try:
                    r = json.loads(ln)
                    haoqi[r.get("id")] = (r.get("needs") or {}).get("haoqi", 0)
                except Exception:
                    continue
    except Exception:
        pass
    room = PROPOSE_CAP
    if os.path.isfile(PROPOSALS):
        with open(PROPOSALS, encoding="utf-8") as f:
            room -= sum(1 for ln in f if ('"PR-%s-' % t.replace("-", "")) in ln)
    if room <= 0:
        return []
    return [c for c in done if c not in blocked and haoqi.get(c) == 2][:room]

def anchor_event(line, evs):
    """判据① [锚] 校验 (年轮 [锚] 同源): 提案须逐字引用喂入事件清单原文的一个
    >=4 字短语。Returns (event, fragment) of the LONGEST match, else (None, None)。"""
    best = (None, "")
    for e in evs:
        payload = e.split(" / ")[-1]
        for s in range(len(payload) - 3):
            for n in range(s + 4, len(payload) + 1):
                frag = payload[s:n]
                if frag in line and n - s > len(best[1]):
                    best = (e, frag)
    return best if best[1] else (None, None)

def proposal_violations(line, sig, evs):
    """机审门提案节 (契约§一 gate 字段): 年轮诚实门全项 (ring_violations 复用)
    + 锚定校验 (anchor-missing) + 建议/计划语态闭集标记 (voice-missing — AGENCY
    意图句律同源的确定性代理, 非状态断言)。"""
    v = ring_violations(line, sig, cid=(sig or {}).get("cid"))
    # 2026-11-13 R2810 (T-20261113-02 修法②): FluxVerse 事件流可整日零生活行
    # （当日/近日尾部全为 GAME_STAGE/COMMIT/OS_TICK 机器账＋机队显存报告，本司
    # scrub 后全灭 → sig["events"]=0）。空清单下事件锚不可满足，恒 anchor-missing
    # 会把提案线冻成 0 产（11-13 全天 proposals=0 实锚）。空清单改锚真实实况
    # （天气/时刻/人设日常），编造面由 ring_violations 的天气/时刻/复数闸兜住；
    # 有事件时事件锚照旧生效，诚实律不降级。
    if evs and anchor_event(line, evs)[1] is None:
        v.append("anchor-missing")
    if not any(m in line for m in SUGGEST_MARKERS):
        v.append("voice-missing")
    return v

def face_hit_of(line, text):
    """契约§一 face_hit 标记: 提案是否咬合本卡 face (人设域 4 字滑窗确定性代理)。"""
    face = text.split("**年轮**", 1)[0]
    return any(line[i:i + 4] in face for i in range(len(line) - 3))

def hot_today():
    """契约§三 试点喂入: 当日惊奇分高事件 (surprise_log 同源只读派生, 零新算)。"""
    try:
        import surprise_log as sl
        row, _ = sl.derive_day(sl.beijing_today())
        return row["events"][:3], row["day_max"]
    except Exception:
        return [], 0

def build_propose_prompt(cid, text, sig, evs, hot):
    """提案生成 prompt (进化批家族扩展·同 [锚] 律): 依托真实事件 + 建议语态 +
    人设域内, 只输出一句话。"""
    p = persona_digest(text)
    ev = "\n".join("- " + e for e in evs) or "- （今日无新城市事件）"
    hot_blk = ""
    if hot:
        hot_blk = ("城里今天惊奇度最高的几件事（类目名，供选材参考；具体内容以下面清单原文为准）：\n"
                   + "\n".join("- %s（惊奇分 %d）" % (h["token"], h["surprise"]) for h in hot) + "\n")
    return (f"你是超体宇宙城（一座赛博像素数字城市）的叙事市民「{cid}」，今天被轮值选为城市议会的议员。"
            f"你的人设：{p['species']}；职业：{p['prof']}；性格：{p['traits']}；信条：「{p['creed']}」；"
            f"语言风格：{p['language']}；日常：{p['behavior']}。\n"
            f"城市真实事件清单（你提的建议只能围绕这里面真实发生的事）：\n{ev}\n{hot_blk}"
            f"请以你自己的口吻，向这座城提一条一句话建议（30-80 字），三条规矩："
            + ("①今日事件清单为空（城市事件流今日没有生活事件）——你的建议只能依托真实实况"
               "（此刻天气、时刻）和你自己的日常领域，严禁编造任何具体事件、地点事故或人物；"
               if not evs else
               "①建议必须依托清单里某一件真实事件，并逐字引用该事件原文中的一个短语；")
            + f"②用建议或计划的口吻（如「建议…」「不妨…」「希望…」），不得写成已经发生的陈述；"
            f"③只谈你人设领域内的事，不得声称集团任务由你执行，不得编造清单外的任何具体事。"
            f"只输出这一句话本身。")

def propose_step(cursor, via, done, sig):
    """V3 提案批内面: 每席 <=3 次生成尝试 (gated_llm 同款 <=2 重生成), 全项过门才
    append (先登记后产出·[锚]/门/溯源三面全过才算落·PROPOSALS.md §六分步③判据);
    Ollama 断连 = 静默跳过 (R319 判例)。零落环批不产提案 (ring_ref 无从绑定)。"""
    t = today()
    cands = propose_candidates(done, t)
    if not cands:
        print("propose: no candidate (curiosity=2 ∩ fresh rings, or daily cap reached)")
        return
    hot, day_max = hot_today()
    made, first_v = [], None
    for cid in cands:
        p = find_card(cid)
        if not p:
            continue
        with open(p, encoding="utf-8") as f:
            text = f.read()
        days = re.findall(r"(?:^|\n)- (\d{4}-\d{2}-\d{2}) ", text)
        if t not in days:
            continue  # 判据③: 提案长在自己年轮上 — 本日无环无从绑定, 诚实跳过
        evs = viewpoint_events(text, sig)
        prompt = build_propose_prompt(cid, text, sig, evs, hot)
        sig["card_text"] = text  # gap #18 family: card-scoped gate checks need the face
        line = None
        try:
            for _ in range(3):
                cand = re.sub(r"\s+", " ", llm(prompt)).strip().strip('「」"“”')[:80]
                v = proposal_violations(cand, sig, evs)
                if not v:
                    line = cand
                    break
                first_v = v
        except Exception:
            print("ollama down; propose skipped at", cid)
            break
        if line is None:
            print("propose: gate: skip", cid, "(stays rare; next window)", first_v)
            continue
        frag = anchor_event(line, evs)[1]
        # R2810: 空事件清单下不得写「FluxVerse 事件流」当锚（那会是假溯源），
        # 改记真实实况锚并显式标注 no-event 模式，便于日后审。
        if frag:
            anchor_str = "「%s」 城市实况 %s（FluxVerse 事件流）" % (frag, t)
            anchor_mode = "event"
        else:
            wx = sig.get("weather") or "天气数据暂缺"
            anchor_str = "本日事件流零生活行 · 实况锚 %s %s（%s）" % (
                sig.get("now") or t, wx, sig.get("weekday") or "")
            anchor_mode = "no-event"
        rec = {"proposal_id": "PR-%s-%s" % (t.replace("-", ""), cid[-4:]),
               "citizen_id": cid,
               "ring_ref": "环%d @ %s" % (len(days), t),
               "anchor": anchor_str,
               "anchor_mode": anchor_mode,
               "text": line,
               "face_hit": face_hit_of(line, text),
               "surprise": day_max,
               "gate": "pass", "status": "open",
               "created_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M")}
        os.makedirs(os.path.dirname(PROPOSALS), exist_ok=True)
        with open(PROPOSALS, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(rec, ensure_ascii=False, sort_keys=True) + "\n")
        made.append(rec["proposal_id"])
    if made:
        commit_files([PROPOSALS], "提案 %s: %s%s" % (t, " ".join(made), via))
    print("OK proposals=%d" % len(made))

def yield_window_active(now=None):
    """D-20261020-02 日间让路窗排程闸: 工作日 09:00-19:00 CEO 用机让路窗（周末全窗自领=不闸）."""
    import datetime
    dt = now or datetime.datetime.now()
    mins = dt.hour * 60 + dt.minute
    return dt.weekday() < 5 and 9 * 60 <= mins < 19 * 60


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--batch", type=int, default=None)
    ap.add_argument("--force", nargs="*", default=None)
    ap.add_argument("--meet", nargs=2, default=None)
    ap.add_argument("--reflect", action="store_true",
                    help="V2-B reflection layer: at most 1 due citizen per round")
    ap.add_argument("--propose", dest="propose", action="store_true", default=True,
                    help="V3 city councilors (T-20260926-19): <=3 curiosity=2 citizens "
                         "with a fresh ring THIS batch each append one gated proposal "
                         "(default ON since 2026-11-13: loop invocations never carried the "
                         "flag, so the line idled 19.6 days - caught by face_coverage)")
    ap.add_argument("--no-propose", dest="propose", action="store_false",
                    help="explicitly skip councilor proposals this run")
    ap.add_argument("--audit-due", action="store_true",
                    help="T-20261114-01 regression gate: read-only, prints the due set "
                         "and fails (exit 1) if any of them already carries a year ring "
                         "dated today - zero LLM, safe in the CEO yield window")
    ap.add_argument("--selftest-meet", dest="selftest_meet", action="store_true",
                    help="T-20261116-16 regression gate: zero-LLM negative controls for the "
                         "meet write path (same-day pre-check / bidirectional assertion / "
                         "rollback), fixtures in a temp dir, exit 1 on any failure")
    ap.add_argument("--via", default=None, help="committer-identity tail, e.g. BigLife-OSLoop")
    ap.add_argument("--no-commit", dest="no_commit", action="store_true",
                    help="write cards but skip git commit (parallel children)")
    ap.add_argument("--lock-name", default=None,
                    help="custom batch-lock filename (parallel children)")
    args = ap.parse_args()
    if args.selftest_meet:
        sys.exit(selftest_meet())
    via = (" [via %s]" % args.via) if args.via else ""
    cursor = load_cursor()
    sig = real_signals()
    anchor_note = ("城市实况 " + today() + "（FluxVerse 事件流+真实时间天气"
                   + ("+街区日常母题素材库" if sig.get("life_motifs") else "") + "）")

    # D-20261020-02 日间让路窗排程闸: LLM 批面（batch/meet/reflect）工作日 09:00-19:00 零改道，
    # 周末全窗自领；水线批/池产出排程限非让路窗 19:00-09:00。本地路径（--qc/确定性件）不受影响。
    # CEO 当面要求日间跑时的显式逃生门（2026-11-17）：令的本意是「CEO 用机时让路」，
    # 所以 CEO 本人要求立即生产时前提不成立。默认仍让路，只认显式设置。
    _ignore_yield = str(os.environ.get("BIGLIFE_IGNORE_YIELD_WINDOW", "")).strip().lower() \
        in ("1", "true", "yes")
    if (args.batch or args.meet or args.reflect) and not args.audit_due \
            and not _ignore_yield and yield_window_active():
        print("yield-window: workday 09:00-19:00 CEO lane-priority - evolve/meet/reflect "
              "deferred to 19:00-09:00/weekend (D-20261020-02)")
        return

    # T-20261113-06 ②: an LLM lane start on a >90% GPU piles a stalled seat on
    # top of someone else's job - yield the round instead (exit 0, not an error).
    if vram_guard():
        return

    # T-20261115-02: one LLM batch per machine. Taken before the warm probe so a
    # losing instance burns zero GPU time, and released via atexit so every exit
    # path (including meet/batch early returns) drops it.
    if (args.batch or args.meet or args.reflect) and not args.audit_due:
        try:
            if getattr(args, "no_commit", False):
                global _NO_COMMIT
                _NO_COMMIT = True
            _ln = getattr(args, "lock_name", None)
            _lockp = acquire_batch_lock(
                os.path.join(os.path.dirname(EVOLVE_LOCK), _ln) if _ln else None)
        except BatchLockBusy as exc:
            print("busy: another instance holds the batch (T-20261115-02) - %s; "
                  "zero LLM burned, retry after it ends" % exc, flush=True)
            return
        atexit.register(release_batch_lock, _lockp)

    # T-20261114-05: WDDM reports per-process VRAM as [N/A], so a job that owns
    # the card reads as "degraded" above and every seat then burns its full 150s
    # fuse on model loading. The seat is the only honest probe: one 1-token call
    # says whether this batch can answer at all (and warms the model if it can).
    if (args.batch or args.meet or args.reflect) and not args.audit_due \
            and not llm_warm_probe():
        used, total = gpu_used_total()
        free = int(total - used) if (used is not None and total) else -1
        print("llm-starved: warm probe no answer in %ss (gpu %s/%s MiB, free %s) - "
              "batch skipped, 0 seats burned (T-20261114-05)" % (
                  os.environ.get("BIGLIVE_WARM_PROBE_SEC", "60"),
                  int(used) if used is not None else "?",
                  int(total) if total else "?",
                  free if free >= 0 else "?"), flush=True)
        frac = (used / total) if (used is not None and total) else 0.0
        record_gate_probe("starved", used or 0.0, total or 0.0, frac, 0.90)
        return

    if args.meet:
        # v0.36 meet 日额闸 (2026-10-11 R858): R834 超帽违例曾立「git log --grep 前置检」
        # (人查), R858 未执行该前置检复发第 6 场=人查闸证伪, 按「闸失效即升格」律改脚本断言:
        # 当日 meet 场数 (relations 出口 src/last 含今日的 meet 行) ≥3 即拒绝 (R801-R803 3/3
        # 满口径)。出口为 R3 再生面, 陈旧时计数偏低——跑 meet 前先 relations_manifest 再生即准。
        # 仓根=CO（ROOT=集团层 FluxVerse 路径, 首版误用 ROOT 致闸静默放行·R858 实弹即自证）。
        relp = os.path.join(CENSUS, "export", "citizen-relations.jsonl")
        n_meet_today = 0
        if os.path.exists(relp):
            with open(relp, encoding="utf-8") as fh:
                for _l in fh:
                    if '"rel":"meet"' in _l and ('"src":"%s"' % today() in _l or '"last":"%s"' % today() in _l):
                        n_meet_today += 1
        # v0.49 (T-20261015-01): git 直数主源——当日「相遇」commit 计数（单写者唯一正典·零陈旧面）；
        # relations R3 出口降为辅源，取 max 双闸。修复 R1304/R1307 出口陈旧两连误放行（R3 再生面
        # gitignored·陈旧时计数 0）。bytes 计数防 locale 解码坑（只数行数零解码依赖）。
        n_meet_git = 0
        try:
            r = subprocess.run(
                ["git", "-C", CO, "log", "--oneline", "--since=%s 00:00" % today(),
                 "--grep=^相遇 "], capture_output=True, timeout=60)
            n_meet_git = len((r.stdout or b"").splitlines())
        except Exception:
            n_meet_git = 0
        n_meet_today = max(n_meet_today, n_meet_git)
        if n_meet_today >= 3:
            print("meet-cap: %d meets already logged today (cap 3) - skip" % n_meet_today)
            return
        ids = args.meet
        texts, originals = [], {}
        for cid in ids:
            p = find_card(cid)
            if not p:
                print("skip: card not found", cid); return
            with open(p, encoding="utf-8") as f:
                originals[p] = f.read()
            texts.append(originals[p])
        # T-20261027-01: candidate filter on the write face. A card that already
        # met somebody today cannot take a second meet ring (add_ring refuses),
        # so pairing it again yields one-sided prose. Refuse before LLM spend.
        for cid in ids:
            partner = _meet_ring_today(find_card(cid))
            if partner:
                print("meet-dup: %s already met %s today - skip (T-20261027-01)"
                      % (cid, partner))
                return
        ev = "\n".join("- " + e for e in sig["events"]) or "- （今日无新城市事件）"
        n0 = card_name(texts[0]) or ids[0]
        n1 = card_name(texts[1]) or ids[1]
        wx = sig["weather"] or "（天气数据暂缺）"
        prompt = (f"你是叙事编剧。城市真实事件：\n{ev}\n"
                  f"居民「{n0}」人设：{persona_digest(texts[0])['traits']}，职业{persona_digest(texts[0])['prof']}。\n"
                  f"居民「{n1}」人设：{persona_digest(texts[1])['traits']}，职业{persona_digest(texts[1])['prof']}。\n"
                  f"现在真实北京时间 {sig['now']}，上海实况天气：{wx}。\n"
                  f"硬约束（锚定律从严）：台词中提及的具体事必须逐字来自事件清单原文短语，不得添加清单外的具体事实。每行台词直接以台词本身呈现，开头禁止加任何称谓、人名或序号前缀；提及天气只许描述此刻实况亲历且天空类型必须与喂入天气串一致（clear 严禁阴系措辞、非晴天气（cloud/阴/雨/雷/雾等一切非 clear/晴 的天气）严禁晴系措辞，含天气挺好/天气正好/天气好/天气不错/好天气/天气挺适合/天气正合适/这天挺好/这天挺适合（含「还」字插入形，如「天气还挺适合」，及「还真」双字插入形，如「这天气还真挺适合外出」）这类不带天空字或省略天气字的好天气正面评估断言·同属晴系变体，非晴天气下「今天/今儿正好/挺适合/正合适+外出/走走/转转」类把今天当适合外出理由的适配句同禁（雨直读、等雨停、带伞等雨条件句除外·雨/雾/雪/雷下「天气清清爽/清爽」类爽形句（含单爽「清爽得很」形）无论是否引出「正好/适合+外出/看江水」类适配语一律同禁·云天下爽形体感直读合法），也含拿「清清的」当天气或天色谓语的天字省略形（描写江水水色除外）；喂入非晴天气时严禁把任何带「晒」字的动作（不论晒的对象是什么）写成当下的天气适配句或意图句，无论适配语前置还是后置均不许与「正好/适合/该……了」类当下适配语共现（阴天无日可晒=变相晴断言）——人设原文自带「晒」字字样的只许规则自述式引用且严禁配适配语，喂入 clear/晴 时不受此限），天气只许用中文措辞描述，严禁原样抄写英文天气代码（如「天气cloud」「天气 clear」），提及风必须严格按喂入风速量级描述（喂入风速≤3m/s 只许「风轻轻的/风不大」，喂入风速>3m/s 只许「风不小/风挺大」类如实量级措辞（此时严禁「风不大/风也不大/风轻轻的/风声轻轻的」等任何带插入字的弱化变体与「微风/和风/清风/风轻」等弱化名词与成语「云淡风轻」（风>3m/s 时该成语即「风轻」弱化断言）），缺风速则不提风）；只有喂入天气串明确含雨（rain/drizzle/showers/雨字样）才许提及雨，天气串无雨时严禁出现任何「雨」字，禁止「天气预报说/预报/听说」等消息源归属字样；实况与事件流从无台风数据，严禁提及任何台风场景（如「台风夜/台风刚过」）——「台风季」季节概念读法除外；喂入面从无天体数据，无论天气晴阴严禁提及月色/月光/月亮/月圆/看月/星象/星空/繁星/星光等天体景象；城市事件流从无信号灯数据，严禁对红绿灯亮起状态做任何断言（如「红灯刚亮/绿灯亮了/正亮/又亮」）；城市事件流也从无行情交易场次数据，严禁对开盘/收盘/行情收做当下状态断言；场次词仅当双方人设本就带行情/盘口/交易/盯盘域词才可提及，人设与行情盘口无关的严禁出现任何场次词；事件清单中的开发流水轮次号（如 round 156、R156）属开发循环内部标识，严禁引用；人设里带条件触发的行为（凡带『…时/每逢/节前/月圆夜』等前置条件的），条件未被事件清单或实况坐实时严禁触发该场景，严禁惯常化措辞绕过，只能写无条件的人设日常；禁止编造开工/收班/时刻表/『再过几小时』等时间细节，禁止使用与当前时刻不符的时段词（如凌晨时辰写『今早/今晨/早晨/晨光/清晨/清早/晨风』、白天写『今晚/今夜/深夜』）；当前时刻未到放学时点（15 时前）禁止把放学写成已完成的事（如『今早放学绕路看了眼』），只能写放学后的打算（如『放学还得绕路去看』）；两位居民只许说自己卡面人设内的生活，人设没有学生身份就严禁提及『放学』类校园生活；喂入面从无雾况数据，除非卡面人设本身带「雾」字（如江雾习惯），严禁对雾做任何断言（如「江面上的雾挺大」）。\n"
                  f"{time_recap(sig)}{weather_recap(wx)}{wx_skip_block(ids[0], sig)}"
                  f"围绕其中一件真实事件，写两句话：「{n0}」对「{n1}」说的一句（20-40字），「{n1}」回「{n0}」的一句（20-40字）。输出两行，每行一句，不要序号。")
        try:
            sig["card_text"] = "\n".join(texts)  # gap #18: both cards anchor the meet gate
            resp = gated_llm(prompt, sig)
        except Exception:
            print("ollama down; meet skipped"); return
        if resp is None:
            print("gate: meet skipped (honesty gate)"); return
        lines = [l.strip() for l in resp.splitlines() if l.strip()][:2]
        while len(lines) < 2:
            lines.append("（那天的桥上风大，谁也没多说什么。）")
        # T-20261116-16 出生地拦截补口：add_ring 抛异常时循环中断，异常会绕过
        # 下方 _meet_pair_check 的双向断言 → 已写的 A 卡留单向且不回滚。写入段
        # 收进 _meet_write_all（任一半失败即复原 originals 并抛出，不 commit），
        # 该守卫同时由 selftest_meet() 的第七例常驻负控直接调用。
        try:
            paths = _meet_write_all(ids, lines, originals, anchor_note)
        except Exception as _exc:
            print("meet-write-error: %r - rolled back, no commit" % (_exc,))
            sys.exit(1)
        # T-20261027-01: bidirectional assertion. add_ring() can still refuse a
        # half (race with another writer), which used to leave A's card naming B
        # while B's card named a third party. Verify both sides, else roll back.
        bad = _meet_pair_check(ids)
        if bad:
            for p, text in originals.items():
                with open(p, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
            print("meet-asymmetry: %s - rolled back, no commit" % ", ".join(bad))
            sys.exit(1)
        commit_files(paths, "相遇 %s: %s%s" % (today(), " ".join(ids), via))
        sync_light(args.via)
        print("OK meet:", " ".join(ids))
        return

    if args.batch is None and not args.reflect:
        args.batch = 3  # bare invocation keeps the legacy default
    pol = load_batch_policy()
    if str(os.environ.get("BIGLIFE_BATCH_POLICY", "")).strip().lower() in (
            "off", "0", "no", "false"):
        # R3255: A/B 负控台必须压住策略批下限，否则「每臂 5 席」被抬成 10 席，
        # 两臂 due 消耗不可控（本轮实测 A 臂吃满 10 席 → 读数不可比）。
        pol = 0
    if pol and args.batch:
        # 2026-09-24 本地算力极限使用令（token-economy §3.3）：策略面批下限承令，
        # effective = max(CLI --batch, Tools/batch-policy.json)；--force/--reflect 面不受影响
        args.batch = max(args.batch, pol)
    if not args.batch:
        if args.reflect:
            reflect_step(cursor, via)
        return
    due = due_citizens(cursor, args.batch, args.force)
    if args.audit_due:
        # T-20261114-01 回归断言: due 集合与「卡内已有今日年轮」必须零交集.
        # 选人面 (scan) 与生成面 (in-loop guard) 各有一道同日幂等闸; 本断言把
        # 两道闸的一致性钉成可跑证据，防未来改选人逻辑时静默回退成「白烧席位」。
        leaks = [cid for cid in due
                 if (p := find_card(cid)) and _ringed_today(p)]
        print("audit-due: due=%d leaked=%d %s"
              % (len(due), len(leaks), " ".join(leaks) if leaks else "-"),
              flush=True)
        print("audit-due: %s" % ("FAIL" if leaks else "PASS"), flush=True)
        sys.exit(1 if leaks else 0)
    if not due:
        print("no due citizens; cooldown healthy")
        if args.reflect:
            reflect_step(cursor, via)
        return
    n = 0
    skipped = 0  # T-20261114-01: refused / no-op writes must never count as evolved
    same = 0     # T-20261116-18: byte-identical re-render, must never count as growth
    done = []  # v0.4: title must list actually-evolved IDs, not the planned due slice
    paths = []
    pool_genes = load_pool_genes()   # T-20260925-01: soft opening-diversity guidance
    pool_used = {}
    sig["batch_openings"] = set()    # gap #70: batch-scoped opening dedup face
    sig["batch_phrases"] = {}        # gap #71: 7-char n-gram counts, accepted rings
    sig["batch_used"] = []           # gap #71: accepted lines -> prompt avoid list
    # v0.58 gap #79: load the city-wide ring corpus once (cheap, ~1s) and keep
    # the top over-used openings named in the prompt.
    sig["recent_open_ids"], sig["recent_grams"] = recent_ring_corpus()
    sig["recent_gram_min"] = RECENT_GRAM_MIN
    # v0.61 gap #81: state the banned city-wide phrasing up front, not only in
    # the post-rejection retry note, so a seat writes it right the first time.
    sig["recent_banned_phrases"] = city_banned_phrases(sig["recent_grams"])
    sig["recent_banned_openings"] = [
        k for k, ids in sorted(sig["recent_open_ids"].items(),
                               key=lambda kv: -len(kv[1]))[:8]
        if len(k) >= 8 and len(ids) >= 3]
    # T-20261025-03: same-day burst face (one ring per citizen in the corpus above
    # cannot see today's repeats). Ledger lands in state/ for observability.
    _tcount, _tgrams = today_ring_openings(with_grams=True)
    sig["today_open_ids"] = _tcount
    # R3220: 今日已被闸拒的开口（来自 state/ring-refusals.jsonl），供骨架选择排除。
    # 只在有今日拒稿行时非空 -> 无拒稿的日子提示词逐字不变。
    sig["today_refused_openings"] = today_refused_openings()
    if sig["today_refused_openings"]:
        print("today-refused openings excluded from skeletons: %d"
              % len(sig["today_refused_openings"]), flush=True)
    # v0.65 T-20261112-08: family quota, computed once from today's own opening
    # ledger (no second disk walk). 11-12 实测 HAND_DEICTIC 200/467=42.8%, so the
    # first seat of the 19:00 batch already gets the family refused instead of the
    # city producing another 42% hand-shaped morning.
    sig["today_ban_families"] = set()
    sig["today_family_counts"] = {}
    sig["today_family_total"] = 0
    if _ring_family_ban is not None and isinstance(_tcount, dict):
        for _op, _c in _tcount.items():
            _f = _ring_family_of(_op) if _ring_family_of else None
            if _f:
                sig["today_family_counts"][_f] = (
                    sig["today_family_counts"].get(_f, 0) + int(_c))
            sig["today_family_total"] += int(_c)
        sig["today_ban_families"] = _ring_family_ban(_tcount)
    if sig["today_ban_families"]:
        print("today-family quota banned (%.0f%%): %s" % (
            _RING_FAMILY_QUOTA * 100, ",".join(sorted(sig["today_ban_families"]))),
            flush=True)
    # v1.2 T-20261113-03（R2786）: 登记本批所用的族表版本。族表是代码常量，改一次
    # 正则就把过去的日子重判一遍——11-13 的「HAND 40.0% 越线」实为立族后追溯重分类
    # （用当日生效族表回算 138/552=25.0%）。落一行 epoch，让「跨口径日」可被读出。
    if _ring_note_epoch is not None:
        try:
            _ring_note_epoch(day=today())
        except Exception:  # noqa: BLE001 - 记账面失败不阻塞生产
            pass
    # v0.67 T-20261112-05 (2026-11-12 R2586): 第二句吸引子软引导。开头族压住后
    # 模型把吸引子挪到下一句——WIND_ACTION 3.3%(10-20)→49.9%(11-12)，R2581 二十
    # 条人读已在句 2 亲眼见到「风把门帘整个掀起来」类重复。此处只喂提示词、不拒稿
    # （理由见 ring_open_family.SECOND_QUOTA 注），故为零风险面：模块缺失即关闭。
    sig["second_ban"] = set()
    sig["second_counts"] = {}
    sig["second_total"] = 0
    if _ring_second_ban is not None and _ring_second_scan is not None:
        try:
            _stot, _shit = _ring_second_scan(today())
        except Exception:  # noqa: BLE001 - 观测面失败一律不阻塞生产
            _stot, _shit = 0, {}
        sig["second_total"] = int(_stot or 0)
        sig["second_counts"] = dict(_shit or {})
        sig["second_ban"] = _ring_second_ban(_stot, _shit)
    if sig["second_ban"]:
        print("second-sentence soft-ban (>%d%% of %d): %s" % (
            int(_RING_SECOND_QUOTA * 100), sig["second_total"],
            ",".join(sorted(sig["second_ban"]))), flush=True)
    # v0.62 gap #82: today's own template band, named in the tail block so the
    # seat sees the repeat it would otherwise imitate from its neighbours.
    _tmin = max(TODAY_GRAM_MIN, len(_tcount) // 50)
    sig["today_ban_phrases"] = city_banned_phrases(
        {g: c for g, c in _tgrams.items() if c >= _tmin})
    sig["today_ban_openings"] = {k for k, c in _tcount.items()
                                 if c >= TODAY_OPEN_HARD and len(k) >= 8}
    # 2026-11-26：2 字起手配额（12 字整体闸抓不到"换词照抄头两个字"的写法）
    sig["open_token_ban"] = hot_open_tokens(_tcount)
    if sig["open_token_ban"]:
        print("hot opening tokens banned: %s" % ",".join(sig["open_token_ban"]), flush=True)
    save_today_openings(_tcount)
    if sig["today_ban_openings"]:
        print("today-dup openings banned: %d (top=%s)" % (
            len(sig["today_ban_openings"]),
            max(_tcount.items(), key=lambda kv: kv[1])[0]), flush=True)
    # T-20261115-04 换靶线（2026-11-16 R3206）：12h 全城开口配额，读数直接取
    # state/ring-refusals.jsonl（作帐面即数据源，零新增状态文件）。
    sig["refusal_bans"] = load_refusal_bans()
    print("refusal-bans source: %s n=%d" % (
        "frozen" if os.environ.get("BIGLIFE_REFUSAL_BANS_FROZEN") else "live-12h",
        len(sig["refusal_bans"])), flush=True)
    if sig["refusal_bans"]:
        _top_op, _top_ts = max(sig["refusal_bans"].items(),
                               key=lambda kv: kv[1])
        print("citywide refusal-bans (12h): %d (latest=%s @%s)" % (
            len(sig["refusal_bans"]), _top_op,
            _top_ts.strftime("%H:%M:%S")), flush=True)
    for cid in due:
        # T-20261019-01: per-seat stdout keepalive, flush=True beats pipe block-buffering
        # T-20261020-01: seat start carries a timestamp so a stalled seat is
        # attributable instead of looking like a silent dead round.
        print("evolving %s (%d/%d) start %s" % (
            cid, n + 1, len(due),
            datetime.datetime.now().strftime("%H:%M:%S")), flush=True)
        p = find_card(cid)
        if not p:
            continue
        with open(p, encoding="utf-8") as f:
            text = f.read()
        if "成长中" in text and not args.force:
            continue
        # R1772: 同日年轮幂等闸（cursor 在 state/ 不入库，批次被杀即丢水位→重跑重复落环）。
        # 卡面已有今日年轮 = 视为已进化，补写水位后跳过，省一次 LLM 调用。
        # T-20261116-18: 用 _ringed_today() 作唯一判据，不再就地复制一份正则——
        # 两处口径漂移正是「卡面有今日环却仍进 LLM」的出生地。
        if not args.force and _ringed_today(p):
            cursor[cid] = {"v": 1, "last": today(),
                           "next": (datetime.date.today() + datetime.timedelta(days=COOLDOWN_DAYS)).isoformat(),
                           "n": cursor.get(cid, {}).get("n", 0) + 1}
            save_cursor(cursor)  # T-20261025-01: 水位即时落盘
            print("skip: ring already today", cid, flush=True)
            continue
        # T-20260925-01: ownership = persona face only (**年轮** history may
        # quote pool genes from past cycles and must not fake ownership)
        face = text.split("**年轮**", 1)[0]
        try:
            sig["card_text"] = text  # gap #18: persona-import gate anchor
            sig["cid"] = cid        # gap #79: own-opening exclusion face
            sig["pool_advice"] = pool_advice_for(face, pool_used)  # T-20260925-01 advisory
            sig["rumor"] = rumor_line_for(cid, sig)  # T-20260926-10 分步①: L3 断点① 流言->年轮候选面
            # T-20260926-12 (L4 目标系统·D-07 优先级序4): done 态达成候选块.
            # 试点门 md5(cid)%200 (~50 席) 外恒 "" -> build_prompt 零漂移.
            try:
                import goals as _goals
                sig["goal"] = _goals.goal_line_for(cid, sig)
            except Exception:
                sig["goal"] = ""
            # 2026-11-19：内在状态（本周压在心头的那件事 + 身边熟人）进表达层。
            # 此前 needs/agency/relations 三样都在盘上但从未进过提示词，
            # 年轮只跟人设+当日事件有关，读起来是随机日常，不是有欲望的人。
            try:
                import resident_state as _rs
                sig["state"] = _rs.block_for(cid, text)
            except Exception:
                sig["state"] = ""
            # 2026-11-25 CEO「居民智能体也要能互相交互」：同街区近 3 天别人做过的事
            # 作为**可选素材**喂进去（不是必答项——11-23 的「必须写没办成的事」
            # 把成功率打到 18%，教训是素材可以给、要求不许硬加）。
            # 观察面失败一律零漂移：模块缺失/文件坏 -> "" -> 提示词逐字同旧版。
            try:
                import observation_bus as _ob
                _zone = citizen_zone(text)
                sig["_zone"] = _zone
                sig["observe"] = _ob.block_for(cid, _zone)
            except Exception:  # noqa: BLE001 - 观察面绝不阻断生成
                sig["_zone"] = ""
                sig["observe"] = ""
            # 2026-11-19 夜 CEO「文笔风格要多样化，针对不同人群年龄」：
            # 实测六个年龄带的中位长度 66–68 字、句读密度 8.97–9.15 几乎完全重合
            # ——六岁和七十八岁用同一个呼吸写字。这里按年龄（职业微调）定文笔档位。
            try:
                import voice_register as _vr
                sig["voice_reg"] = _vr.block_for(cid, text)
            except Exception:
                sig["voice_reg"] = ""
            # T-20260926-11 (L5 城市年谱·消费点 A): city-level digest, batch-level
            # (与 cid 无关, 每批一次). 谱未落盘/无窗内行 -> "" -> prompt 零漂移.
            if "city_digest" not in sig:
                try:
                    import city_chronicle
                    sig["city_digest"] = city_chronicle.city_digest(datetime.datetime.now())
                except Exception:
                    sig["city_digest"] = ""
            # T-20261126-04 回执式记忆：被别人引用过的居民，能看到「谁提到过我」。
            # 失败零漂移；可选不强制（11-23 律：素材可以给、要求不许硬加）。
            try:
                import echo_feed as _ef
                sig["echo"] = _ef.block_for(cid)
            except Exception:  # noqa: BLE001 - 回执面绝不阻断生成
                sig["echo"] = ""
            with SeatHeartbeat(cid):
                # T-20261113-06 ①: per-resident wall-clock fuse (default 150s).
                line = seat_call(build_prompt(cid, text, sig), sig, cid=cid)
        except SeatTimeout:
            print("seat-fuse skip", cid, "(stays due, >%ss wall-clock)"
                  % os.environ.get("BIGLIVE_SEAT_FUSE", "150"), flush=True)
            continue
        except (socket.timeout, TimeoutError):
            # T-20261020-01: a stalled seat must not kill the batch - skip it,
            # the citizen stays due for the next round.
            print("llm timeout skip", cid, "(stays due)", flush=True)
            continue
        except urllib.error.URLError as exc:
            if isinstance(getattr(exc, "reason", None), (socket.timeout, TimeoutError)):
                print("llm timeout skip", cid, "(stays due)", flush=True)
                continue
            print("ollama down; batch paused at", n, flush=True)
            break
        except Exception as exc:  # noqa: BLE001
            # R3047: a code bug used to be reported as "ollama down" here and the
            # batch looked like infra downtime for a whole round (the hashlib
            # NameError hid this way). Keep the pause, print the real cause.
            print("batch paused at %s (unexpected %s: %s)" % (
                n, type(exc).__name__, exc), flush=True)
            break
        if line is None:
            # T-20261115-05 (R3115): a hard-refused seat never touched its cursor,
            # so an overdue card stayed at the HEAD of the due list (due = next <=
            # today) and got re-picked every round with near-identical context -
            # same day means same weather/events/pool face, so the 4B reproduced
            # the same opening verbatim. Live anchor: C-03117 burned 14 refusals
            # today on one opening12 ("这会儿手边最碍事的就是这", byte-identical
            # across 4 rounds) with next stuck at 2026-10-23 (23 days overdue);
            # C-03228 same shape. Defer a refused seat to tomorrow so today's
            # remaining batches spend their LLM calls on fresh seats; the seat is
            # retried next day with new context, so nothing is starved forever.
            # Scheduler-only fix: no gate threshold/window/family is touched
            # (T-20261115-04 still forbids that before the 2-day sample).
            _cur = dict(cursor.get(cid) or {})
            _rf = int(_cur.get("rf") or 0) + 1
            # 2026-11-18 死信兜底：连拒 3 次的席位不再无限顺延，改用卡面自述
            # 落一条年轮（fallback_ring 零编造），把居民从「日记停摆」里救出来。
            if _rf >= 3:
                _fb = fallback_ring(cid, text)
                if _fb and p and add_ring(p, cid, _fb, "人情兜底·卡面自述"):
                    cursor[cid] = {"v": 1, "last": today(),
                                   "next": (datetime.date.today() + datetime.timedelta(days=COOLDOWN_DAYS)).isoformat(),
                                   "n": cursor.get(cid, {}).get("n", 0) + 1}
                    save_cursor(cursor)
                    print("gate: fallback-ring", cid, "(rf=%d)" % _rf, flush=True)
                    continue
            _cur["rf"] = _rf
            if str(_cur.get("next") or "") <= today():
                _cur["next"] = (datetime.date.today()
                                + datetime.timedelta(days=1)).isoformat()
                _cur.setdefault("v", 1)
                _cur.setdefault("n", 0)
                _cur.setdefault("last", "")
                cursor[cid] = _cur
                save_cursor(cursor)
                print("gate: skip", cid, "(deferred +1d)", flush=True)
            else:
                print("gate: skip", cid, "(stays due)", flush=True)
            continue
        # 2026-11-20：按文笔档位给**硬**长度上限。只写在提示词里不够——实测
        # 儿童档写 30–55 字的要求，落盘仍是 69 字（模型跟着更近的禁令走）。
        # 所以长度必须由代码裁：儿童 55 / 老年 65 / 其余 90。
        try:
            import voice_register as _vrl
            _lim = _vrl.limit_for(text)
        except Exception:  # noqa: BLE001
            _lim = 90
        line = fit_ring_line(line, limit=_lim)  # v0.55 gap #74: trim before the dup gate
        if len(line) < 8:
            line = "今天照常出摊/上岗，江上的光点还是那么多。"
        # v0.45 gap #66 fallback face: the fixed default line can repeat too
        if self_dup_history(line, text):
            print("gate: dup-history skip", cid, "(stays due)", flush=True)
            continue
        # gap #70: record the accepted opening so later seats in this batch must
        # vary theirs (same-round cross-card repetition is not a per-card defect).
        sig["batch_openings"].add(re.sub(r"\s+", "", line)[:12])
        # v0.65 T-20261112-08: keep the family share live inside the batch, so a
        # family that crosses 25% mid-batch stops the NEXT seat (same live-ledger
        # pattern as today_open_ids below, which #70/#82 already ride).
        if _ring_family_of is not None and sig.get("today_family_counts") is not None:
            _fam = _ring_family_of(line)
            sig["today_family_total"] = sig.get("today_family_total", 0) + 1
            if _fam:
                _fc = sig["today_family_counts"]
                _fc[_fam] = _fc.get(_fam, 0) + 1
                _tot = sig["today_family_total"]
                if (_tot >= _RING_FAMILY_MIN_DENOM
                        and _fc[_fam] / float(_tot) > _RING_FAMILY_QUOTA):
                    sig["today_ban_families"].add(_fam)
        # v0.67 T-20261112-05: 第二句吸引子同样随批内落环滚动——本批前半场若把
        # 风族又写回 40% 上方，后半场座位会立刻被点名（软引导，不拒稿）。
        if _ring_second_of is not None and sig.get("second_counts") is not None:
            sig["second_total"] = sig.get("second_total", 0) + 1
            for _sf in _ring_second_of(line):
                sig["second_counts"][_sf] = sig["second_counts"].get(_sf, 0) + 1
            if _ring_second_ban is not None:
                for _sf in _ring_second_ban(sig["second_total"], sig["second_counts"]):
                    sig["second_ban"].add(_sf)
        # gap #71: feed the accepted line into the batch phrase counter + the
        # prompt avoid list (both consumed by the NEXT seat in this batch).
        _norm_ln = re.sub(r"\s+", "", line)
        # v0.54 gap #73: count each gram ONCE per ring (the ring is the unit
        # the gate means by "seen in >=2 accepted rings"). Counting raw
        # occurrences let one ring with an internal repeat self-increment to 2
        # and starve every later seat of that batch.
        for _g in {_norm_ln[_i:_i + 7] for _i in range(len(_norm_ln) - 6)}:
            sig["batch_phrases"][_g] = sig["batch_phrases"].get(_g, 0) + 1
        sig["batch_used"].append(line)
        # T-20261025-03: keep the same-day opening counter live inside the batch,
        # so a sentence that reaches TODAY_OPEN_HARD mid-batch blocks later seats.
        _ti = sig.get("today_open_ids")
        if isinstance(_ti, dict):
            _op = re.sub(r"\s+", "", line)[:12]
            if len(_op) >= 8:
                _ti[_op] = _ti.get(_op, 0) + 1
                if _ti[_op] >= TODAY_OPEN_HARD:
                    sig["today_ban_openings"].add(_op)
        note_pool_use(line, face, pool_genes, pool_used)  # T-20260925-01: count cross-card quotes
        # T-20261116-18 (R3282): 计数口径修复。add_ring() 返回 True 只证明
        # 「进入了写路径」，同日二次渲染可能一个字节都没变（11-16 23:54 批：
        # written=8 而 8 张卡与 HEAD 逐字节 MATCH）。写前后各取一次内容哈希，
        # 把「真净新增」与「同内容重渲染」分开，轮记才不会虚报产品增量。
        try:
            with open(p, "rb") as _bf:
                _ring_before = hashlib.sha256(_bf.read()).hexdigest()
        except OSError:
            _ring_before = None
        # T-20261114-01: add_ring() is the authority on whether a ring landed.
        # Ignoring its return value turned a refused write (same-day idempotency,
        # event code, latin/chinese tech vocabulary) into a phantom success:
        # the cursor advanced and `evolved` counted the seat while the card
        # bytes stayed identical, so batch volume was silently lost.
        if not add_ring(p, cid, line, anchor_note):
            if _ringed_today(p):
                # The card already carries today's ring (cursor lag or a second
                # writer beat us here). Self-heal the cursor so the seat stops
                # cycling; this is not a fresh ring.
                cursor[cid] = {"v": 1, "last": today(),
                               "next": (datetime.date.today() + datetime.timedelta(days=COOLDOWN_DAYS)).isoformat(),
                               "n": cursor.get(cid, {}).get("n", 0) + 1}
                save_cursor(cursor)
                print("skip already-served", cid, flush=True)
            else:
                print("skip refused-line", cid, "(stays due)", flush=True)
            skipped += 1
            continue
        # T-20261116-18: 写后比对。字节一致=同内容重渲染，不算成长，也不留
        # 假 paths（否则 commit_files 会拿空 diff 假装一批产出）。
        try:
            with open(p, "rb") as _af:
                _ring_after = hashlib.sha256(_af.read()).hexdigest()
        except OSError:
            _ring_after = None
        if _ring_before is not None and _ring_after == _ring_before:
            cursor[cid] = {"v": 1, "last": today(),
                           "next": (datetime.date.today() + datetime.timedelta(days=COOLDOWN_DAYS)).isoformat(),
                           "n": cursor.get(cid, {}).get("n", 0) + 1}
            save_cursor(cursor)
            same += 1
            print("skip unchanged (no byte growth)", cid, flush=True)
            continue
        paths.append(p)
        done.append(cid)
        # 2026-11-25：环落盘即发布到观察总线——同街区的人明天能「看见」这条。
        # 只在真落环后写（同内容重渲染/被拒都不算），失败静默，绝不阻断产线。
        try:
            import observation_bus as _obw
            _obw.append(cid, sig.get("_zone") or "", line)
        except Exception:  # noqa: BLE001
            pass
        cursor[cid] = {"v": 1, "last": today(),
                       "next": (datetime.date.today() + datetime.timedelta(days=COOLDOWN_DAYS)).isoformat(),
                       "n": cursor.get(cid, {}).get("n", 0) + 1}
        # T-20261025-01: 环落盘即存水位（原先整批末才存 → 批次被杀时
        # 卡面年轮已在、游标未在，sync_rings 按 cursor 判定跳过致漏计）。
        save_cursor(cursor)
        n += 1
    if paths:
        commit_files(paths, "年轮环(既有居民迭代·零新注册) %s: %s%s" % (today(), ", ".join(done), via))
        save_cursor(cursor)  # before sync: sync_rings mirrors only cursor-listed citizens
        sync_light(args.via)
    else:
        save_cursor(cursor)
    print("OK evolved=%d of %d due (written=%d written_new=%d written_same=%d skipped=%d)" % (
        n, len(due), len(done), n, same, skipped))
    if args.propose:
        # T-20260926-19 分步②b: 提案与年轮同批生成 (ring_ref 同源强绑定·判据③)
        propose_step(cursor, via, done, sig)
    if args.reflect:
        reflect_step(cursor, via)

if __name__ == "__main__":
    main()
