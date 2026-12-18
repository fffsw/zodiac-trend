#!/usr/bin/env python3
"""Write the v2 report page, README/observations updates and the v2 archive index.
Idempotent: rewrites the v2 files only, never v1 artifacts."""
import json, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / 'observations'
sel = json.loads((OBS / '2026353-candidate-v2.json').read_text(encoding='utf-8'))['selection']
rec = json.loads((OBS / '2026353-reforecast-v2.json').read_text(encoding='utf-8'))
st = rec['statistics']
cr = st['identity_class_rates']; k7 = st['after_previous_K7']; s3 = st['streak_ge3_vs_streak_1']
gp = st['absent_appear_rate_by_gap_four_code']['all']
ex = rec['expected_identities_hit']; sb = rec['exact_uniform_structural_baseline']
bt = rec['rule_backtest_in_sample']


def dc(n):
    return ' '.join(f'{x:02d}' for x in n)


rows = []
for z in ['鼠', '虎', '蛇', '兔', '羊', '猴', '豬', '牛', '龍', '馬', '鷄', '狗']:
    d = st['state_after_2026352'][z]
    rows.append(f'<tr><td>{z}</td><td>{"旧" if d["in_2026352"] else "新"}</td><td>{d["code_count_2026"]}</td>'
                f'<td>{d["streak"] or "—"}</td><td>{d["gap"] or "—"}</td>'
                f'<td>{100*d["rate30"]:.1f}%</td><td>{100*d["rate50"]:.1f}%</td><td>{100*d["rate100"]:.1f}%</td></tr>')
table = '\n'.join(rows)

