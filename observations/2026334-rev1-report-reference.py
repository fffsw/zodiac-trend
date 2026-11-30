#!/usr/bin/env python3
"""Create honest, marked 334 revision report and separate responsive index."""
from pathlib import Path
import hashlib,html,json
R=Path('/home/user');A=R/'archive/task308_334_revision';B=A/'before';Q=A/'analysis';S=A/'stage';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();m=J(Q/'missed_identity_audit.json');d=J(Q/'revision_design.json');audit=J(Q/'revision_candidate_audit.json');qa=J(Q/'independent_analysis_qc.json');st=J(Q/'revision_stage_receipt.json');assert qa['status']=='PASS' and J(Q/'local_static_qc.json')['status']==J(Q/'local_desktop_qc.json')['status']==J(Q/'local_mobile_qc.json')['status']=='PASS' and d['choice']==audit['choice']==st['choice']=='LL01' and not m['target_334_result_queried_or_used'];report=R/'333期漏选复盘与334期修订版.md';index=S/'2026334-rev1-index.html';assert not report.exists() and not index.exists();hist=m['records'];cs=audit['candidates'];assert len(hist)==40 and len(cs)==14
fmt=lambda x:'、'.join(x) if x else '—';seq=lambda x:'／'.join(map(str,x));prev=lambda x:'未知' if x is None else fmt(x)
text='''# 333期漏选复盘与334期修订版

> **本报告是334期修订版，不是初版。**用户指出相邻推荐生肖只重复一个馬太少，要求分析未选中的生肖并重新上线。这里把“重复”主要解释为**相邻正式推荐方案的身份交集**，同时另列同栏交集和上期实际正码交集；用户没有指定必须重复几个。334具体生肖是人工取舍，不是用户另行投票结果。

## 1. 先纠正：三个“重复”不能混算

| 比较对象 | 正式推荐的交集 | 同一栏目保留 | 与333实际前六的交集 |
|---|---|---|---|
| 332正式五肖 → 333正式六肖 | **馬，1肖** | 單馬1肖 | 不适用：这是两个推荐方案的比较 |
| 333正式六肖 → 334初版 | 馬、龍、蛇，3肖 | 單馬1肖 | 初版与333前六为馬、龍，2肖 |
| 333正式六肖 → 334修订版 | **馬、狗、蛇、兔，4肖** | 單馬／二狗蛇／三兔，**4肖** | 修订与333前六为鼠、牛、馬、狗，4肖 |

332正式是馬、虎、牛、鷄、羊，龍当时仅为候补，不能算正式重肖。333正式是馬、狗、蛇、龍、兔、豬。**您说的332→333只有馬，确实如此，我之前没有把这个选案变化解释清楚。**334初版与333方案实际上已有3肖重合，但同栏只有馬；不能误称它的正式生肖也只重1肖。334修订版与本期初版两者另有馬、蛇2肖相同；这是**同一期两个版本**之间的交集，不是相邻期重肖。

**实际上期开奖的重肖是另一回事：**332前六是鷄、鼠、兔、狗、猴、牛；333前六是豬、龍、鼠、狗、馬、牛。两期前六实际重鼠、牛、狗3肖。333正式方案只选中其中狗，漏选鼠、牛。334实际开奖号码未查询、未使用，不能提前宣称333→334实际重了几肖。

## 2. 333为什么漏选鼠、牛？选中的蛇、兔又为什么未完整？

333用户确认：前六 `08豬 15龍 19鼠 33狗 37馬 06牛`；第七 `43鼠`。前六和第七是不同号码但鼠为同一生肖，第七不参与正码结算。资料日期和官方来源未认证。

实际333发布的JJ01：单馬1/1；二狗蛇1/2、**缺蛇**；三龍兔豬2/3、**缺兔**，共 **1个完整栏**。鼠、牛在全部正式六肖之外，不能替换蛇或兔；不是零栏，也不是一个共享生肖同时拖断二三。

- **鼠为何没选：**当时JJ01把332前六中的狗、兔作为两个上期身份，鼠被排除。鼠并非被规则禁止：同一批比较中JJ13包含鼠。留下的选案记录是栏目与覆盖结构偏好，**没有证明鼠当时更不可能**的针对性预测依据。
- **牛为何没选：**332正式方案原本有牛，但JJ01相对332正式五肖只保留馬，牛因此一起被换掉；JJ15包含牛，所以也不是硬规则禁止牛。选择“只保留馬”是主观连续性取舍，不能把它说成已证实牛不可能开。
- **当时的数据不是排除依据：**选333之前存档资料中，鼠近10期5期／5球、近20期8期／10球；牛近10期4期／4球、近20期8期／8球，两者在332前六也都出现。历史频数只描述过去，不能推出下一期必出、必停或优劣。
- **蛇和兔的落空：**蛇被选入二栏以与狗分属不同路、奇偶；兔被选入三栏以分散上期身份。蛇、兔在333前六均未出现，各自拖断一栏；这些结构理由不能保证特定生肖出现。没有证据解释随机开奖为什么没有蛇兔，事后更不能把“缺过”说成必补。

**改进教训：**此前过度强调只保留一个旧正式生肖和道路分布，没有充分交代对鼠、牛的具体舍弃成本。本次同时把两者列入，并提高旧正式生肖保留数量；但这只是回应取舍，不会把历史结果变成预测能力。

## 3. 334期修订展示：LL01

| 栏目 | 全部正式生肖 | 号码（当前资料假定映射，目标期未认证） | 与333正式方案关系 |
|---|---|---|---|
| 单肖 | **馬** | 01、13、25、37、49 | 保留单馬 |
| 二肖 | **狗、蛇** | 狗09、21、33、45；蛇02、14、26、38 | 保留原二栏两肖 |
| 三肖 | **兔、鼠、牛** | 兔04、16、28、40；鼠07、19、31、43；牛06、18、30、42 | 保留三栏兔，加入鼠、牛 |
| 替补 | **无** | 不自动替换或补栏 | 六肖全部正式，互不重复 |

沿用用户先前选择的全分离结构，原页面结构和按钮保留，现有标签标注“334修订版”；不是说用户为这套具体生肖再次投票。**四肖保留是本次人工折中，不是用户指定的固定阈值。**

为什么不是多保留五、六肖？若六个正式位置同时加入上次漏选的鼠与牛，而333原组六肖都不含鼠牛，则最多保留4个333原正式身份。保留5肖意味着鼠和牛至少有一肖仍不选；完全沿用6肖则两者都不选。5或6并非更差的预测，只是无法同时实现本次“纳入两个漏肖”的设计。为避免直接原样照搬333的六个已开生肖，本案保留333未开蛇、兔，以及已开馬、狗；相应放弃当期已开且原正式的龍、豬。**不代表龍豬会停，也不代表蛇兔会补；LL12保留龍不保留狗同样符合4肖和鼠牛要求。**

## 4. 清楚披露修订的代价

1. 333缺的蛇、兔仍分别在二、三栏；若它们再缺，仍会分别拖断栏位。全分离避免单个生肖被两个栏目共用，但不能避免不同生肖同时缺失。
2. 二栏狗属0路、蛇属2路；三栏兔鼠属1路、牛属0路。若前六**没有0路**，二、三栏都必不完整；若没有1路，单馬和三栏必不完整。这与初版“二三不共享道路”的暴露不同，不是风险消失。
3. 本案三栏各至少含一个333前六身份：單馬、二狗、三鼠牛。若下一期与333前六**零重生肖**，三栏必然全部不完整。这个条件是反例，不是说下一期会零重。
4. 三栏全完须六个指定生肖各有一球，且在当前映射假设下0／1／2路恰为2／3／1、奇偶恰3／3、与333前六恰重馬狗鼠牛4肖；这些均是**必要而非充分条件**。第七球和无关生肖都不能补栏。
5. 保留不同身份的同六肖反方案LL02为单馬、二蛇兔、三狗鼠牛；它仍保留333正式4肖，但同栏只保留馬蛇2肖。在零重333前六的情形下，二蛇兔理论上仍可能完整。这说明增加同栏连续性付出了条件风险，而非无条件更好。

## 5. 回放和模型：不是命中保证

将修订案事后套进**已知333**，仍是單馬完整、二缺蛇、三缺兔，共1完整栏；LL02事后套333为2栏，但都不是333实际发布。LL11把333六个已开生肖原样放进候选，事后当然可得到3栏；这恰恰是**知道结果后的反事实**，不能当成预测成功。

近35／40／45条已知数据固定回放，零完整栏次数：334初版LL10为 **12／13／16**；修订LL01为 **9／10／13**；同六肖改槽LL02为 **9／11／15**；LL08为 **7／8／10**；LL12为 **10／10／12**。LL08窗口表现更低，但与333前六重5肖，LL12也在45条窗口更低。候选相关、窗口相互重叠、资料已被查看，这不是独立盲测，不能由此证明修订更准。近45条中LL01二／三栏分别有8／11期因道路球数不足必断，其中3期二三同时因道路不足必断；这是必要条件的历史计数，不是实际胜率。

假设49个号码等可能、不放回取前六，且使用当前号码映射，334初版和LL01的0／1／2／3完整栏总体组合分布均为 **37.7588%／54.2386%／7.9659%／0.0366%**。如果额外假设与333前六零重，在该理想模型中LL01必然零栏，初版零栏69.2294%，LL02零栏51.6449%。模型是假设，不是已认证的真实开奖机制，也不是对334的概率或收益承诺。

334之前的333为“前六6肖、七球6肖”：资料中同类133对，前六对前六重0—6肖分别2／9／45／47／27／3／0；相邻样本有重叠、分组事后确定，来源未认证，不能把它作为下一期概率。334不在该历史分母中。

### 14个相关设计的完整对照

“333回放”均为事后假设，唯一真正的333实际盘是JJ01（对应LL00）。35／40／45窗口已知、重叠，数字不是排名依据；表内“正式重”“同栏重”均相对333正式推荐，“前六重”相对333实际前六。

| 案 | 单 / 二 / 三 | 正式重 | 同栏重 | 前六重 | 纳入鼠牛 | 333回放完整栏 | 35／40／45零栏 | 零重时理论可能完整栏 |
|---|---|---:|---:|---:|---|---:|---|---|
'''
for c in cs:
 tag=' **（修订选案）**' if c['id']=='LL01' else ('（334初版）' if c['id']=='LL10' else '');w=c['posthoc_fixed_windows'];zero=','.join({'single':'单','pair':'二','triple':'三'}[k] for k in c['zero_previous_normal_repeat_theoretically_possible_columns']) or '无';text+=f"| {c['id']}{tag} | {c['single']} / {''.join(c['pair'])} / {''.join(c['triple'])} | {c['prior_formal_retained_count']} | {c['same_column_retained_count']} | {c['prior_normal_retained_count']} | {fmt(c['previously_missed_333_identities_included'])} | {c['posthoc_333']['complete_columns']} | "+'／'.join(str(w[str(k)]['complete_0_1_2_3'][0]) for k in (35,40,45))+f' | {zero} |\n'
