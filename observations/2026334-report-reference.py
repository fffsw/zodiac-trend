#!/usr/bin/env python3
"""Create an honest 333 review and standalone 334 evidence index from audited outputs."""
from pathlib import Path
import html,json,hashlib
R=Path('/home/user');A=R/'archive/task307_333_review_334';Q=A/'analysis';S=A/'stage';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rev=J(Q/'retrospective.json');audit=J(Q/'candidate_audit.json');study=J(Q/'six_sign_repeat_study.json');assert J(Q/'review_independent_qc.json')['status']==J(Q/'candidate_independent_qc.json')['status']=='PASS' and audit['choice']=='KK01' and J(Q/'manual_stage_receipt.json')['decision_id']=='KK01' and not (R/'333期复盘_334期方案与逐期核验.md').exists() and not (S/'2026334-index.html').exists();rows=rev['historical_outcomes'];recon=rev['unpublished_reconstructions'];assert len(rows)==40 and len(recon)==3
fmt=lambda slot:''.join(slot['required'])+' '+str(slot['present_count'])+'/'+str(slot['needed_count'])+'（中'+(''.join(slot['present']) or '—')+'；缺'+(''.join(slot['missing']) or '—')+'）'
source=lambda x:'留存记录，时点未证' if x['source_kind'].startswith('SURVIVING_') else ('修订页面快照，时点未证' if 'REVISION' in x['source_kind'] else '页面快照，时点未证')
report='''# 333期复盘与334期人工展示核验

> **范围与结论：**333期用户明确确认前六为正码、第七单列；日期、官方来源未认证。333实际盘不是零栏，而是单栏完整、二三栏分别缺蛇和兔。334是沿用用户先前选择的全分离页面结构所作的主观展示，不是可保证命中的预测；未查询或使用334结果不证明赛前。

## 1. 333期实际盘：命中与失败

用户提供并明确确认的前六：`08豬 15龍 19鼠 33狗 37馬 06牛`；第七：`43鼠`。前六中的19鼠和第七43鼠是**两个号码、同一生肖**；第七不进入正码栏目结算。日期空置，用户文本不是官方来源认证。使用333公开页面快照与已记录提交核对实际JJ01：

| 栏目 | 333实际正式生肖 | 前六命中 | 缺失 | 完整？ |
|---|---|---|---|---|
| 单肖 | 馬 | 37馬，1/1 | — | 是 |
| 二肖 | 狗、蛇 | 33狗，1/2 | 蛇 | 否 |
| 三肖 | 龍、兔、豬 | 15龍、08豬，2/3 | 兔 | 否 |

**合计1个完整栏，而非0个。**333的六肖全部正式、无替补。前六中鼠、牛属于这一明确全集之外，不能替代蛇、兔；43鼠是第七，也不能补正码。假如仅出现相同路数、奇偶相同或历史候补，也不能把不同生肖当作命中。

### 失败教训

- 331、332旧结构中二、三栏曾共用一肖：分别缺狗、缺虎，可直接同时拖断二三。333按用户选择改为全分离，不再有这种**同一生肖共享导致**的直接双断。
- 333的蛇、兔分别缺失，仍令二、三同时不完整。这两个缺失不同；不能假称333有共享A，也不能说全分离消除了多栏失败。333三条路都有球，因此不能把本期双断归因于整条路缺失。
- 事后对照此前21个333相关设计，实际JJ01为1栏；JJ02、JJ18、JJ19各为2栏，另有3案零栏、15案一栏、3案两栏。它们不是333实际发布成绩，也不是独立盲测；知道结果后挑出2栏不能证明未来更准。
- 333前六有6个不同生肖，七球仍为6肖；和332前六重鼠、牛、狗3肖。缺过不等于应回补，出现过不等于必续出。

## 2. 334期定案：KK01

| 栏目 | 正式生肖 | 目前资料的号码映射（目标期未认证） |
|---|---|---|
| 单肖 | **馬** | 01、13、25、37、49 |
| 二肖 | **龍、羊** | 龍03、15、27、39；羊12、24、36、48 |
| 三肖 | **鷄、虎、蛇** | 鷄10、22、34、46；虎05、17、29、41；蛇02、14、26、38 |
| 替补 | **无** | 六个正式身份，不自动补栏 |

沿用用户此前为333明确选择的“单、二、三栏互不重叠、无替补”结构，并保留既有页面和按钮；不把它说成用户另行投票选过334生肖。334相对333正式肖保留馬、龍、蛇，移除狗、兔、豬，加入羊、鷄、虎；相对333前六仅含馬、龍两肖。蛇在333缺失仍可继续选入，**不是因为它必然回补**；移除其他肖也不代表它们不会出现。此取舍是主观展示，不是可验证预测。

### 结构收获与新增风险

当前映射假设下，二肖龍羊均为0路；三肖鷄虎蛇为1、2、2路。二、三栏既无共享生肖，也无共享道路，所以单一整条道路缺失不会**直接同时**使二、三栏必断。可是：

1. 二栏必须至少有**两个0路球**且恰有龍、羊两个指定身份；三肖必须至少有**一个1路、两个2路球**且三个指定身份齐全。有这些路数也不保证身份齐全。
2. 无1路时，單馬与三肖仍会一起不完整；不同生肖的缺失仍可拖断二三或全部三栏，正如333的核心教训。结构调整没有解决333的随机身份缺失，也没有保证避免再犯。
3. 三栏全完需六个指定生肖各一球；当前映射下前六须0/1/2路恰2/2/2、奇偶恰3/3，与333前六恰重馬龍两个生肖。这些都是**必要而非充分条件**。
4. 若与333前六零重肖，单和二必断，而三有理论可能完整；这不是说下一期会零重或三肖会完整。上一期的第七球不用于正码结算或补缺。
5. 近45条已知数据事后套入该布局：19期因0路少于2球二栏必断，20期因1／2路不足三肖必断，其中4期二三同时因路数不足必断。旧333布局相应为8、9、8期。这里是历史的必要条件计数，不是实际命中率或对334的预测。

### 理想模型与不利对照

假设49个号码等可能、不放回取前六，且目标期仍用目前映射：旧333布局与334 KK01 的完整0／1／2／3栏分布**相同**，分别为 **37.7588%／54.2386%／7.9659%／0.0366%**；二、三均不完整为 **79.5069%**。这是理想组合计算，不是已认证的实际概率、胜率或收益，改变道路归属并无整体数学胜率优势。

334 KK01事后套已知333：单1/1，二1/2缺羊，三0/3缺鷄、虎、蛇，共1栏；这不是333实际盘。KK10、KK11和KK15事后套333各有2栏，也不是333实际成绩。近35／40／45条固定回放的**零完整栏次数**：旧333案11／12／15，KK01为12／13／16，同六肖不同分配的KK02为9／10／13，KK06为9／10／12。KK01在这些窗口并非最好；历史已知、窗口重叠、候选高度相关，不能把事后优劣视为盲测或未来胜率。

## 3. 分条件参考：333是6／6组，不是6／7组

333前六6肖、七球6肖；以资料内映射相同且相邻的历史对为描述样本，同6／6组133对，前六对前六重0—6肖分别为 **2／9／45／47／27／3／0**；七球对七球重0—6肖为 **0／3／33／54／36／6／1**。332是6／7组，332→333属于其样本，不能混为333的6／6组。333→334结果未知且未纳入。相邻对可能重叠、分组为事后选择、来源和日期未认证，数字不预测334。

## 4. 每期留存盘：逐栏命中、缺失和完整栏数

以下40条是291—333期中可追溯的留存记录或页面快照，来源与赛前时点未逐一认证；历史版本结构不同，不是固定策略的盲测。每栏只有**该栏全部所列生肖出现在前六**才算完整；各栏命中数是生肖身份数，不是号码球数。第七不补栏。329、330前六／第七仍按列示顺序推定；331、333用户明确确认，332截图可见分界。

'''
report+='| 期 | 来源性质 | 前六生肖 | 单：命中与缺失 | 二：命中与缺失 | 三：命中与缺失 | 完整栏 |\n|---|---|---|---|---|---|---:|\n'
for x in rows:report+='| '+str(x['period'])[-3:]+' | '+source(x)+' | '+''.join(x['normal_zodiacs'])+' | '+' | '.join(fmt(s) for s in x['slots'])+' | '+str(x['complete_columns'])+' |\n'
report+='''
40条完整0／1／2／3栏分别 **17／18／4／1**；单／二／三栏完整分别 **15／10／4**。前39条使用旧共享结构，其中18期共享身份缺失；333为首个实际全分离留存盘，不人为补出共享A。40期中32期全集明确、8期全集未知；在明确的32期中，前六出现全集内未分配正式栏身份的有14期，出现全集外身份的有32期，两个计数可重叠；均不能自动补缺，全集未知也不能当无候补。

### 319、322、324：另列事后重建，不能冒称已发布

| 期 | 单：命中与缺失 | 二：命中与缺失 | 三：命中与缺失 | 完整栏 |
|---|---|---|---|---:|
'''
for x in recon:report+='| '+str(x['period'])[-3:]+' | '+' | '.join(fmt(s) for s in x['slots'])+' | '+str(x['complete_columns'])+' |\n'
report+='''
## 5. 334相关候选：事后固定回放，非独立试验

“套333”是把334候选事后套进已知333，并非333实际盘。近35／40／45窗口均截至333且相互重叠；仅提供不利对照与结构审计，不以此排名预测。KK00为333旧实际布局，KK17为332旧共享结构对照，后者不符合当前全分离默认结构。

| 案 | 单 / 二 / 三 | 套333完整栏 | 近35／40／45零栏次数 | 结构 |
|---|---|---:|---|---|
'''
for x in audit['candidates']:
 w=x['posthoc_fixed_windows'];tag='全分离（选案）' if x['id']=='KK01' else ('旧共享对照' if x['architecture']!='fully_disjoint' else '全分离对照');report+=f"| {x['id']} | {x['single']} / {''.join(x['pair'])} / {''.join(x['triple'])} | {x['posthoc_333']['complete_columns']} | "+'／'.join(str(w[str(k)]['complete_0_1_2_3'][0]) for k in (35,40,45))+f' | {tag} |\n'