html = f'''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="按用户要求修订2026353候选：3旧+五码馬+鷄，展示马鼠虎蛇鸡、牛替补。">
<title>2026353候选修订 v2</title>
<style>:root{{font-family:system-ui,-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#202735;background:#f4f6f9}}*{{box-sizing:border-box}}body{{max-width:1000px;margin:0 auto;padding:24px 16px 48px}}header{{background:linear-gradient(135deg,#132b55,#2164a5);color:white;padding:24px;border-radius:14px}}h1{{font-size:clamp(24px,4vw,36px);margin:5px 0 8px}}h2{{font-size:20px;margin:0 0 12px}}h3{{font-size:16px;margin:18px 0 8px}}p{{line-height:1.65;margin:8px 0}}.sub{{color:#dbeafe}}.card{{background:#fff;border:1px solid #dfe5ee;border-radius:12px;padding:18px;margin:14px 0;box-shadow:0 2px 8px #273a5b0a}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(145px,1fr));gap:9px}}.item{{border:1px solid #e1e6ee;border-radius:9px;padding:11px;background:#fbfcfe}}.item b{{display:block;font-size:12px;color:#5a6575}}.item strong{{font-size:18px}}.codes{{font:600 14px/1.9 ui-monospace,monospace;padding:11px;background:#f5f7fa;border-radius:9px;overflow-wrap:anywhere}}table{{width:100%;border-collapse:collapse;font-size:13px}}th,td{{text-align:left;padding:7px 6px;border-bottom:1px solid #e1e6ee;vertical-align:top}}th{{background:#f5f7fa}}.links{{display:flex;flex-wrap:wrap;gap:8px 16px}}a{{color:#1457a6;text-decoration:none}}a:hover{{text-decoration:underline}}.back{{color:white;display:inline-block;margin-top:11px;font-weight:600}}.muted{{font-size:13px;color:#657184}}.warn{{border-left:4px solid #d39b16;padding-left:11px}}@media(max-width:620px){{body{{padding:10px}}.card{{padding:14px;overflow-x:auto}}header{{padding:20px 16px}}table{{min-width:720px}}}}</style></head><body>
<header><p>公开观察 · 人工探索候选 · 修订 v2 · 不保证命中</p><h1>2026353候选修订 v2</h1>
<p class="sub">按用户要求（"预测的没有更改啊"）修订 353 候选。原 v1 候选、冻结记录与 SHA 原样保留。结果仍依据用户截图转录的 352（2026-12-18 21:32:32，两个第三方页一致，非官方认证）。</p>
<a class="back" href="../zodiac_trend.html">← 返回走势图</a></header>
<section class="card"><h2>v2 名单</h2><div class="grid">
<div class="item"><b>六肖池</b><strong>馬 · 鼠 · 虎 · 蛇 · 鷄 · 牛</strong></div>
<div class="item"><b>Top（五码肖）</b><strong>馬</strong></div>
<div class="item"><b>A / B</b><strong>鼠 / 虎</strong></div>
<div class="item"><b>C / D</b><strong>蛇 / 鷄</strong></div>
<div class="item"><b>二肖</b><strong>鼠 ＋ 虎</strong></div>
<div class="item"><b>三肖</b><strong>鼠 ＋ 蛇 ＋ 鷄</strong></div>
<div class="item"><b>展示五肖</b><strong>馬 · 鼠 · 虎 · 蛇 · 鷄</strong></div>
<div class="item"><b>未展示替补</b><strong>牛</strong></div></div>
<h3>展示21码</h3><div class="codes">{dc(sel['display_codes_sorted'])}</div>
<h3>六肖池25码</h3><div class="codes">{dc(sel['universe_codes_sorted'])}</div>
<p><strong>结构：</strong>展示五肖 = 3 个 352 身份（鼠、虎、蛇）+ 五码肖 馬 + 鷄；池内替补 牛。3 旧 2 新与之前的名单约定相同，<strong>不是</strong>预测重 3 肖。</p>
<p class="warn"><strong>改了什么：</strong>v1（狗、牛、鼠、鷄、羊、猴；Top狗；20/24码）没有五码肖，且旧肖一侧按名次而非本数据集统计。v2 把五码肖 馬 纳入（单肖出现概率 55.4% vs 四码 44.8%），旧肖一侧按连续开期数取 鼠、虎、蛇。</p>
<p class="muted">三肖共用 A=鼠：鼠不出现则二肖与三肖同时不完整。</p></section>
<section class="card"><h2>352 之后 12 肖状态</h2>
<table><thead><tr><th>肖</th><th>与352关系</th><th>码数</th><th>连开</th><th>缺席</th><th>近30期</th><th>近50期</th><th>近100期</th></tr></thead><tbody>
{table}
</tbody></table></section>
<section class="card"><h2>统计与期望（同一 1083 行数据）</h2>
<p>相邻期对 {st['dataset']['transitions']}；重肖均值 {st['overlap_between_consecutive_draws']['mean']:.3f}，恰好 3 个占 {100*st['overlap_between_consecutive_draws']['exactly_three_rate']:.1f}%。352 的 K=7 之后共 {k7['n']} 次：重肖均值 {k7['overlap_mean']:.3f}，P(=3) {100*k7['P_overlap_equals_3']:.1f}%，P(≥3) {100*k7['P_overlap_ge3']:.1f}%，"3旧+≥3新" 仅 {100*k7['P_old_ge3_and_new_ge3']:.1f}%。</p>
<p>身份回归率：上一期出现且四码 <strong>{100*cr['present_4']['rate']:.1f}%</strong>，未出现且四码 <strong>{100*cr['absent_4']['rate']:.1f}%</strong>（差 +3.2pp，z≈3.5）；五码肖缺席时 <strong>{100*cr['absent_5']['rate']:.1f}%</strong>；均匀理论 47.2% / 55.4%。</p>
<p>旧肖里按连开挑 3 个：streak≥3 对 streak=1 差 {100*s3['all']['diff']:.1f}pp，z≈{s3['all']['z']:.2f}（近600期 {100*s3['last_600']['diff']:.1f}pp，z≈{s3['last_600']['z']:.2f}），<strong>不显著</strong>。缺席越久反而略低：gap1 {100*gp['1']['rate']:.1f}%、gap4–7 {100*gp['4-7']['rate']:.1f}%、gap8+ {100*gp['8+']['rate']:.1f}%。</p>
<p><strong>期望命中身份数</strong>：展示五肖 {ex['empirical']['display_total_empirical']:.2f}（本数据集）/ {ex['uniform']['display_total_uniform']:.2f}（均匀）；六肖池 {ex['empirical']['pool_total_empirical']:.2f} / {ex['uniform']['pool_total_uniform']:.2f}；随便选 6 肖 {ex['uniform']['random_six_uniform']:.2f}。<strong>差约 0.02–0.06，几乎全部来自"放进五码肖馬"，不是挑旧肖的规则。</strong>样本内回放均值 {bt['mean_identities_hit']:.3f}（{bt['transitions']} 期对，非样本外证据）。</p>
<p class="muted">均匀结构下，Top=馬 使三栏平均完整数从 {sb['v1']['expected_complete_columns']:.3f} 升到 {sb['v2']['expected_complete_columns']:.3f}；二/三肖共因结构未变。</p></section>
<section class="card"><h2>边界与版本</h2>
<p>修订规则在 352 结果之后确定，没有样本外地位；单期命中与否不能验证或否定规则。v1 文件（<code>2026353-candidate.json</code>、<code>2026353-freeze-record.json</code>、<code>2026353-analysis.md</code>、<code>2026353.sha256</code>）未改写。数据含第三方历史来源；若录入有误，上面的新旧身份差会失效。</p>
<div class="links"><a href="2026353-reforecast-v2.md">完整修订报告</a><a href="2026353-candidate-v2.json">v2候选JSON</a><a href="2026353-reforecast-v2.json">机器审计（含全部统计）</a><a href="2026353-freeze-record-v2.json">v2冻结记录（非预注册）</a><a href="2026353-candidate.json">v1候选（保留）</a><a href="2026352-settlement.md">352复盘</a><a href="2026353-reforecast-v2.sha256">v2 SHA-256</a></div></section>
</body></html>
'''
(OBS / '2026353-reforecast-v2-index.html').write_text(html, encoding='utf-8')

