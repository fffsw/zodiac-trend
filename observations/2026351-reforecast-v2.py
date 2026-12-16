#!/usr/bin/env python3
"""Reassess the published 2026351 v5 candidate using the frozen local history.

This is an append-only post-publication revision. It preserves the original candidate,
pre-registration, and 350 release archive, recalculates the declared windows directly
from the 2026351 input CSV, and applies one role reassignment supported by the primary
windows. It does not infer local draw status from third-party pages.
"""
from __future__ import annotations
import copy, csv, hashlib, html, json, math, re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations'; PRE=ROOT/'pre-registration'
ORDER=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
MAP={'鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
 '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
 '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
WINDOWS=[10,20,35,40,45,60,100,250]
ORIGINAL_COMMIT='732a5fd0bd0ac37baae6409ada847cc9bafa6a29'
PRIOR_REVIEW_COMMIT='013a35895c697fee91fade0bb1cfd34591038497'
REVIEW_DATE='2026-10-13'


def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path:Path):return json.loads(path.read_text(encoding='utf-8'))
def writej(path:Path,obj):
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def read_rows():
 path=OBS/'2026351-all7-draws.csv'
 with path.open(encoding='utf-8-sig',newline='') as f:
  reader=csv.DictReader(f)
  expected=['period','date','source']+[f'ball_{i}' for i in range(1,8)]+[f'zodiac_{i}' for i in range(1,8)]+['distinct_zodiacs','repeat_extra_balls']
  assert reader.fieldnames==expected,reader.fieldnames
  rows=[]
  for x in reader:
   rows.append({'period':int(x['period']),'date':x['date'],'source':x['source'],
    'numbers':[int(x[f'ball_{i}']) for i in range(1,8)],
    'zodiacs':[x[f'zodiac_{i}'] for i in range(1,8)]})
 assert len(rows)==1081 and rows[0]['period']==2024001 and rows[-1]['period']==2026350
 assert all(a['period']<b['period'] for a,b in zip(rows,rows[1:]))
 for r in rows:
  assert len(r['numbers'])==7 and len(set(r['numbers']))==7 and all(1<=n<=49 for n in r['numbers'])
  assert all(z in ORDER for z in r['zodiacs'])
 return rows

def qhit(k):return 1-math.comb(49-k,7)/math.comb(49,7)
def calc_metrics(rows):
 out={}
 for n in WINDOWS:
  cur=rows[-n:];prev=rows[-2*n:-n]
  assert len(cur)==len(prev)==n
  d={'current_periods':[cur[0]['period'],cur[-1]['period']],
     'previous_periods':[prev[0]['period'],prev[-1]['period']],'zodiacs':{}}
  for z in ORDER:
   cb=sum(r['zodiacs'].count(z) for r in cur);pb=sum(r['zodiacs'].count(z) for r in prev)
   ca=sum(z in r['zodiacs'] for r in cur);pa=sum(z in r['zodiacs'] for r in prev)
   k=len(MAP[z])
   d['zodiacs'][z]={'code_count_2026':k,'current_balls':cb,'previous_balls':pb,'delta_balls':cb-pb,
    'current_appearance_periods':ca,'previous_appearance_periods':pa,'delta_appearance_periods':ca-pa,
    'four_code_equivalent_delta_balls':round((cb-pb)*4/k,6),
    'four_code_equivalent_delta_appearance_periods':round((ca-pa)*qhit(4)/qhit(k),6)}
  out[str(n)]=d
 routes={}
 for z in ORDER:
  counts={str(num):sum(num in r['numbers'] for r in rows[-45:]) for num in MAP[z]}
  vals=sorted(counts.values(),reverse=True);total=sum(vals)
  routes[z]={'window_45_ball_counts_by_number':counts,
   'top_two_route_share':round(sum(vals[:2])/total,6) if total else 0}
 return {'windows':out,'routes_w45':routes}

def choose_candidate(original):
 old=original['selection']
 assert old['universe_zodiacs']==['馬','龍','狗','鷄','牛','鼠']
 assert old['A_zodiac']=='龍' and old['B_zodiac']=='狗'
 new=copy.deepcopy(old)
 new.update({'A_zodiac':'狗','B_zodiac':'龍','pair_zodiacs':['狗','龍'],
  'triple_zodiacs':['狗','鷄','牛'],'display_zodiacs':['馬','狗','龍','鷄','牛'],
  'shared_A_risk':'狗 is shared by pair and triple; if 狗 is absent, both combination columns are incomplete.'})
 assert new['universe_zodiacs']==old['universe_zodiacs']
 assert new['top_zodiac']==old['top_zodiac'] and set(new['display_zodiacs'])==set(old['display_zodiacs'])
 assert new['reserve_zodiacs']==old['reserve_zodiacs']
 assert new['display_codes_sorted']==old['display_codes_sorted'] and new['universe_codes_sorted']==old['universe_codes_sorted']
 return new