report+='''
## 6. 资料与复验

- [40期逐期命中／缺失 CSV](archive/task307_333_review_334/analysis/historical_display_outcomes.csv)；[3期事后重建 CSV](archive/task307_333_review_334/analysis/reconstructed_outcomes_separate.csv)；[全集／非栏目肖分类逐期表](archive/task307_333_review_334/analysis/retained_universe_reserve_audit.csv)。
- [333既有候选事后对照 CSV](archive/task307_333_review_334/analysis/333_candidates_counterfactual.csv)；[334候选比较 CSV](archive/task307_333_review_334/analysis/candidate_comparison.csv)；[完整候选审计 JSON](archive/task307_333_review_334/analysis/candidate_audit.json)。
- [333逐期独立复核](archive/task307_333_review_334/analysis/review_independent_qc.json)；[334候选独立复核](archive/task307_333_review_334/analysis/candidate_independent_qc.json)；[理想模型逐组合枚举](archive/task307_333_review_334/analysis/brute_model.json)；[6／6重肖条件研究](archive/task307_333_review_334/analysis/six_sign_repeat_study.json)；[历史相邻期明细](archive/task307_333_review_334/analysis/six_sign_repeat_pairs.csv)。
- [333期公开资料](https://fffsw.github.io/zodiac-trend/observations/2026333-index.html)；[332期公开资料](https://fffsw.github.io/zodiac-trend/observations/2026332-index.html)。

**限制：**用户确认只证明其所提供的333球次解释，不认证官方来源或日期；历史资料、目标期映射、开奖机制和赛前状态均未认证。未查询334结果不证明当时赛前。不能保证命中、避免再失败或收益；浏览器模拟也不等于真实微信安全认证。旧私人压缩包在当前工作区缺失，不因此声称已恢复。
'''
(R/'333期复盘_334期方案与逐期核验.md').write_text(report,encoding='utf8')
oldindex=(A/'before/333-public-index.html').read_text();css=oldindex.split('<style>',1)[1].split('</style>',1)[0];esc=html.escape
def hrows(rs):
 return ''.join('<tr data-period="'+str(x['period'])+'"><td>'+str(x['period'])[-3:]+'</td>'+''.join('<td>'+esc(fmt(s))+'</td>' for s in x['slots'])+'<td>'+str(x['complete_columns'])+'</td></tr>' for x in rs)