archive = OBS / 'archive' / '2026353-reforecast-v2-release'
archive.mkdir(parents=True, exist_ok=True)
(archive / 'README.md').write_text(f'''# 2026353候选修订 v2 发布档案索引

这是 2026353 v1 之后的追加修订版本索引，不覆盖 v1 候选、冻结记录或 SHA 清单。

## 本版本文件

- 当前展示候选：[v2候选JSON](../../2026353-candidate-v2.json)
- 修订报告：[2026353-reforecast-v2.md](../../2026353-reforecast-v2.md) · 说明页：[2026353-reforecast-v2-index.html](../../2026353-reforecast-v2-index.html)
- 机器审计（含全部统计）：[2026353-reforecast-v2.json](../../2026353-reforecast-v2.json)
- v2 冻结记录（非方法预注册）：[2026353-freeze-record-v2.json](../../2026353-freeze-record-v2.json)
- 本版 SHA-256 清单：[2026353-reforecast-v2.sha256](../../2026353-reforecast-v2.sha256)

## 保留的原记录

- v1 候选：[2026353-candidate.json](../../2026353-candidate.json) · v1 冻结记录：[2026353-freeze-record.json](../../2026353-freeze-record.json) · v1 分析：[2026353-analysis.md](../../2026353-analysis.md) · v1 清单：[2026353.sha256](../../2026353.sha256)
- 352 结算：[2026352-settlement.md](../../2026352-settlement.md) · 352 截图来源：[2026353-source-352.json](../../2026353-source-352.json)
''', encoding='utf-8')

# ---------------- README.md
p = ROOT / 'README.md'
t = p.read_text(encoding='utf-8')
old_block = """## 2026353探索候选（当前）

- 六肖池狗、牛、鼠、鷄、羊、猴；Top狗；A牛/B鼠/C羊/D猴；二牛＋鼠；三牛＋羊＋猴；展示狗、牛、鼠、羊、猴；鷄替补。展示五肖中鼠、羊、猴是352的3个身份；这是名单结构约定，不是预测重3肖。
- 展示20码：`06 07 09 11 12 18 19 21 23 24 30 31 33 35 36 42 43 45 47 48`；六肖池24码：`06 07 09 10 11 12 18 19 21 22 23 24 30 31 33 34 35 36 42 43 45 46 47 48`（本版全为四码肖，故为20/24而非21/25）。
- 全12肖W35/W40/W45重排：狗、牛、鼠、鷄、羊、龍、猴、馬、虎、豬、蛇、兔；3旧2新结构使猴(7)入展示而鷄(4)、龍(6)被跳过，此代价已在分析中写明。主窗排序属事后探索，不证明预测优势，未预注册。
- [候选页](observations/2026353-index.html) · [完整分析](observations/2026353-analysis.md) · [候选JSON](observations/2026353-candidate.json) · [审计JSON](observations/2026353-analysis-audit.json) · [352复盘](observations/2026352-settlement.md) · [来源与SHA清单](observations/2026353.sha256)。"""
new_block = """## 2026353候选修订 v2（当前展示）

- 六肖池**馬、鼠、虎、蛇、鷄、牛**；Top**馬**（五码肖）；A鼠/B虎/C蛇/D鷄；二肖鼠＋虎；三肖鼠＋蛇＋鷄；展示五肖**馬、鼠、虎、蛇、鷄**；**牛**替补。展示五肖中鼠、虎、蛇是352的3个身份，馬、鷄为新身份；3旧2新是名单结构约定，不是预测重3肖。
- 展示21码：`01 02 05 07 10 13 14 17 19 22 25 26 29 31 34 37 38 41 43 46 49`；六肖池25码：`01 02 05 06 07 10 13 14 17 18 19 22 25 26 29 30 31 34 37 38 41 42 43 46 49`（含馬的五码，故为21/25）。
- 规则：旧肖一侧按连续开出期数取鼠（5期）、虎（3期）、蛇；新肖一侧必含五码肖馬，另取刚缺席的四码肖鷄、牛。**改版主因是 v1 完全漏掉五码肖**（单肖出现概率 55.4% 对 44.8%）。期望命中身份数：展示约2.44、池约2.89，与均匀基线差约0.02，**不构成预测优势**。
- [v2说明页](observations/2026353-reforecast-v2-index.html) · [修订报告](observations/2026353-reforecast-v2.md) · [v2候选JSON](observations/2026353-candidate-v2.json) · [v2机器审计](observations/2026353-reforecast-v2.json) · [v1候选（保留）](observations/2026353-candidate.json) · [v1完整分析](observations/2026353-analysis.md) · [352复盘](observations/2026352-settlement.md) · [v2 SHA清单](observations/2026353-reforecast-v2.sha256)。"""
if old_block in t:
    t = t.replace(old_block, new_block)