def exact_structural_baseline(selection):
 # Exact uniform 7-of-49 subset counts; identities are presence/absence, not ball totals.
 columns=[{selection['top_zodiac']},set(selection['pair_zodiacs']),set(selection['triple_zodiacs'])]
 dp={(0,0):1}
 for idx,z in enumerate(ORDER):
  k=len(MAP[z]);nxt={}
  for (used,mask),ways in dp.items():
   for take in range(min(k,7-used)+1):
    nm=mask | ((1<<idx) if take else 0)
    key=(used+take,nm)
    nxt[key]=nxt.get(key,0)+ways*math.comb(k,take)
  dp=nxt
 hist={str(i):0 for i in range(4)};individual={'top':0,'pair':0,'triple':0}
 for (used,mask),ways in dp.items():
  if used!=7:continue
  complete=[]
  for col in columns:
   cmask=sum(1<<ORDER.index(z) for z in col)
   complete.append((mask&cmask)==cmask)
  hist[str(sum(complete))]+=ways
  for name,ok in zip(individual,complete):
   if ok:individual[name]+=ways
 denominator=math.comb(49,7)
 assert sum(hist.values())==denominator
 return {'model':'uniform seven-number subset from 49; exact combinatorial structure only',
  'denominator':denominator,'distribution_complete_columns_0_1_2_3':{
   key:{'ways':ways,'probability':ways/denominator,'percent':100*ways/denominator} for key,ways in hist.items()},
  'individual_column_completion':{key:{'ways':ways,'probability':ways/denominator,'percent':100*ways/denominator} for key,ways in individual.items()},
  'shared_A_absence_ways':sum(ways for (used,mask),ways in dp.items() if used==7 and not(mask&(1<<ORDER.index(selection['A_zodiac'])))),
  'interpretation':'Structural baseline only; it neither estimates historical forecast accuracy nor changes any independent draw probability.'}

def pairwise_dominance(metrics, selected, excluded):
 results=[]
 for a in excluded:
  for b in selected:
   ok=all(metrics['windows'][str(n)]['zodiacs'][a]['four_code_equivalent_delta_balls'] >= metrics['windows'][str(n)]['zodiacs'][b]['four_code_equivalent_delta_balls']
      and metrics['windows'][str(n)]['zodiacs'][a]['four_code_equivalent_delta_appearance_periods'] >= metrics['windows'][str(n)]['zodiacs'][b]['four_code_equivalent_delta_appearance_periods']
      for n in (35,40,45))
   strict=any(metrics['windows'][str(n)]['zodiacs'][a]['four_code_equivalent_delta_balls'] > metrics['windows'][str(n)]['zodiacs'][b]['four_code_equivalent_delta_balls']
      or metrics['windows'][str(n)]['zodiacs'][a]['four_code_equivalent_delta_appearance_periods'] > metrics['windows'][str(n)]['zodiacs'][b]['four_code_equivalent_delta_appearance_periods']
      for n in (35,40,45))
   if ok and strict:results.append({'alternative':a,'selected':b})
 return results