index='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>333期复盘与334期人工展示</title><style>'''+css+'''</style></head><body><main><p class="eyebrow">用户资料复盘 · 无法保证命中</p><h1>333期复盘与334期人工展示</h1><p class="nav"><a href="../zodiac_trend.html">返回走势图</a> · <a href="README.md">完整资料索引</a> · <a href="2026333-index.html">333原版资料</a> · <a href="2026332-index.html">332原版资料</a></p>
<section class="card accent"><h2>334人工栏位 · 沿用三栏全分离</h2><div class="decision"><div><small>单肖</small><b>馬</b></div><div><small>二肖</small><b>龍、羊</b></div><div><small>三肖</small><b>鷄、虎、蛇</b></div><div><small>替补</small><b>无</b></div></div><p>六肖全部正式、三栏互不重叠、不设替补；沿用用户此前为333选择的结构，页面样式与三个按钮不变。生肖是主观取舍，不保证命中或避免失败。</p><p class="note">333前六08豬15龍19鼠33狗37馬06牛，第七43鼠；用户已确认球次，官方来源与日期未认证。第七不补正码；未查询334不证明赛前。</p></section>
<section class="card"><h2>333实际盘：1个完整栏</h2><p>单馬由37馬命中1/1；二狗蛇由33狗命中、缺蛇1/2；三龍兔豬由15龍和08豬命中、缺兔2/3。不同生肖分别缺失，仍让二、三栏同时失败；不是零栏，也不是共享生肖导致。鼠牛在正式全集外，不能补栏。</p><p>21个此前相关候选事后套333中，JJ02、JJ18、JJ19各有2栏；只有JJ01是实际333页面，事后对照不是实际发布或盲测。</p></section>
<section class="card"><h2>334结构：改变暴露，不是消除风险</h2><ul><li>二龍羊同为0路；三肖鷄虎蛇是1、2、2路，二三不共享道路。一个整路缺失不会直接同时断二三，但无1路仍会断单、三，不同身份缺失仍可断多栏。</li><li>二需要至少两个0路球，三需要至少一个1路与两个2路球；具体生肖仍必须齐全。333蛇、兔分别缺失的根本问题无法保证不再发生。</li><li>近45条事后回放中，二、三分别有19、20期因路数不足必断，其中4期同时因路不足必断；旧333案为8、9、8。不是未来概率。</li><li>49码等可能模型，旧案与新案零／1／2／3完整栏分布同为37.7588%／54.2386%／7.9659%／0.0366%。模型不是实际胜率。</li><li>近35／40／45条事后固定回放零栏：旧案11／12／15，选案12／13／16，同六肖KK02为9／10／13。历史已知且窗口重叠，不是盲测。</li></ul></section>
<section class="card"><h2>逐期留存：命中与缺失</h2><p>40份混合来源留存盘：完整0／1／2／3栏为17／18／4／1。前39份旧共享结构中18期共享身份缺失；333全分离不虚造共享位。来源和赛前时点未认证；329、330分球仍推定。</p><details><summary>展开40份逐期明细</summary><div class="tablewrap"><table id="history"><thead><tr><th>期</th><th>单：命中／缺失</th><th>二：命中／缺失</th><th>三：命中／缺失</th><th>完整栏</th></tr></thead><tbody>'''+hrows(rows)+'''</tbody></table></div></details><details><summary>单列3份事后重建</summary><div class="tablewrap"><table id="recon"><thead><tr><th>期</th><th>单：命中／缺失</th><th>二：命中／缺失</th><th>三：命中／缺失</th><th>完整栏</th></tr></thead><tbody>'''+hrows(recon)+'''</tbody></table></div></details><p>32份全集明确：14期出现全集内未分配正式栏身份、32期出现全集外身份，两组可重叠；8份全集未知不能当作无候补。所有候补或全集外肖均不能自动补栏。</p></section>
<section class="card"><h2>完整材料与核验</h2><div class="links"><a href="2026334-analysis.md">完整复盘报告</a><a href="2026334-candidates.csv">18案结构对照</a><a href="2026334-retrospective-history.csv">40份逐期结算CSV</a><a href="2026334-reconstructions.csv">事后重建CSV</a><a href="2026334-333-counterfactuals.csv">333旧候选事后对照</a><a href="2026334-reserve-audit.csv">全集与非栏目肖逐期表</a><a href="2026334-candidate-audit.json">条件计算明细</a><a href="2026334-candidate-qc.json">独立候选复核</a><a href="2026334-review-qc.json">独立逐期复核</a><a href="2026334-brute.json">逐组合枚举结果</a><a href="2026334-six-sign-study.json">6／6重肖条件组</a><a href="2026334-user-333.json">用户提供的333球次确认</a><a href="2026334-verify.py">离线复验</a><a href="2026334.sha256">本期资料清单</a></div></section><p class="muted">官方来源、日期、目标映射与赛前时点未认证；选号、历史频率及理想模型都无法保证结果或收益。模拟手机不等于真实微信安全认证。</p></main></body></html>'''
(S/'2026334-index.html').write_text(index,encoding='utf8');print(json.dumps({'status':'CREATED_NOT_YET_PUBLISHED','local_report':str(R/'333期复盘_334期方案与逐期核验.md'),'report_sha256':H(R/'333期复盘_334期方案与逐期核验.md'),'index_sha256':H(S/'2026334-index.html'),'historical_rows':len(rows),'separate_reconstructions':len(recon),'related_candidates':len(audit['candidates'])},ensure_ascii=False,indent=2))