else:
    assert new_block in t, 'README v2 block missing'
t = t.replace('2026353为新一期探索性人工候选，不保证命中，也不是可信赛前时间戳。',
              '2026353为新一轮探索性人工候选（2026-12-19 修订为 v2，v1 保留），不保证命中，也不是可信赛前时间戳。')
p.write_text(t, encoding='utf-8')

# ---------------- observations/README.md
p = OBS / 'README.md'
t = p.read_text(encoding='utf-8')
old = """## 2026353探索候选（当前）

- 六肖狗、牛、鼠、鷄、羊、猴；Top狗；A=牛、B=鼠、C=羊、D=猴；二肖牛＋鼠；三肖牛＋羊＋猴；展示狗、牛、鼠、羊、猴；鷄替补。
- [候选说明页](2026353-index.html) · [完整分析](2026353-analysis.md) · [候选JSON](2026353-candidate.json) · [机器审计](2026353-analysis-audit.json) · [选前冻结记录](2026353-freeze-record.json) · [SHA](2026353.sha256)。
- 展示五肖含352的3个身份（鼠、羊、猴）是名单结构约定，不是预测重3肖；全12肖重排为狗、牛、鼠、鷄、羊、龍、猴、馬、虎、豬、蛇、兔，鷄(4)、龍(6)因非352身份被跳过展示位。本版全四码肖，故展示20码、池24码。"""
new = """## 2026353候选修订 v2（当前展示）

- 六肖池馬、鼠、虎、蛇、鷄、牛；Top馬（五码肖）；A=鼠、B=虎、C=蛇、D=鷄；二肖鼠＋虎；三肖鼠＋蛇＋鷄；展示馬、鼠、虎、蛇、鷄；牛替补。展示21码／池25码。
- [v2说明页](2026353-reforecast-v2-index.html) · [修订报告](2026353-reforecast-v2.md) · [v2候选JSON](2026353-candidate-v2.json) · [v2机器审计](2026353-reforecast-v2.json) · [v2冻结记录](2026353-freeze-record-v2.json) · [v2 SHA](2026353-reforecast-v2.sha256)。
- **v1候选保留**（狗、牛、鼠、鷄、羊、猴；Top狗；20/24码）：[候选JSON](2026353-candidate.json) · [冻结记录](2026353-freeze-record.json) · [完整分析](2026353-analysis.md) · [v1 SHA](2026353.sha256)。
- 3旧2新是名单结构约定，不是预测重3肖；v2 含五码肖馬，期望命中身份数展示2.44／池2.89，与均匀基线差约0.02，不构成预测优势。"""
if old in t:
    t = t.replace(old, new)
else:
    assert new in t, 'observations/README v2 block missing'
p.write_text(t, encoding='utf-8')