def make_record(original,metrics,selection,source_review):
 roles={'馬':'Top','狗':'A · shared anchor','龍':'B · pair complement','鷄':'C · triple','牛':'D · triple','鼠':'reserve'}
 all_reviews=[]
 reasons={
  '鼠':'保留六肖内唯一替补，不展示：W35为+3/0、W40为+11/+4，但W45出镜期差−2，W100为−4/−4；W250转正(+19/+9)，反证并存。W45前二路线占60.0%，故不升入展示位。',
  '牛':'保留D、保留在六肖：W35/W40/W45为+6/+7、+2/+4、+2/+5，主窗均正；但W60为−5/−3、W250球差−3，信号弱于共享A狗，且不能据此提升为共享锚点。',
  '虎':'未入选：W35为0/+2，但W40/W45转为−11/−7、−17/−13，W60也−16/−13；W250略正(+2/+4)不足以抵消连续主窗走弱。',
  '兔':'未入选：W20短端+3/+3，但W35/W40/W45分别−10/−6、−11/−9、−6/−6；W60/W100近中性、W250混合，主窗未修复。',
  '龍':'保留为B并留在二肖：W35/W40/W45为+3/0、+6/+2、+12/+6，W10/W20和W250也正向；W100为−4/−4且W45前二路线占66.7%，故仍是有支持但更集中的配对补位，不再作共享A。',
  '蛇':'未入选：W20+1/+1、W60+5/+6短背景有改善，但W35/W40/W45均负(−3/−4、−7/−6、−4/−3)，W250为−30/−24，时间尺度背离。',
  '馬':'保留Top并展示：按五码等效后W35/W40球差轻负、出镜差各约+0.85，W45转为+4.80/+5.11；W60/W250等效差为+7.20/+5.11、+32.00/+23.85，W100为−5.60/−1.70。W45前二路线占45.7%，较分散。狗在主窗、W60/W100均更强，但狗已承接共享A；Top马是覆盖/分散角色，不宣称近期强于狗。',
  '羊':'未入选：W35 +3/+4、W40 0/+2之后，W45转为−6/−3；W60/W100混合，W250−38/−17，缺少持续主窗支持。',
  '猴':'未入选：W10/W20分别+3/+3、+1/+3，但W40/W45为−5/−4、−7/−6，W60/W100/W250持续负；W45前二路线占77.8%，短端改善不足以改池。',
  '鷄':'保留C并展示：W35−1/−1是反证，W40/W45转正(+5/+5、+6/+3)，W100/W250为+8/+7、+21/+14；W20−3/−4，且46号路线集中风险保留。',
  '狗':'升为共享A并展示：W35/W40/W45为+8/+6、+16/+10、+14/+8，三窗球差与出镜差均高于龍；W60/W100也强正。反证是W10/W20为−2/−4、−4/−1，W250球差仅+1，故这是按主窗优先级作的角色调整而非无条件排序。',
  '豬':'未入选：W35/W40/W45均负(−7/−8、−5/−6、−5/−6)，W60−11/−8；虽然W100+9/+12，W250−10/−5，尚无连续主窗修复。'}
 all_reviews=[]
 for z in ORDER:
  if z in selection['display_zodiacs']:status='displayed'
  elif z in selection['reserve_zodiacs']:status='universe reserve'
  elif z in selection['universe_zodiacs']:status='universe'
  else:status='not selected'
  all_reviews.append({'zodiac':z,'status':status,'role':roles.get(z),
    'primary_windows':{str(n):metrics['windows'][str(n)]['zodiacs'][z] for n in (35,40,45)},
    'short_windows':{str(n):metrics['windows'][str(n)]['zodiacs'][z] for n in (10,20)},
    'context_windows':{str(n):metrics['windows'][str(n)]['zodiacs'][z] for n in (60,100,250)},
    'w45_routes':metrics['routes_w45'][z],'review_note':reasons[z]})
 dominance=pairwise_dominance(metrics,selection['universe_zodiacs'],[z for z in ORDER if z not in selection['universe_zodiacs']])
 dragon=metrics['windows'];routes=metrics['routes_w45']
 compare={}
 for n in WINDOWS:
  compare[str(n)]={}
  for z in ('狗','龍'):
   compare[str(n)][z]=dragon[str(n)]['zodiacs'][z]
 compare['route_concentration_w45']={z:routes[z]['top_two_route_share'] for z in ('狗','龍')}
 source_time=source_review['project_target']['timeline_check']
 structural=exact_structural_baseline(selection)
 initial_structural=exact_structural_baseline(original['selection'])
 assert structural['distribution_complete_columns_0_1_2_3']==initial_structural['distribution_complete_columns_0_1_2_3']
 forum_group=['鼠','兔','龍','蛇','猴','鷄']
 forum_overlap=[z for z in ORDER if z in forum_group and z in selection['universe_zodiacs']]
 forum_only=[z for z in forum_group if z not in selection['universe_zodiacs']]
 return {
  'schema_version':'2026351-post-publication-reforecast-v2',
  'record_type':'append-only post-publication candidate revision',
  'target_period':2026351,'analysis_cutoff_period':2026350,
  'review_context_date':REVIEW_DATE,'review_timezone':'Asia/Hong_Kong',
  'original_release_commit':ORIGINAL_COMMIT,'review_publication_commit':PRIOR_REVIEW_COMMIT,
  'original_candidate_path':'observations/archive/2026351-initial-release/snapshot/observations/2026351-candidate.json',
  'original_candidate_sha256':sha(OBS/'archive/2026351-initial-release/snapshot/observations/2026351-candidate.json'),
  'original_preregistration_path':'pre-registration/2026351.json',
  'original_preregistration_sha256':sha(PRE/'2026351.json'),
  'input_path':'observations/2026351-all7-draws.csv','input_sha256':sha(OBS/'2026351-all7-draws.csv'),
  'is_original_preregistration':False,'is_official_draw_status_confirmation':False,
  'draw_status':source_review['project_target']['status_of_2026351_draw'],
  'publication_status':'APPROVED_FOR_DEPLOYMENT_WITH_TEMPORAL_CAVEAT',
  'publication_authorization':'用户明确授权重新审视并修改候选；沿用已给出的带日期/来源提示发布授权。',
  'selection_change':{
   'changed':True,'basis':'manual v5.0 role reassessment; the primary windows W35/W40/W45 retain their stated priority; no composite score or lottery claim.',
   'roles':{'A':{'from':'龍','to':'狗'},'B':{'from':'狗','to':'龍'}},
   'pair':{'before':['龍','狗'],'after':selection['pair_zodiacs'],'membership_unchanged':True},
   'triple':{'before':['龍','鷄','牛'],'after':selection['triple_zodiacs']},
   'universe_unchanged':True,'top_unchanged':True,'display_membership_unchanged':True,'display_order_changed':True,'reserve_unchanged':True,
   'number_sets_unchanged':True,
   'reason':'狗 has the stronger shared-anchor case under the explicitly primary W35/W40/W45 windows: it leads 龍 on both calibrated ball and appearance deltas in all three windows, also leads W60/W100, and has a lower W45 top-two route share. 龍 leads on W10/W20 and W250; these remain explicit counterevidence.'},
  'column_review':{
   'Top':{'before':'馬','after':'馬','decision':'retain as the independent coverage slot; 馬 has W60/W250 support and broader W45 routes, while 狗 is assigned shared A. Dog leads the primary windows and this is an explicit trade-off, not a claim that horse is hotter.'},
   'A':{'before':'龍','after':'狗','decision':'move the shared anchor to 狗 based on all three primary windows.'},
   'B':{'before':'狗','after':'龍','decision':'retain both pair members; 龍 becomes B because it remains positive in the primary windows and strong at W250, despite W100/route-concentration risk.'},
   'C':{'before':'鷄','after':'鷄','decision':'retain; W40/W45 and W100/W250 support, with W20/W35 counterevidence.'},
   'D':{'before':'牛','after':'牛','decision':'retain; all three primary windows are positive, while W60/W250 caution against elevating it to shared A.'},
   '二肖':{'before':['龍','狗'],'after':selection['pair_zodiacs'],'membership_unchanged':True},
   '三肖':{'before':['龍','鷄','牛'],'after':selection['triple_zodiacs'],'reason':'replace the anchor identity with 狗; retain 鷄 and 牛.'},
   '六肖':{'before':original['selection']['universe_zodiacs'],'after':selection['universe_zodiacs'],'unchanged':True},
   '展示/替补':{'display_before':original['selection']['display_zodiacs'],'display_after':selection['display_zodiacs'],'display_membership_unchanged':True,'display_order_changed':True,'reserve_before':original['selection']['reserve_zodiacs'],'reserve_after':selection['reserve_zodiacs'],'reserve_unchanged':True},
   '码集':{'display_21_unchanged':True,'universe_25_unchanged':True}},
  'primary_window_comparison_dog_vs_dragon':compare,
  'exact_structural_baseline':{'current_revision':structural,'initial_candidate':initial_structural,
    'same_complete_column_distribution':True,'interpretation':'The identity of the shared four-code anchor changes, but the exact aggregate distribution is unchanged; this is a descriptive uniform-draw combinatorial baseline, not an accuracy forecast.'},
  'external_forum_overlap':{'source_url':'https://909922.com/bbs.aspx?id=amsmh065',
    'page_claimed_group':forum_group,'overlap_with_current_six':forum_overlap,'overlap_count':len(forum_overlap),
    'forum_only_zodiacs':forum_only,'current_only_zodiacs':[z for z in selection['universe_zodiacs'] if z not in forum_group],
    'relevance':'The page labels a generic small-zodiac group for 351, not a verified same-local-issue forecast; record the overlap descriptively but do not change selection weight.'},
  'strict_primary_window_dominance_tests':{'definition':'An excluded zodiac dominates a selected-universe zodiac only if its four-code-equivalent ball and appearance deltas are at least as high in each of W35, W40, W45 and strictly higher in at least one.',
    'excluded_over_selected_pairs':dominance,'count':len(dominance)},
  'all_12_zodiac_review':all_reviews,
  'external_sources':{'prior_review_path':'observations/2026351-reforecast-evidence.json',
    'external_forecast_weight':0,
    'reason':'The 909922 forum page lists 鼠、兔、龍、蛇、猴、鷄 as a generic 351 small-zodiac group: 3 overlap the current six (鼠、龍、鷄), while 兔、蛇、猴 are forum-only and 馬、狗、牛 are current-only. The page does not establish a verified same-local-issue forecast or audited skill; this overlap is considered descriptively, not as candidate weight. Other third-party status/after-result claims conflict and the HKJC sequence is different.'},
  'candidate':selection,
  'limitations':['Rolling windows overlap and are descriptive, not independent evidence.','No historical window changes fair-draw odds or establishes predictive advantage.',
    'The 2026350 input is a user-provided screenshot transcription, not an independently authenticated draw result.',
    'Local 2026351 status remains unverified; do not say it is pending or settled or conflate it with HKJC 26/133.',
    f"The screenshot timestamp {source_time['user_screenshot_timestamp_for_2026350']} is later than the review date {REVIEW_DATE}; retain it only as unverified source metadata."]
 }