text+='''
## 6. 40份留存方案：逐期漏选身份

这40份是291—333期间可追溯的混合来源记录或页面快照，并非统一策略、官方开奖或赛前时点认证；329、330前六／第七分界仍按列示顺序推定，331、333为用户明确确认。319、322、324是事后重建，不混入40份。生肖按身份去重，第七球不算正码。下表“重肖”是**当期前六∩上期前六**，“重肖漏选”是其中不在当期正式栏位的生肖；“同上期正式”仅在相邻两期都有留存正式方案时可计算，“未知”不等于零。

40份中按期×生肖累计出现实际重肖91次，其中39次在当期正式方案、52次未选；33期至少漏掉一个实际重肖。它们不是52种不同生肖，也不是独立随机试验。40份实际完整0／1／2／3栏为17／18／4／1；32份明确全集、8份未知，候补及全集外均不能补栏。

| 期 | 上期前六肖 | 当期实际重肖 | 重肖选中 | 重肖漏选 | 当期开出但未正式选 | 与上期正式同肖 | 完整栏 |
|---|---|---|---|---|---|---|---:|
'''
for x in hist:text+=f"| {str(x['period'])[-3:]} | {fmt(x['previous_normal_six'])} | {fmt(x['actual_repeat_previous_six'])} | {fmt(x['actual_repeat_selected'])} | {fmt(x['actual_repeat_not_selected'])} | {fmt(x['actual_unshown_identities'])} | {prev(x['prior_formal_retained_in_current_formal'])} | {x['complete_columns']} |\n"
text+='''
对旧期，保存的“总体选案理由”可在逐期CSV查阅；有总体理由不等于每个落选肖都留有可证实的单独预测原因。不能用事后开奖去编造当时排除某肖的原因。原始三期事后重建与完整栏位核验见334初版资料。

## 7. 资料、复验与边界

- [逐期漏选与理由记录CSV](archive/task308_334_revision/analysis/per_period_missed_identities.csv)；[40期结构化审计JSON](archive/task308_334_revision/analysis/missed_identity_audit.json)。
- [14案比较CSV](archive/task308_334_revision/analysis/revision_candidates.csv)；[人工设计与取舍](archive/task308_334_revision/analysis/revision_design.json)；[模型与逐期回放](archive/task308_334_revision/analysis/revision_candidate_audit.json)；[逐组合枚举](archive/task308_334_revision/analysis/revision_brute.json)；[独立核对](archive/task308_334_revision/analysis/independent_analysis_qc.json)。
- [334初版资料与页面快照](https://fffsw.github.io/zodiac-trend/observations/2026334-index.html)；[333原版资料](https://fffsw.github.io/zodiac-trend/observations/2026333-index.html)；[当前走势图](https://fffsw.github.io/zodiac-trend/zodiac_trend.html)。

**边界：**333球次仅经用户确认，官方来源、日期、334目标期号码映射、真实开奖机制及赛前时点均未认证。未查询334结果不证明这次修订发生在开奖前。生肖选择、历史回放及理想模型都不能保证命中、避免失败或收益；浏览器模拟不等于真实微信或iOS设备认证。
'''
report.write_text(text,encoding='utf8')
css=(B/'334-initial-public-index.html').read_text().split('<style>',1)[1].split('</style>',1)[0];e=html.escape
rows=''.join('<tr data-period="'+str(x['period'])+'"><td>'+str(x['period'])[-3:]+'</td><td>'+e(fmt(x['actual_repeat_previous_six']))+'</td><td>'+e(fmt(x['actual_repeat_selected']))+'</td><td>'+e(fmt(x['actual_repeat_not_selected']))+'</td><td>'+e(fmt(x['actual_unshown_identities']))+'</td><td>'+e(prev(x['prior_formal_retained_in_current_formal']))+'</td><td>'+str(x['complete_columns'])+'</td></tr>' for x in hist)
crows=''.join('<tr data-candidate="'+c['id']+'"><td>'+c['id']+('（选案）' if c['id']=='LL01' else '')+'</td><td>'+e(c['single']+' / '+''.join(c['pair'])+' / '+''.join(c['triple']))+'</td><td>'+str(c['prior_formal_retained_count'])+'</td><td>'+str(c['same_column_retained_count'])+'</td><td>'+str(c['prior_normal_retained_count'])+'</td><td>'+str(c['posthoc_333']['complete_columns'])+'</td><td>'+e('／'.join(str(c['posthoc_fixed_windows'][str(w)]['complete_0_1_2_3'][0]) for w in (35,40,45)))+'</td></tr>' for c in cs)
htmltext='''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>333漏选复盘 · 334修订版</title><style>'''+css+'''</style></head><body><main><p class="eyebrow">用户资料复盘 · 不保证命中</p><h1>333漏选复盘 · 334修订版</h1><p class="nav"><a href="../zodiac_trend.html">返回走势图</a> · <a href="README.md">资料索引</a> · <a href="2026334-index.html">334初版（存档）</a> · <a href="2026333-index.html">333原版</a></p>
<section class="card accent"><h2>334修订栏位 · 全部正式</h2><div class="decision"><div><small>单肖</small><b>馬</b></div><div><small>二肖</small><b>狗、蛇</b></div><div><small>三肖</small><b>兔、鼠、牛</b></div><div><small>替补</small><b>无</b></div></div><p>沿用先前用户选择的六肖全分离结构，三个按钮和原页面布局不变，页面现有标题内标注修订版。具体生肖为人工取舍，不是用户另行投票或可保证命中的预测。</p><p class="note">333前六为08豬15龍19鼠33狗37馬06牛，第七43鼠。用户确认球次，官方来源及日期未认证；第七不补正码，未查询334结果不证明赛前。</p></section>
<section class="card"><h2>您说得对：相邻方案只重馬</h2><p>332正式馬虎牛鷄羊与333正式馬狗蛇龍兔豬只重<strong>馬</strong>，332的龍是候补不能算。334初版与333正式方案重馬龍蛇3肖，但同栏只有馬；334修订版与333正式方案重<strong>馬狗蛇兔4肖</strong>，同栏也是4肖。</p><p>这是<strong>推荐身份交集</strong>。实际上332与333前六重鼠牛狗3肖；本次修订与333前六的交集是鼠牛馬狗4肖。不能将它们误写成334实际开奖重肖。</p></section>
<section class="card"><h2>为什么上次没有选中？</h2><p>333原JJ01选332前六肖狗、兔进入组合，仅保留332正式五肖的馬，鼠被排除，原正式牛也被换掉。JJ13曾含鼠、JJ15曾含牛，说明二者并未被规则禁用；存档没有可证实鼠牛更不可能的个体依据，过去频率不预言下一期。</p><p>333实际单馬完整、二狗蛇缺蛇、三龍兔豬缺兔，共1栏。蛇兔均未出，是不同身份分别失守；不能编造开奖为何如此。本次纳入鼠牛，同时保留馬狗蛇兔，接受放弃当期已开的龍豬；这不代表龍豬会停或蛇兔必补。</p></section>
<section class="card"><h2>代价与反例</h2><ul><li>蛇、兔仍在二、三栏，若再次缺失仍可分别拖断；没有0路时二、三同时必断，没有1路时单、三同时必断。</li><li>若与333前六零重，本修订三栏都必不完整。同六肖反案LL02把蛇兔放二栏时，零重情况下二栏仍有理论完成可能，但同栏保留仅2肖。</li><li>知道333后回放修订仍1栏，LL02为2栏，LL11复制已知333结果可得3栏；它们不是333的实际发布成绩。</li><li>已知35／40／45期固定回放零栏：修订9／10／13、初版12／13／16、LL08为7／8／10；窗口重叠、不是盲测。</li><li>假设49码等可能不放回，修订与初版整体零／1／2／3栏分布同为37.7588%／54.2386%／7.9659%／0.0366%；模型不是实际胜率。</li></ul></section>
<section class="card"><h2>40份逐期漏选</h2><p>40份混合来源留存中，按期×生肖共91次实际重肖，其中52次未选，33期至少漏一肖；不是52种不同生肖，也不是独立试验。历史来源和赛前时点未认证，329／330分球仍推定。</p><details><summary>展开40份逐期漏选明细</summary><div class="tablewrap"><table id="history"><thead><tr><th>期</th><th>前六实际重</th><th>其中选中</th><th>其中漏选</th><th>当期开出未选</th><th>与上期正式同肖</th><th>完整栏</th></tr></thead><tbody>'''+rows+'''</tbody></table></div></details><details><summary>展开14案事后对照</summary><div class="tablewrap"><table id="candidates"><thead><tr><th>案</th><th>单／二／三</th><th>正式重</th><th>同栏重</th><th>前六重</th><th>333回放栏</th><th>35／40／45零栏</th></tr></thead><tbody>'''+crows+'''</tbody></table></div></details><p>319、322、324仅是事后重建，未混入40份。逐期总体选案理由不等于某个落选肖有可证实的单独预测理由。</p></section>
<section class="card"><h2>完整资料与核验</h2><div class="links"><a href="2026334-rev1-analysis.md">完整修订报告</a><a href="2026334-rev1-missed-identities.csv">逐期漏选CSV</a><a href="2026334-rev1-missed-audit.json">逐期审计JSON</a><a href="2026334-rev1-candidates.csv">14案比较CSV</a><a href="2026334-rev1-design.json">修订设计与取舍</a><a href="2026334-rev1-candidate-audit.json">回放与模型明细</a><a href="2026334-rev1-independent-qc.json">独立复核</a><a href="2026334-rev1-brute.json">组合枚举</a><a href="2026334-rev1-verify.py">离线复验</a><a href="2026334-rev1.sha256">修订资料清单</a><a href="2026334-index.html">原334初版</a></div></section><p class="muted">官方来源、日期、目标映射、真实机制与赛前时点未认证；无法保证命中或收益。模拟手机不等于真实微信或iOS认证。</p></main></body></html>'''
index.write_text(htmltext,encoding='utf8');print(json.dumps({'status':'CREATED_NOT_YET_PUBLISHED','report':str(report),'report_sha256':H(report),'index':str(index),'index_sha256':H(index),'historical_rows':len(hist),'candidate_rows':len(cs),'selected':'LL01'},ensure_ascii=False,indent=2))