# ---------------- observations/index.html
p = OBS / 'index.html'
t = p.read_text(encoding='utf-8')
start = t.index('<h2>2026353公开候选（探索性人工方案；非官方）</h2>') if '<h2>2026353公开候选（探索性人工方案；非官方）</h2>' in t else t.index('<h2>2026353候选修订 v2（探索性人工方案；非官方）</h2>')
end = t.index('</section>', start)
new_sec = f'''<h2>2026353候选修订 v2（探索性人工方案；非官方）</h2>
<p><strong>当前候选（v2）：</strong>六肖池馬、鼠、虎、蛇、鷄、牛；Top馬（五码肖）；A鼠、B虎、C蛇、D鷄；二肖鼠＋虎；三肖鼠＋蛇＋鷄；展示馬、鼠、虎、蛇、鷄；牛替补。展示五肖中鼠、虎、蛇是352的3个身份；3旧2新是名单结构约定，不是对下一期实际重复数的保证。</p>
<p><strong>展示21码：</strong><code>01 02 05 07 10 13 14 17 19 22 25 26 29 31 34 37 38 41 43 46 49</code><br><strong>六肖池25码：</strong><code>01 02 05 06 07 10 13 14 17 18 19 22 25 26 29 30 31 34 37 38 41 42 43 46 49</code></p>
<p class="muted">v2 改版主因：v1 完全漏掉五码肖 馬（单肖出现概率 55.4% 对四码 44.8%），旧肖一侧改为按连续开出期数取鼠、虎、蛇。期望命中身份数展示约2.44、池约2.89，与均匀基线差约0.02，不构成预测优势；修订规则在352结果后确定，无样本外地位。</p>
<ul><li><a href="2026353-reforecast-v2-index.html">v2说明页</a> · <a href="2026353-reforecast-v2.md">修订报告</a> · <a href="2026353-candidate-v2.json">v2候选JSON</a> · <a href="2026353-reforecast-v2.json">v2机器审计</a> · <a href="2026353-freeze-record-v2.json">v2冻结记录（非预注册）</a> · <a href="2026353-reforecast-v2.sha256">v2 SHA-256</a></li><li><strong>v1保留：</strong><a href="2026353-index.html">v1说明页</a> · <a href="2026353-candidate.json">v1候选JSON</a> · <a href="2026353-analysis.md">v1完整分析</a> · <a href="2026353-analysis-audit.json">v1审计</a> · <a href="2026353-freeze-record.json">v1冻结记录</a> · <a href="archive/2026353-reforecast-v2-release/README.md">v2发布档案</a></li><li><a href="2026353-source-352.json">352来源转录</a> · <a href="2026353-source-crosscheck.json">第三方页面核对</a> · <a href="2026353.sha256">v1 SHA清单</a></li></ul>
'''
t = t[:start] + new_sec + t[end:]
t = t.replace('2026353为新的探索性候选；排名为事后探索，不能证明预测优势或保证重肖结果。',
              '2026353现展示为2026-12-19修订的v2候选（v1保留）；排名与规则均为事后探索，不能证明预测优势或保证重肖结果。')
p.write_text(t, encoding='utf-8')

# ---------------- pre-registration/README.md (revision register note)
p = ROOT / 'pre-registration' / 'README.md'
t = p.read_text(encoding='utf-8')
marker = '\n## 2026351 v5.0人工候选记录\n'
if '2026353候选修订 v2 登记' in t:
    print('pre-registration note already present')
note = '''
## 2026353候选修订 v2 登记（发布后追加修订，非预注册）

- 未创建2026353原始方法预注册；v1候选本身也是探索性事后方案。
- v2为2026-12-19追加的人工修订：六肖馬、鼠、虎、蛇、鷄、牛；Top馬（五码）；二鼠＋虎；三鼠＋蛇＋鷄；展示馬、鼠、虎、蛇、鷄；牛替补；展示21码／池25码。
- 修订记录：[v2候选](../observations/2026353-candidate-v2.json) · [机器审计](../observations/2026353-reforecast-v2.json) · [修订报告](../observations/2026353-reforecast-v2.md) · [冻结记录（非预注册）](../observations/2026353-freeze-record-v2.json) · [发布档案](../observations/archive/2026353-reforecast-v2-release/README.md)。v1候选、冻结记录与SHA清单保留不覆盖。
- 修订规则在352结果公布后确定，没有样本外地位；不构成预测优势、赔率或收益声明。
'''
if '2026353候选修订 v2 登记' not in t:
    assert marker in t
    p.write_text(t.replace(marker, note + marker, 1), encoding='utf-8')
print('pages/readmes written')