def format_delta(metrics,z,n):
 x=metrics['windows'][str(n)]['zodiacs'][z]
 b=x['four_code_equivalent_delta_balls'];p=x['four_code_equivalent_delta_appearance_periods']
 return f'{b:+.2f}/{p:+.2f}'

def make_report(record,metrics):
 rows=[]
 for z in ORDER:
  review=next(x for x in record['all_12_zodiac_review'] if x['zodiac']==z)
  role=review['role'] or review['status']
  primary=' | '.join(format_delta(metrics,z,n) for n in (35,40,45))
  short='; '.join(f"W{n} {metrics['windows'][str(n)]['zodiacs'][z]['delta_balls']:+d}/{metrics['windows'][str(n)]['zodiacs'][z]['delta_appearance_periods']:+d}" for n in (10,20))
  context='; '.join(f"W{n} {metrics['windows'][str(n)]['zodiacs'][z]['delta_balls']:+d}/{metrics['windows'][str(n)]['zodiacs'][z]['delta_appearance_periods']:+d}" for n in (60,100,250))
  rows.append(f'|{z}|{role}|{primary}|{short}|{context}|')
 review_bullets='\n'.join(f"- **{x['zodiac']}（{x['role'] or x['status']}）：**{x['review_note']}" for x in record['all_12_zodiac_review'])
 dog=metrics['windows'];routes=metrics['routes_w45']
 comp=[]
 for n in (10,20,35,40,45,60,100,250):
  a=dog[str(n)]['zodiacs']['狗'];b=dog[str(n)]['zodiacs']['龍']
  comp.append(f"|W{n}|{a['delta_balls']:+d}/{a['delta_appearance_periods']:+d}|{b['delta_balls']:+d}/{b['delta_appearance_periods']:+d}|")
 selection=record['candidate']
 return f'''# 2026351本地数据完整复核与候选修订 v2\n\n> **本次确实修订了候选角色。**将共享位A从龍调整为狗、B从狗调整为龍；二肖成员集合仍是龍＋狗，但三肖由龍＋鷄＋牛改为狗＋鷄＋牛。六肖、Top馬、展示五肖成员、鼠替补及号码集合不变；展示次序按新A/B角色列为馬、狗、龍、鷄、牛。\n>\n> 这是发布后的追加修订，不是新的“赛前预注册”，也不覆盖[原351预注册](../pre-registration/2026351.json)、[初次351快照](archive/2026351-initial-release/README.md)或[350冻结档案](archive/2026350-release-snapshot/README.md)。开奖状态仍未独立核实；不宣称本地351待开奖或已结算。\n\n## 为什么这次要改A/B角色\n\nv5.0原定W35/W40/W45为主窗，W10/W20为短窗，W60/W100/W250作背景。复核后，狗在**三个主窗的球差与出镜期差均高于龍**：W35为`+8/+6`对`+3/0`，W40为`+16/+10`对`+6/+2`，W45为`+14/+8`对`+12/+6`。W60/W100也由狗领先，W45前二号码路线占比分别为{routes['狗']['top_two_route_share']*100:.1f}%与{routes['龍']['top_two_route_share']*100:.1f}%。因此在需要指定一个会同时影响二、三肖的共享A时，依既定主窗优先级把狗设为A，龍退为二肖B。\n\n这不是“狗处处都更强”：龍在W10/W20与W250明显占优；狗在W10/W20为负，近端减速是重要反证。这个角色调整是人工、描述性的取舍，不是统计显著性检验，也不证明预测准确率提高。共享A仍有共因风险，只是A从龍换成狗。\n\n### 狗与龍的逐窗对照（原始球差/出镜期差）\n\n|窗口|狗|龍|\n|---|---:|---:|\n{chr(10).join(comp)}\n\n## 十二肖复核表\n\n主窗格为“四码等效球差/出镜期差”；四码肖与原值相同，五码馬按原v5.0既定校准。短窗和背景格保留原始差值，不跨尺度加总。\n\n|生肖|当前角色|W35|W40|W45|短窗 W10 / W20|背景 W60 / W100 / W250|\n|---|---|---:|---:|---:|---|---|\n{chr(10).join(rows)}\n\n### 逐肖判断（12肖全列）\n\n{review_bullets}\n\n### 六肖池、展示与替补\n\n落选的虎、兔、蛇、羊、猴、豬中，没有一个在W35/W40/W45同时严格支配任何当前入选肖的“四码等效球差”和“出镜期差”（两项均不得低于，且至少一项严格更高）。因此保留六肖池不是因为落选肖没被看过，而是主窗未显示足以同时替换某一入选身份的双指标优势。鼠仍是唯一替补：W35/W40与W250有支撑，但W45出镜差、W100及路线集中反向，不升入展示位。该逐对敏感性检验不构成排名或预测模型。\n\n## 当前条件候选与栏位决定\n\n- **六肖：**{'、'.join(selection['universe_zodiacs'])}；**Top：**{selection['top_zodiac']}。\n- **A–D：**A狗（共享锚）、B龍（二肖补位）、C鷄、D牛。\n- **二肖：**{'＋'.join(selection['pair_zodiacs'])}（成员不变，只调整A/B角色次序）；**三肖：**{'＋'.join(selection['triple_zodiacs'])}（共享锚龍改狗）。\n- **展示五肖：**{'、'.join(selection['display_zodiacs'])}；**替补：**{'、'.join(selection['reserve_zodiacs'])}。\n- **展示21码：**`{' '.join(f'{n:02d}' for n in selection['display_codes_sorted'])}`。\n- **六肖25码：**`{' '.join(f'{n:02d}' for n in selection['universe_codes_sorted'])}`。\n\n### Top马为何保留（不是说马强于狗）\n\nTop也重新评估过。按既定主窗，狗明显强于馬，特别是W35/W40/W45的球差/出镜差依次为狗`+8/+6、+16/+10、+14/+8`，馬五码校准后约`−2.40/+0.85、−0.80/+0.85、+4.80/+5.11`；因此若只按短中窗强度排一位，馬不应被说成高于狗。仍保留Top馬，是因为原v5.0采用Top与A–D分离的coverage结构：按五码→四码等效，馬W60为`+7.20/+5.11`、W250为`+32.00/+23.85`（原始W250差+40/+28）；W45前二路线占比45.7%（狗61.8%），可作为较分散的独立栏位。反证同样明确：W60/W100主窗外对比中狗不弱，W35/W40/W45狗都更强，且狗W250为`+1/+7`；因此Top馬不是趋势排名冠军，而是以最长背景窗与路线分散换取的独立覆盖位，狗已进入共享A并同时影响二、三肖。该选择是结构分散与主窗强度之间的人工权衡，非得分排序或概率优势。\n\n新候选的精确均匀7/49结构基线由组合计数复核：0/1/2/3个完整栏位分别为{', '.join(f"{k}栏 {v['percent']:.3f}%" for k,v in record['exact_structural_baseline']['current_revision']['distribution_complete_columns_0_1_2_3'].items())}；改共享锚的生肖身份后，这个聚合分布与初版相同。它只描述固定栏目结构在均匀抽取下的组合关系，不是历史命中率，也不表示预测改善。\n\n## 外部来源如何进入本次判断\n\n此前检索记录详见[来源复核证据](2026351-reforecast-evidence.json)。[909922论坛页](https://909922.com/bbs.aspx?id=amsmh065)列出“351小肖”组鼠、兔、龍、蛇、猴、鷄；与本次六肖重合鼠、龍、鷄，共3/6；论坛独有兔、蛇、猴，本次独有馬、狗、牛。这个比对说明名单并非相同，但页面无法证明它是与本地351匹配、在开奖前冻结的可审计预测，也没有经过核验的命中记录，故只作相关性检查，**权重为0**。其它页面期号不一致，且待开奖/已开奖/事后命中说法互相冲突；香港赛马会26/133也不是本地2026351。外部来源影响的是期号匹配与可信度筛除，不替代本地数据判断。\n\n**这次A/B与三肖调整来自冻结本地数据按预定窗口重审，不是论坛投票。**\n\n350结果仍只按用户截图转录，未独立认证。截图标示`2026-12-16 21:32:32`，晚于本次记录的复核日期`{REVIEW_DATE}`；按用户授权，时序只作公开提示、不作发布阻断，也不据此推断开奖状态。\n\n## 审计与版本\n\n- [独立修订候选JSON](2026351-candidate-v2.json) · [完整机器复核与十二肖窗口明细](2026351-reforecast-v2.json) · [修订登记](../pre-registration/2026351-reforecast-v2.json)。\n- [原v5.0候选](2026351-candidate.json)、[原人工决定](2026351-manual-decisions.json)、[原预注册](../pre-registration/2026351.json)原样保留；[初次351快照](archive/2026351-initial-release/README.md)可逐项核验。当前修订版本另有[发布档案索引](archive/2026351-reforecast-v2-release/README.md)。\n- [首次公开来源复核记录](2026351-reforecast.md)保留为修订前审查档案；本页是其后的本地数据复核与人工角色修订。\n- 350原结算、350截图来源记录与350冻结快照不修改；该修订也不回填或确认本地351开奖结果。\n'''

def update_chart(selection):
 p=ROOT/'zodiac_trend.html';text=p.read_text(encoding='utf-8')
 pattern=r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\}); let COLS='
 m=re.search(pattern,text,re.S);assert m,'dashboard manual map not found'
 configs=json.loads(m.group(1))
 old=configs.get('2026350');assert old and old['U']==[6,4,10,9,1,0]
 configs['2026350']={'U':[6,4,10,9,1,0],'top':6,'A':10,'B':4,'C':9,'D':1,'top_overlap_mode':'coverage'}
 text=text[:m.start()]+'const MANUAL_SITE_DECISIONS_V50='+json.dumps(configs,ensure_ascii=False,separators=(',',':'))+'; let COLS='+text[m.end():]
 text=re.sub(r'// 2026350键：[^\n]*\n','',text)
 comment='// 2026350键：351本地重审修订v2；Top馬，A=狗，B=龍，C=鷄，D=牛，鼠替补；修订理由见observations/2026351-reforecast-v2.md。\n'
 marker='function _manualDecisionV50(){';assert marker in text
 text=text.replace(marker,comment+marker,1)
 p.write_text(text,encoding='utf-8')

def update_index_page(selection,report):
 p=OBS/'2026351-index.html';text=p.read_text(encoding='utf-8')
 text=text.replace('content="2026351 v5.0 manual candidate and 2026350 settlement review."','content="2026351 local data re-review and conditional candidate revision v2."',1)
 text=text.replace('<title>2026351人工候选 · 2026350复盘</title>','<title>2026351候选修订v2 · 350复盘</title>',1)
 text=text.replace('<h1>2026351 条件候选与350期复盘</h1>','<h1>2026351条件候选（本地复核修订 v2）与350期复盘</h1>',1)
 text=text.replace('<h2>2026351候选</h2>','<h2>2026351候选（本地复核修订 v2）</h2>',1)
 text=text.replace('<a href="2026351-candidate.json">候选JSON</a>','<a href="2026351-candidate.json">初版v5候选JSON（未覆盖）</a><a href="2026351-candidate-v2.json">当前修订候选JSON</a><a href="2026351-reforecast-v2.json">修订记录JSON</a>',1)
 text=text.replace('<a href="2026351-analysis.md">完整分析（含失败原因）</a>','<a href="2026351-analysis.md">初版v5分析（含350失败复盘）</a><a href="2026351-reforecast-v2.md">当前v2全12肖复核</a>',1)
 text=text.replace('<a href="2026351-manual-decisions.json">十二肖与PREV复核</a>','<a href="2026351-manual-decisions.json">初版v5十二肖/PREV审计</a>',1)
 text=text.replace('<a href="../pre-registration/2026351.json">预注册</a>','<a href="../pre-registration/2026351.json">初始预注册（未覆盖）</a>',1)
 text=text.replace('<b>二肖</b><strong>龍 ＋ 狗</strong>','<b>二肖</b><strong>狗 ＋ 龍</strong>',1)
 text=text.replace('<b>三肖</b><strong>龍 ＋ 鷄 ＋ 牛</strong>','<b>三肖</b><strong>狗 ＋ 鷄 ＋ 牛</strong>',1)
 text=text.replace('<b>展示五肖</b><strong>馬 · 龍 · 狗 · 鷄 · 牛</strong>','<b>展示五肖</b><strong>馬 · 狗 · 龍 · 鷄 · 牛</strong>',1)
 text=text.replace('Coverage；Top馬与A–D分离，二/三肖共享A=龍。共享A仍有共同失手风险。','Coverage；Top馬与A–D分离，二/三肖共享A=狗。共享A仍有共同失手风险。',1)
 old_heading='<h2>公开来源二次复核（用户授权发布）</h2>'
 if old_heading in text:text=text.replace(old_heading,'<h2>首次公开来源复核（历史记录）</h2>',1)
 text=text.replace('<strong>复核结论：</strong>保留同一候选；','<strong>当时结论：</strong>保留v5.0原候选（后续已另存本地数据修订v2）；',1)
 text=text.replace('用户授权按此版本上线；时间戳','当时用户授权按来源复核版上线；时间戳',1)
 card='''<section class="card"><h2>本地12肖复核与候选修订 v2</h2><p><strong>本次调整：</strong>共享A由龍改为狗，B由狗改为龍；二肖成员仍为龍、狗，三肖由龍＋鷄＋牛改为狗＋鷄＋牛。六肖、Top馬、展示五肖成员、鼠替补及21/25码不变（显示顺序随A/B调整）。</p><p class="muted"><strong>主窗依据：</strong>狗在W35/W40/W45的球差/出镜期差为+8/+6、+16/+10、+14/+8，三窗均高于龍的+3/0、+6/+2、+12/+6；W10/W20及W250对龍有利，作为反证保留。</p><p class="muted"><strong>Top复核：</strong>Top仍为馬，但不是因为馬主窗强于狗；馬的W250原始差+40/+28（四码等效+32/+23.85）、W45路线较分散，而狗承接共享A并影响二、三肖。该coverage权衡不代表胜率提高。</p><p class="muted"><strong>状态与授权：</strong>本地351开奖状态未独立确认，不声称待开奖或已结算。350截图日期仍按未核实来源信息标示；本次修订按用户明确授权发布。论坛“小肖”组与本候选仅3/6重合，且非可核验同期期预测，外部权重为0。</p><div class="links"><a href="2026351-reforecast-v2.md">修订理由与12肖复核</a><a href="2026351-candidate-v2.json">当前修订候选</a><a href="2026351-reforecast-v2.json">机器审计明细</a><a href="../pre-registration/2026351-reforecast-v2.json">修订登记</a><a href="archive/2026351-reforecast-v2-release/README.md">v2版本档案</a><a href="2026351-candidate.json">初版v5候选</a></div></section>'''
 start_marker='<section class="card"><h2>350原候选结算</h2>'
 if card not in text:
  assert text.count(start_marker)==1
  text=text.replace(start_marker,card+start_marker,1)
 else:
  # Keep the v2 card singular when the script is rerun.
  text=re.sub(r'<section class="card"><h2>本地12肖复核与候选修订 v2</h2>[\s\S]*?</section>',card,text,count=1)
 p.write_text(text,encoding='utf-8')

def update_readmes(selection):
 U='、'.join(selection['universe_zodiacs']);display='、'.join(selection['display_zodiacs'])
 pair='＋'.join(selection['pair_zodiacs']);triple='＋'.join(selection['triple_zodiacs'])
 codes=' '.join(f'{n:02d}' for n in selection['display_codes_sorted'])
 universe_codes=' '.join(f'{n:02d}' for n in selection['universe_codes_sorted'])
 current=f'''## 351本地复核修订 v2（非官方条件候选）\n\n- 截点350，目标351。六肖：{U}；Top馬；A=狗、B=龍；二肖{pair}；三肖{triple}；展示{display}；鼠替补。二/三肖共享A=狗。\n- 展示21码：`{codes}`；Universe25码：`{universe_codes}`。本次仅调整A/B角色及三肖；六肖、Top、展示五肖成员、替补与21/25码不变（显示顺序随A/B调整为馬、狗、龍、鷄、牛）。主窗证据与短窗反证见[完整复核报告](observations/2026351-reforecast-v2.md)。\n- [351说明页](observations/2026351-index.html) · [当前修订候选](observations/2026351-candidate-v2.json) · [复核记录JSON](observations/2026351-reforecast-v2.json) · [修订登记](pre-registration/2026351-reforecast-v2.json) · [初版v5候选](observations/2026351-candidate.json) · [初始预注册](pre-registration/2026351.json) · [v2发布档案](observations/archive/2026351-reforecast-v2-release/README.md) · [SHA-256](observations/2026351.sha256)。\n- 日期/来源提示：350用户截图标示时间为2026-12-16 21:32:32，晚于复核日期2026-10-13；该时间未独立核验。本地351开奖状态未核实，不称待开奖或已结算。\n- [首次公开来源复核档案](observations/2026351-reforecast.md)与[来源证据](observations/2026351-reforecast-evidence.json)仍保留；未核实论坛和非本期期号的外部预测权重为0。\n\n'''
 root=ROOT/'README.md';text=root.read_text(encoding='utf-8')
 text=re.sub(r'(?ms)^## 351[^\n]*\n.*?(?=^## 350已发布候选结算)',current,text,count=1)
 root.write_text(text,encoding='utf-8')
 obsread=OBS/'README.md';text=obsread.read_text(encoding='utf-8')
 obssec=f'''## 351本地复核修订 v2（非官方条件候选）\n\n- 六肖{U}；Top馬；A=狗、B=龍；二肖{pair}；三肖{triple}；展示五肖{display}；鼠替补。共享A=狗。\n- [当前说明页](2026351-index.html) · [本地重审报告](2026351-reforecast-v2.md) · [当前候选JSON](2026351-candidate-v2.json) · [完整复核JSON](2026351-reforecast-v2.json) · [修订登记](../pre-registration/2026351-reforecast-v2.json) · [v2发布档案](archive/2026351-reforecast-v2-release/README.md) · [SHA](2026351.sha256)。\n- [初版v5候选](2026351-candidate.json)、[初版人工裁决](2026351-manual-decisions.json)、[原预注册](../pre-registration/2026351.json)不覆盖；[初次351冻结快照](archive/2026351-initial-release/README.md)保留。\n- 日期/来源提示：350截图时间仍未独立核验；本地351开奖状态未知，不宣称待开奖或已结算。\n\n'''
 text=re.sub(r'(?ms)^## 351[^\n]*\n.*?(?=^## 350结算)',obssec,text,count=1)
 obsread.write_text(text,encoding='utf-8')
 pr=PRE/'README.md';text=pr.read_text(encoding='utf-8')
 add='''- [独立候选JSON](../observations/2026351-candidate-v2.json) · [发布后本地数据复核修订v2记录](2026351-reforecast-v2.json) · [12肖对照与修订理由](../observations/2026351-reforecast-v2.md) · [v2发布档案索引](../observations/archive/2026351-reforecast-v2-release/README.md)。这是另存的发布后人工修订记录；初版2026351预注册不覆盖。\n'''
 if add.strip() not in text:
  needle='- [发布后的来源复核记录](2026351-reforecast.json)'
  if needle in text:
   end=text.find('\n',text.index(needle))
   text=text[:end+1]+add+text[end+1:]
  else:text=text.rstrip()+'\n\n'+add
 pr.write_text(text,encoding='utf-8')

def update_observations_index(selection):
 p=OBS/'index.html';text=p.read_text(encoding='utf-8')
 text=text.replace('当前为351 v5.0候选复核版','当前为351本地复核修订v2',1)
 text=text.replace('走势图所载本地350记录按用户截图保留；351 v5.0二次复核版按用户指示发布，仍附日期/来源提示。复核日2026-10-13早于截图标示的2026-12-16，该时间未独立核验。','走势图所载本地350记录按用户截图保留；当前351展示为本地数据复核修订v2，旧候选与原始预注册另存。复核日期2026-10-13；350截图标示2026-12-16，未独立核验；本地351开奖状态未知。',1)
 pat=r'(?s)<section class="card">\s*<h2>351[^<]*</h2>.*?</section>'
 m=re.search(pat,text);assert m,'351 observations-index card not found'
 card=f'''<section class="card">\n<h2>351本地复核修订 v2（非官方条件候选）</h2>\n<p><strong>当前方案：</strong>六肖{ '、'.join(selection['universe_zodiacs'])}；Top馬；A=狗、B=龍；二狗＋龍；三狗＋鷄＋牛；展示五肖{ '、'.join(selection['display_zodiacs'])}；鼠替补。共享A=狗。</p>\n<p><strong>修订点：</strong>原A龍/B狗调整为A狗/B龍；二肖成员集合不变，三肖改为狗＋鷄＋牛；展示五肖成员不变、显示顺序随A/B更新。仅依据本地原始窗口数据重审主窗角色，保留短窗与W250对龍有利的反证。</p>\n<p><strong>号码集合：</strong><code>{' '.join(f'{n:02d}' for n in selection['display_codes_sorted'])}</code></p>\n<ul><li><a href="2026351-index.html">当前351说明页</a> · <a href="2026351-reforecast-v2.md">修订与12肖复核</a> · <a href="2026351-candidate-v2.json">当前修订候选</a> · <a href="2026351-reforecast-v2.json">机器审计记录</a> · <a href="../pre-registration/2026351-reforecast-v2.json">修订登记</a></li><li><a href="2026351-candidate.json">初版v5候选</a> · <a href="../pre-registration/2026351.json">原始预注册（未覆盖）</a> · <a href="archive/2026351-initial-release/README.md">初次351快照</a> · <a href="archive/2026351-reforecast-v2-release/README.md">v2版本档案</a></li></ul>\n<p class="muted"><strong>状态限制：</strong>本地351开奖状态未独立确认；不声称待开奖或已结算。350截图所示日期未核验，外部论坛预测权重为0。</p>\n</section>'''
 text=text[:m.start()]+card+text[m.end():]
 p.write_text(text,encoding='utf-8')

def update_surfaces(selection,record,metrics):
 update_chart(selection)
 update_index_page(selection,None)
 update_readmes(selection)
 update_observations_index(selection)
 report=make_report(record,metrics)
 (OBS/'2026351-reforecast-v2.md').write_text(report,encoding='utf-8')
 candidate_doc={'schema_version':'2026351-v5-candidate-revision-v2','status':'conditional_manual_candidate_nonofficial_postpublication_revision',
  'record_type':'standalone revised candidate; not an original or prospective preregistration',
  'target_period':2026351,'analysis_cutoff_period':2026350,'review_context_date':REVIEW_DATE,
  'input_commitment':{'path':'observations/2026351-all7-draws.csv','sha256':record['input_sha256'],'rows':1081,'latest_period':2026350},
  'prior_candidate_path':'observations/2026351-candidate.json','prior_candidate_sha256':record['original_candidate_sha256'],
  'original_preregistration_path':'pre-registration/2026351.json','original_preregistration_sha256':record['original_preregistration_sha256'],
  'revision_record_path':'observations/2026351-reforecast-v2.json','analysis_path':'observations/2026351-reforecast-v2.md',
  'is_original_preregistration':False,'is_official_draw_status_confirmation':False,
  'selection':selection,'draw_status':record['draw_status'],'limitations':record['limitations']}
 writej(OBS/'2026351-candidate-v2.json',candidate_doc)
 writej(OBS/'2026351-reforecast-v2.json',record)
 preg={'schema_version':'2026351-post-publication-revision-register-v2','record_type':'post-publication candidate revision; not the original preregistration',
  'target_period':2026351,'analysis_cutoff_period':2026350,'review_context_date':REVIEW_DATE,
  'is_original_preregistration':False,'is_official_draw_status_confirmation':False,
  'original_preregistration_path':'pre-registration/2026351.json',
  'original_candidate_path':'observations/archive/2026351-initial-release/snapshot/observations/2026351-candidate.json',
  'prior_candidate_path':'observations/2026351-candidate.json','current_candidate_path':'observations/2026351-candidate-v2.json',
  'revision_record_path':'observations/2026351-reforecast-v2.json','current_report_path':'observations/2026351-reforecast-v2.md','input_path':'observations/2026351-all7-draws.csv',
  'prior_candidate_sha256':record['original_candidate_sha256'],'current_candidate_sha256':sha(OBS/'2026351-candidate-v2.json'),'input_sha256':record['input_sha256'],
  'selection_unchanged':False,'draw_status':record['draw_status'],
  'selection_change':record['selection_change'],'candidate':selection,
  'external_forecast_weight':0,'publication_status':record['publication_status'],
  'publication_authorization':record['publication_authorization'],
  'caveats':record['limitations']}
 writej(PRE/'2026351-reforecast-v2.json',preg)
 print(json.dumps({'status':'PASS_2026351_REFORECAST_V2','target_period':2026351,
  'prior_A':'龍','current_A':selection['A_zodiac'],'prior_triple':['龍','鷄','牛'],
  'current_triple':selection['triple_zodiacs'],'primary_dominance_tests':record['strict_primary_window_dominance_tests']['count'],
  'external_forecast_weight':0,'report':'observations/2026351-reforecast-v2.md'},ensure_ascii=False,indent=2))

def main():
 rows=read_rows();metrics=calc_metrics(rows)
 orig=load(OBS/'2026351-candidate.json');source=load(OBS/'2026351-reforecast-evidence.json')
 assert orig['input_commitment']['sha256']==sha(OBS/'2026351-all7-draws.csv'),'source CSV hash differs from original candidate commitment'
 snapshot=OBS/'archive/2026351-initial-release/snapshot'
 assert (PRE/'2026351.json').read_bytes()==(snapshot/'pre-registration/2026351.json').read_bytes(),'original pre-registration is not the frozen initial version'
 assert sha(snapshot/'observations/2026351-candidate.json')=='b575d37ceec69f5ffe6474cc5e707bc769f39017592fbc4a105cf46f259efe4b'
 assert sha(OBS/'2026351-candidate.json')==sha(snapshot/'observations/2026351-candidate.json'),'initial candidate changed'
 selection=choose_candidate(orig)
 record=make_record(orig,metrics,selection,source)
 update_surfaces(selection,record,metrics)

if __name__=='__main__':main()
