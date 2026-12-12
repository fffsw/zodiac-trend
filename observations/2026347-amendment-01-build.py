#!/usr/bin/env python3
"""Create an additive, pre-draw amendment for the 2026347 candidate.

The original pre-registration is never overwritten. This script computes an
explicit multi-window score from the frozen 2026347 input, checks that 347 is
still absent from both public endpoints, records amendment-01, updates the
current dashboard and landing pages, and retains a v0 snapshot.
"""
from __future__ import annotations
import argparse, csv, hashlib, html, json, math, re, shutil, urllib.request
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]
OBS=ROOT/'observations'
DATA=OBS/'2026347-all7-draws.csv'
SOURCE=OBS/'2026347-source-verification.json'
ORIGINAL=ROOT/'pre-registration/2026347.json'
AMENDMENT=ROOT/'pre-registration/2026347-amendment-01.json'
FRESHNESS=OBS/'2026347-amendment-01-forward-check.json'
SCORES=OBS/'2026347-amendment-01-score.json'
ANALYSIS=OBS/'2026347-amendment-01-analysis.md'
PAGE=OBS/'2026347-amendment-01-index.html'
ARCHIVE=OBS/'archive/2026347-revision0'
ZODIACS=['鼠','牛','虎','兔','龍','蛇','馬','羊','猴','鷄','狗','豬']
WINDOWS=[5,10,20,35,45,100,250]
WEIGHTS={5:.07,10:.10,20:.20,35:.20,45:.18,100:.15,250:.10}
SENSITIVITY={
 'recent_weighted':{5:.10,10:.15,20:.25,35:.20,45:.15,100:.10,250:.05},
 'mid_long_weighted':{5:.03,10:.07,20:.25,35:.25,45:.20,100:.12,250:.08},
 'balanced':WEIGHTS,
}
CODES={'鼠':[7,19,31,43],'牛':[6,18,30,42],'虎':[5,17,29,41],'兔':[4,16,28,40],
 '龍':[3,15,27,39],'蛇':[2,14,26,38],'馬':[1,13,25,37,49],'羊':[12,24,36,48],
 '猴':[11,23,35,47],'鷄':[10,22,34,46],'狗':[9,21,33,45],'豬':[8,20,32,44]}
API_URL='https://history.macaumarksix.com/history/macaujc2/expect/2026347'
ARCHIVE_URL='https://kj.10260.net/kj/history/2033.html'


def sha_bytes(b:bytes)->str:return hashlib.sha256(b).hexdigest()
def sha(path:Path)->str:return sha_bytes(path.read_bytes())
def read_json(path:Path):return json.loads(path.read_text(encoding='utf-8'))
def write_json(path:Path,obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def md5_self(obj):
    q=dict(obj);q['self_md5']=''
    return hashlib.md5(json.dumps(q,ensure_ascii=False,sort_keys=True,indent=2).encode('utf-8')).hexdigest()
def read_rows():
    with DATA.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    assert len(rows)==1077 and rows[0]['period']=='2024001' and rows[-1]['period']=='2026346'
    assert len({r['period'] for r in rows})==len(rows)
    return rows

def compute_profile(rows,weights):
    """Equal-weight ball/appearance deltas, population-z standardized per window."""
    by_window={z:{} for z in ZODIACS}
    component={}
    for n in WINDOWS:
        assert n in weights
        cur=rows[-n:];prev=rows[-2*n:-n]
        def tally(part):
            balls=Counter();appears=Counter()
            for r in part:
                zs=[r[f'zodiac_{i}'] for i in range(1,8)]
                balls.update(zs);appears.update(set(zs))
            return balls,appears
        cb,ca=tally(cur);pb,pa=tally(prev)
        db={z:cb[z]-pb[z] for z in ZODIACS}
        da={z:ca[z]-pa[z] for z in ZODIACS}
        def popz(d):
            vals=list(d.values());mu=sum(vals)/len(vals)
            sd=math.sqrt(sum((x-mu)**2 for x in vals)/len(vals))
            assert sd>0
            return {z:(d[z]-mu)/sd for z in ZODIACS}
        zb=popz(db);za=popz(da)
        component[str(n)]={z:{'delta_balls':db[z],'delta_appearance_periods':da[z],
          'z_ball':zb[z],'z_appearance':za[z],
          'window_score':.5*(zb[z]+za[z]),
          'weighted_contribution':weights[n]*.5*(zb[z]+za[z])} for z in ZODIACS}
        for z in ZODIACS:by_window[z][n]=.5*(zb[z]+za[z])
    totals={z:sum(weights[n]*by_window[z][n] for n in WINDOWS) for z in ZODIACS}
    rank=sorted(ZODIACS,key=lambda z:(-totals[z],ZODIACS.index(z)))
    return {'weights':{str(n):weights[n] for n in WINDOWS},'components':component,
      'scores':totals,'ranking':rank,'window_scores':by_window}

def get_freshness():
    headers={'User-Agent':'Mozilla/5.0 (compatible; 2026347 amendment freshness check)'}
    req=urllib.request.Request(API_URL,headers=headers)
    with urllib.request.urlopen(req,timeout=30) as r:
        api_status=r.status;api_raw=r.read()
    api_obj=json.loads(api_raw.decode('utf-8'))
    assert api_status==200 and api_obj.get('result') is True and api_obj.get('data')==[], \
      '347 API has a result or is not in the expected empty state; do not create a pre-draw amendment'
    req=urllib.request.Request(ARCHIVE_URL,headers=headers)
    with urllib.request.urlopen(req,timeout=45) as r:
        archive_status=r.status;archive_raw=r.read()
    archive_page=archive_raw.decode('utf-8','replace')
    assert archive_status==200 and not re.search(r'第\s*2026347\s*期',archive_page), \
      'archive already contains 347; do not create a pre-draw amendment'
    checked=datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(timespec='seconds')
    result={'status':'PASS_347_STILL_UNOPENED_BEFORE_AMENDMENT_01','checked_at_hong_kong':checked,
      'api_url':API_URL,'api_http_status':api_status,'api_response_sha256':sha_bytes(api_raw),
      'api_result_count':len(api_obj['data']),'archive_url':ARCHIVE_URL,'archive_http_status':archive_status,
      'archive_page_sha256':sha_bytes(archive_raw),'archive_page_bytes':len(archive_raw),
      'period_347_absent_from_archive':True,
      'note':'Freshness observation from two web endpoints, not an official draw-time proof; the endpoints may share upstream data.'}
    write_json(FRESHNESS,result)
    return result

def candidate_from_rank(rank):
    top,a,b,c,d=rank[:5]
    pool=rank[:6]
    display=[top,a,b,c,d]
    proposal={'universe_zodiacs':pool,'top_zodiac':top,'A_zodiac':a,'B_zodiac':b,'C_zodiac':c,'D_zodiac':d,
      'pair_zodiacs':[a,b],'triple_zodiacs':[a,c,d],'shared_pair_triple_identity':a,
      'display_zodiacs_in_chart_order':display,'undisplayed_reserve_zodiacs':[rank[5]],
      'selection_rule':'rank by the balanced standardized multi-window trend score recorded in amendment-01; top six form pool; ranks 1–5 are displayed; rank 6 is reserve.'}
    display_codes=sorted(n for z in display for n in CODES[z])
    pool_codes=sorted(n for z in pool for n in CODES[z])
    return {'proposal':proposal,'display_codes_sorted':display_codes,'universe_codes_sorted':pool_codes,
      'number_codes_2026_map':{z:CODES[z] for z in pool},
      'display_code_count':len(display_codes),'pool_code_count':len(pool_codes),
      'shared_identity_risk':f'{a} is shared by the pair and triple; if it is absent, both columns are affected.'}

def snapshot_v0():
    if ARCHIVE.exists():
        idxpath=ARCHIVE/'snapshot-index.json'
        assert idxpath.is_file(),'partial v0 snapshot without index; refusing to overwrite'
        idx=read_json(idxpath)
        for rel,h in idx['checksums'].items():
            p=ARCHIVE/'snapshot'/rel
            assert p.is_file() and sha(p)==h,(rel,'existing v0 snapshot mismatch')
        return
    manifest=OBS/'2026347.sha256'
    entries=[]
    for line in manifest.read_text(encoding='utf-8').splitlines():
        h,rel=line.split('  ',1);p=ROOT/rel
        assert p.is_file() and sha(p)==h,(rel,'initial 347 manifest mismatch before amendment')
        entries.append((rel,h))
    selected=['zodiac_trend.html','observations/2026347-index.html','observations/2026347-analysis.md',
      'observations/2026347-design.json','observations/2026347-verify-report.json',
      'observations/2026347-frontend-qc.json','observations/2026347.sha256','pre-registration/2026347.json']
    ARCHIVE.mkdir(parents=True)
    for rel in selected:
        src=ROOT/rel;dst=ARCHIVE/'snapshot'/rel
        dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
    (ARCHIVE/'2026347-v0-release.sha256').write_text(manifest.read_text(encoding='utf-8'),encoding='utf-8')
    write_json(ARCHIVE/'snapshot-index.json',{'status':'PASS_INITIAL_347_VERSION_SNAPSHOT',
      'source_commit':'8892727fe473e8972f8b5eedd8b07f6fc2638f71',
      'release_manifest_entries':len(entries),'snapshotted_paths':selected,
      'checksums':{rel:sha(ROOT/rel) for rel in selected},
      'note':'The original pre-registration remains at pre-registration/2026347.json; this directory preserves the first published dashboard and its companion records before amendment-01.'})
    (ARCHIVE/'README.md').write_text(
      '# 2026347原始发布版本（修订前快照）\n\n'
      '本目录保留用户要求重新分析前的347版本。首版候选与赛前自检留在仓库原路径；本目录快照便于对照。首版SHA清单完整副本为`2026347-v0-release.sha256`，快照文件逐项SHA见`snapshot-index.json`。\n\n'
      '- `snapshot/zodiac_trend.html`：首版已上线走势图。\n'
      '- `snapshot/observations/2026347-index.html`、`2026347-analysis.md`、`2026347-design.json`：首版候选说明。\n'
      '- `snapshot/pre-registration/2026347.json`：原始锁定；当前路径也保留且不覆盖。\n'
      '- 当前修订见[`../../2026347-amendment-01-index.html`](../../2026347-amendment-01-index.html)。\n',encoding='utf-8')

def write_amendment(rows,scores,candidate,fresh):
    original=read_json(ORIGINAL)
    assert original['self_md5']==md5_self(original),'original preregistration MD5 invalid'
    assert original['candidate']['proposal']['universe_zodiacs']==['狗','鷄','牛','龍','鼠','馬']
    assert original['candidate']['proposal']['top_zodiac']=='狗'
    created=datetime.now(ZoneInfo('Asia/Hong_Kong')).isoformat(timespec='seconds')
    assert datetime.fromisoformat(created)>=datetime.fromisoformat(fresh['checked_at_hong_kong'])
    score_doc={'schema_version':'2026347-standardized-trend-score-amendment-v1',
      'target_period':2026347,'analysis_cutoff_period':2026346,
      'input':{'path':'observations/2026347-all7-draws.csv','rows':len(rows),'latest_period':2026346,'sha256':sha(DATA)},
      'formula':'For each window N, compute delta ball count and delta distinct-appearance-periods between current N and prior non-overlapping N; population-z-standardize each metric across 12 zodiacs; window_score=0.5*(z_ball+z_appearance); overall=sum(weight_N*window_score_N).',
      'standardization':'Population standard deviation across the 12 zodiac identities within each window.',
      'weights':scores['weights'],'window_components':scores['components'],
      'balanced_ranking':[{'rank':i+1,'zodiac':z,'score':round(scores['scores'][z],6)} for i,z in enumerate(scores['ranking'])],
      'sensitivity_profiles':{},'candidate':candidate,
      'limits':['Descriptive, manually selected heuristic; not a trained or out-of-sample validated prediction model.',
        'Window statistics are correlated; ball counts and appearance periods are also related.',
        'Recent windows include user-supplied screenshot records cross-checked to two web endpoints; endpoints may share upstream data.',
        'Scores are relative rankings, not probabilities or evidence of improved odds.']}
    for profile,weights in SENSITIVITY.items():
        r=compute_profile(rows,weights)
        score_doc['sensitivity_profiles'][profile]={'weights':r['weights'],'ranking':r['ranking'],
          'top6_set':sorted(r['ranking'][:6]),'scores':{z:round(r['scores'][z],6) for z in r['ranking']}}
    write_json(SCORES,score_doc)
    amend={'schema_version':'manual-forward-prereg-amendment-v1','period':2026347,'target_period':2026347,
      'revision':'amendment-01','created':created,'timezone':'Asia/Hong_Kong',
      'status':'user-requested pre-draw amendment; active candidate for 347; original lock preserved',
      'analysis_cutoff_period':2026346,
      'authorization_scope':'User explicitly selected: reanalyze and revise 347, preserve original pre-registration, and publish.',
      'reason':'After comparing the 346 and initial 347 candidates, the complete selected list and 20-code display were identical. At the user\'s request, re-rank the same 346-cutoff data using an explicit, reproducible standardized multi-window score; do not overwrite the original lock.',
      'method_timing_disclosure':'The score weights and ranking rule were chosen after inspecting the 2026346-cutoff data in response to the user request. Although recorded before the 2026347 result, this is an exploratory post-data review, not a method preregistered before viewing the cutoff data or an out-of-sample validated model.',
      'supersedes_for_current_display':'pre-registration/2026347.json',
      'original_registration':{'path':'pre-registration/2026347.json','self_md5':original['self_md5'],
        'sha256':sha(ORIGINAL),'candidate':original['candidate']['proposal'],
        'retained_unchanged':True},
      'freshness_check':{'path':'observations/2026347-amendment-01-forward-check.json','sha256':sha(FRESHNESS),
        'checked_at_hong_kong':fresh['checked_at_hong_kong'],'api_result_count':0,
        'archive_period_347_absent':True},
      'input_commitment':{'path':'observations/2026347-all7-draws.csv','rows':len(rows),'latest_period':2026346,
        'sha256':sha(DATA),'source_verification_path':'observations/2026347-source-verification.json','source_verification_sha256':sha(SOURCE)},
      'method':{'windows':WINDOWS,'comparison':'current N draws versus immediately preceding non-overlapping N draws',
        'ball_and_appearance_weight_each':0.5,'population_zscore_across_12_zodiacs':True,
        'balanced_weights':scores['weights'],'rank_tie_break':'fixed zodiac order in observations/2026347-amendment-01-build.py',
        'roles':'rank 1 top; ranks 2/3 pair A/B; ranks 2/4/5 triple A/C/D; ranks 1-6 pool; ranks 1-5 display; rank 6 reserve.',
        'not_probability_model':True},
      'score_report':{'path':'observations/2026347-amendment-01-score.json','sha256':sha(SCORES)},
      'balanced_ranking':score_doc['balanced_ranking'],'sensitivity_profiles':score_doc['sensitivity_profiles'],
      'candidate':candidate,'self_md5':''}
    amend['self_md5']=md5_self(amend)
    with AMENDMENT.open('x',encoding='utf-8') as f:json.dump(amend,f,ensure_ascii=False,indent=2);f.write('\n')
    return amend,score_doc

def build_markdown(amend,score_doc,original):
    p=amend['candidate']['proposal'];codes=' '.join(f'{n:02d}' for n in amend['candidate']['display_codes_sorted'])
    created_utc=datetime.fromisoformat(amend['created']).astimezone(ZoneInfo('UTC')).isoformat(timespec='seconds')
    ranking='\n'.join(f"|{x['rank']}|{x['zodiac']}|{x['score']:+.3f}|" for x in amend['balanced_ranking'])
    weight=' · '.join(f"{n}期 {v:.0%}" for n,v in WEIGHTS.items())
    old=original['candidate']['proposal']
    sensitivity=[]
    for name,x in amend['sensitivity_profiles'].items():
        sens='、'.join(x['ranking'])
        sensitivity.append(f"|{name}|{sens}|{'、'.join(x['ranking'][:6])}|")
    sensitivity='\n'.join(sensitivity)
    return f'''# 2026347候选修订01：346截点重新评分

> **版本与时间边界：**这是用户要求的347开奖前修订版01。原始赛前登记[`pre-registration/2026347.json`](../pre-registration/2026347.json)没有改写；本修订另存于[`pre-registration/2026347-amendment-01.json`](../pre-registration/2026347-amendment-01.json)，创建于{amend['created']}（UTC {created_utc}）。修订前重新检查：API返回0条347记录，历史档案没有347条目；这是当时端点状态，不是官方开奖时间证明。
>
> **方法时序与限制：**评分权重/规则是在查看截至346的数据后、响应本轮需求而设。修订记录早于347结果，但该方法并非在查看数据前预注册，也没有样本外验证；分数仅让本次取舍可复算，不证明预测能力或改善赔率。历史频数和趋势不会改变下一期概率。

## 一、为什么修订

346原方案在347初版中**整套原样重复**：六肖、top、二/三肖、展示栏和号码都相同。346原方案结算为top `0/1`、六肖池 `2/6`、展示 `2/5`。初版确实重算了窗口，但用的是没有固定分数/门槛的人工判断；不能只用“长窗稳定”解释完全重复。此次改用下列明确排名规则，原始版本保留为v0，不冒充新规则是已验证模型。

|栏目|初版 v0（原始锁定）|修订01（当前展示）|
|---|---|---|
|六肖池|{'、'.join(old['universe_zodiacs'])}|{'、'.join(p['universe_zodiacs'])}|
|top|{old['top_zodiac']}|{p['top_zodiac']}|
|二肖|{'＋'.join(old['pair_zodiacs'])}|{'＋'.join(p['pair_zodiacs'])}|
|三肖|{'＋'.join(old['triple_zodiacs'])}|{'＋'.join(p['triple_zodiacs'])}|
|展示5肖|{'、'.join(old['display_zodiacs_in_chart_order'])}|{'、'.join(p['display_zodiacs_in_chart_order'])}|
|未展示替补|{'、'.join(old['undisplayed_reserve_zodiacs'])}|{'、'.join(p['undisplayed_reserve_zodiacs'])}|
|展示号码数|20|{amend['candidate']['display_code_count']}（馬有5个号码）|

**实际变化：**六肖池鼠→羊；展示位鼠→馬；替补馬→羊；top仍为狗；二肖身份仍为牛/鷄但排序角色改为A=牛、B=鷄；三肖从鷄/龍/鼠改为牛/龍/馬。新方案共展示{amend['candidate']['display_code_count']}码：`{codes}`。由馬的2026映射含5码，不能仍标成20码。

## 二、数据与评分规则

- 输入：[`1077期七球底表`](2026347-all7-draws.csv)，截至2026346；每期七球逐球计数，生肖出镜期同一期去重。
- 各窗口当前N期与紧邻前一组、互不重叠N期比较：5、10、20、35、45、100、250。
- 对每个窗口，分别将12生肖的“球数差”和“出镜期数差”按**总体标准差**做z标准化；该窗分数=`0.5×z(球数差)+0.5×z(出镜期数差)`。总分为各窗分数加权和，权重为：{weight}。
- 总分只表示本次规则下的相对排序，不是中奖概率。取分数前6入池、前5展示；第一名top；第二/三名组成二肖；第二/四/五名组成三肖；第六名替补。平分按固定生肖顺序处理。

## 三、十二生肖得分（346截止）

|排名|生肖|综合分|
|---:|---|---:|
{ranking}

完整逐窗增量、标准化分、公式和敏感性表见[评分JSON](2026347-amendment-01-score.json)；底层原始增量见[独立复算账本](2026347-zodiac-ledger.csv)。

### 权重敏感性

|方案|由高至低排序|前6（排名顺序）|
|---|---|---|
{sensitivity}

三组权重下六肖池集合相同，都是狗、牛、鷄、龍、馬、羊；但馬与羊的第五/第六名会互换。因此“入池”较稳定，**展示五肖/替补的边界不稳**。修订版按本次修订采用的balanced权重展示馬、将羊作替补；这不是强信号，不能包装为稳定优势。

## 四、逐肖取舍

以下Δ为当前N期相对紧邻前一组、互不重叠N期的“球数差/出镜期数差”；窗口间相关，原始差值不独立，不能视作概率变化。敏感性名次按近期/中长/均衡三组权重排列。表内解释的是本轮规则如何取舍，不代表命中概率。

- **狗（+1.000，均衡第1；敏感性名次1/1/1）**：20/35/45/100期均为双正差（+3/+3、+16/+11、+13/+8、+10/+9），250期出镜差也为+7；三组权重都排首，故作top。这只是最一致的历史相对分。
- **牛（+0.710，第2；2/2/2）**：20/35/45期双正，100期球数+2但出镜差0，250期球数−3；仍稳定排第2，按固定名次承担二肖首位并与三肖共享，需注明共享风险。
- **鷄（+0.414，第3；4/3/3）**：20期为−3/−2，但35/45/100/250期均双正；名次在3–4，故进入池并与牛组成二肖；短窗反向是明确的不确定性。
- **龍（+0.258，第4；5/4/4）**：20期−2/−1，35、45与250期双正，100期转负；三组名次均在4–5，纳入池并按第4位进入三肖，不把窗口分歧说成一致趋势。
- **馬（+0.146，第5；6/6/5）**：20、35期偏负，45期+9/+9、250期+34/+23转强，100期仍负；只有均衡权重列第5、另两组列第6。本版因此依均衡规则展示、但标作低置信边界；馬映射有5码，展示共21码。
- **羊（+0.095，第6；3/5/6）**：20/35期为+3/+3、+2/+3，45期转为−4/−3，100期球数负但出镜正，250期−36/−16；在三组敏感性都进前6，却在均衡列第6，因此作入池替补、不占展示位。
- **鼠（−0.153，第7；7/7/7）**：20/35期偏正，45期混合、100期双负、250期转正；三组都列第7，刚好落在六肖池外。移出不是为了制造变化，而是按本规则排在前六之外。
- **蛇（−0.347，第8；9/8/8）**：20/35期双负、45期近零、100期转正，但250期−31/−25；三组都在第6以外，故不入池。
- **兔（−0.430，第9；10/9/9）**：35/45/100期双负，20及250期为混合差；三组名次9–10，低于入池线。
- **猴（−0.479，第10；8/10/10）**：20期+1/+3，但35/45/100/250期均双负；两组权重第10、一组第8，仍未接近前6，故不入池。
- **豬（−0.515，第11；11/11/11）**：20/35/45期双负、100期双正、250期双负；三组一致第11，排除。
- **虎（−0.699，第12；12/12/12）**：20期为0/0，35/45/100期偏负，250期小幅转正；三组均末位，排除。

## 五、修订候选与风险

- **六肖池：**{'、'.join(p['universe_zodiacs'])}。
- **top：**{p['top_zodiac']}。
- **二肖：**{'＋'.join(p['pair_zodiacs'])}；**三肖：**{'＋'.join(p['triple_zodiacs'])}；共享身份为{p['shared_pair_triple_identity']}，缺失会同时影响二/三肖。
- **展示5肖：**{'、'.join(p['display_zodiacs_in_chart_order'])}；**替补：**{'、'.join(p['undisplayed_reserve_zodiacs'])}。
- **展示{amend['candidate']['display_code_count']}码：**`{codes}`。六肖池共25个号码。
- **来源边界：**341–346的期号、日期、七球顺序、生肖标签与macaujc历史JSON及kj.10260档案交叉一致，不等于官方/监管认证；截图只显示341–344日期，345/346日期来自端点。337–340和1067条本地混合记录未独立核验。

[当前修订页面](2026347-amendment-01-index.html) · [原始347初版页面](2026347-index.html) · [原始锁定JSON](../pre-registration/2026347.json) · [修订预注册JSON](../pre-registration/2026347-amendment-01.json) · [来源与复盘记录](2026347-analysis.md)
'''

def build_html(amend,score_doc):
    p=amend['candidate']['proposal'];codes=' '.join(f'{n:02d}' for n in amend['candidate']['display_codes_sorted'])
    created_utc=datetime.fromisoformat(amend['created']).astimezone(ZoneInfo('UTC')).isoformat(timespec='seconds')
    rows=''.join(f"<tr><td>{x['rank']}</td><td>{html.escape(x['zodiac'])}</td><td>{x['score']:+.3f}</td></tr>" for x in amend['balanced_ranking'])
    original=read_json(ORIGINAL)
    v0=original['candidate']['proposal']
    return f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="description" content="2026347修订候选与可复核评分。保留原始预注册及其结算，不构成预测或收益保证。">
<title>347候选修订01 · 非官方观察</title><style>
:root{{--ink:#172033;--muted:#65728a;--line:#dce3ee;--paper:#fff;--bg:#f3f6fb;--accent:#174ea6;--amber:#fff5df;--shadow:0 12px 34px rgba(22,39,73,.08)}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 system-ui,-apple-system,"Segoe UI","Noto Sans TC","PingFang TC",sans-serif}}a{{color:var(--accent);text-decoration:none}}a:hover{{text-decoration:underline}}.wrap{{max-width:1000px;margin:auto;padding:24px 20px 56px}}header{{background:linear-gradient(135deg,#102b5c,#1b58a4 62%,#3e8dcb);color:#fff;padding:30px 24px;border-radius:20px}}h1{{font-size:clamp(26px,4vw,38px);line-height:1.2;margin:0 0 10px}}.subtitle{{color:#e3edff;margin:0}}.card{{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:22px;margin:16px 0;box-shadow:var(--shadow)}}.warn{{background:var(--amber);border-color:#f1dfb3;color:#5e4b1e}}h2{{font-size:22px;margin:0 0 12px}}h3{{font-size:17px;margin:18px 0 8px}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:12px}}.pick{{border:1px solid var(--line);border-radius:12px;padding:14px;background:#fbfcff}}.pick b{{display:block;font-size:14px;color:var(--muted);margin-bottom:4px}}.pick strong{{font-size:19px}}.codes{{font:600 15px/1.8 ui-monospace,monospace;background:#f5f7fb;border:1px solid var(--line);border-radius:12px;padding:14px;overflow-wrap:anywhere}}table{{width:100%;border-collapse:collapse}}td,th{{padding:8px 10px;border-bottom:1px solid var(--line);text-align:left}}th{{background:#f6f8fc}}.muted{{color:var(--muted);font-size:14px}}.links{{display:flex;flex-wrap:wrap;gap:9px 18px}}@media(max-width:600px){{.wrap{{padding:12px}}.card{{padding:17px}}header{{padding:24px 18px}}}}
</style></head><body><main class="wrap">
<header><p>非官方观察 · 347开奖前修订版01</p><h1>2026347候选<br>重新评分与修订记录</h1><p class="subtitle">截至2026346 · 原始锁定保留 · 修订时间 {html.escape(amend['created'])}（UTC {html.escape(created_utc)}）</p><p><a style="color:#fff" href="../zodiac_trend.html">← 当前走势图</a></p></header>
<section class="card warn"><strong>版本、方法时序与概率说明</strong><br>此为用户要求的开奖前修订；初版预注册未覆盖，仍可追溯。评分权重/规则是在查看截至346的数据后、响应本轮需求而设；修订记录早于347结果，但不是在查看数据前预注册，也没有样本外验证。347 API在修订检查时为0条，历史档案未见347。历史频数、标准化分数均不改变随机开奖概率，也不保证命中、中奖或收益。</section>
<section class="card"><h2>当前候选（修订01）</h2><div class="grid">
<div class="pick"><b>六肖池</b><strong>{' · '.join(p['universe_zodiacs'])}</strong></div><div class="pick"><b>top</b><strong>{p['top_zodiac']}</strong></div><div class="pick"><b>二肖</b><strong>{' ＋ '.join(p['pair_zodiacs'])}</strong></div><div class="pick"><b>三肖</b><strong>{' ＋ '.join(p['triple_zodiacs'])}</strong></div><div class="pick"><b>展示5肖</b><strong>{' · '.join(p['display_zodiacs_in_chart_order'])}</strong></div><div class="pick"><b>替补</b><strong>{'、'.join(p['undisplayed_reserve_zodiacs'])}</strong></div></div>
<h3>展示{amend['candidate']['display_code_count']}码（馬有5个号码）</h3><div class="codes">{codes}</div><p class="muted">二/三肖共享{p['shared_pair_triple_identity']}；若该肖未出现，两栏都会受影响。池25码，展示码数因馬的映射为5个而不是20。</p></section>
<section class="card"><h2>为什么改</h2><p>初版347与346候选完全相同，且346原方案只覆盖2/6、top未中。原先是定性人工筛选，没有明确分数门槛。本次改用可重算的标准化多窗口分数：鼠从六肖池/展示位移出，羊进入池作替补；展示位以馬替换鼠。Top仍为狗。</p>
<p><strong>初版：</strong>{'、'.join(v0['universe_zodiacs'])}；top{v0['top_zodiac']}；二{'＋'.join(v0['pair_zodiacs'])}；三{'＋'.join(v0['triple_zodiacs'])}；替补{'、'.join(v0['undisplayed_reserve_zodiacs'])}。</p>
<p><strong>修订：</strong>{'、'.join(p['universe_zodiacs'])}；top{p['top_zodiac']}；二{'＋'.join(p['pair_zodiacs'])}；三{'＋'.join(p['triple_zodiacs'])}；替补{'、'.join(p['undisplayed_reserve_zodiacs'])}。</p></section>
<section class="card"><h2>标准化多窗口排名</h2><p>各窗当前N期与前一组不重叠N期比较；球数与出镜期数差各按12生肖总体标准差标准化后等权合成，窗口权重见完整分析。</p><table><thead><tr><th>排名</th><th>生肖</th><th>综合分</th></tr></thead><tbody>{rows}</tbody></table>
<p class="muted">逐肖取舍理由、完整公式、逐窗值、三组权重敏感性见<a href="2026347-amendment-01-analysis.md">分析全文</a>及<a href="2026347-amendment-01-score.json">评分JSON</a>。馬/羊的显示与替补边界会随权重改变，属低置信度取舍。</p></section>
<section class="card"><h2>来源边界与原始预注册</h2><p>341–346与两个网页端点交叉一致不等于官方/监管认证；337–340及1067条本地混合记录未独立核验。原始v0 JSON仍在原路径且内容未改；修订01另存、带有独立时间与self-MD5。哈希不是数字签名或可信时间戳。</p><div class="links"><a href="../pre-registration/2026347-amendment-01.json">修订01预注册</a><a href="../pre-registration/2026347.json">原始预注册v0</a><a href="2026347-prepublish-status-check.json">发布前347状态核验</a><a href="2026347-amendment-01-analysis.md">分析全文</a><a href="2026347-amendment-01-score.json">评分JSON</a><a href="2026347-index.html">原始347页面v0</a><a href="2026347-analysis.md">原始分析记录</a><a href="2026347-plan-settlement.csv">346原候选结算</a><a href="2026347.sha256">当前SHA清单</a></div></section>
</main></body></html>'''

def update_chart(candidate):
    path=ROOT/'zodiac_trend.html';text=path.read_text(encoding='utf-8')
    assert not any(s in text for s in ('来源/日期提示','sourceWarning346','sourceWarning347'))
    m=re.search(r'const MANUAL_SITE_DECISIONS_V50=(\{.*?\});\s*let COLS=',text,re.S);assert m
    decisions=json.loads(m.group(1))
    p=candidate['proposal'];idx={z:i for i,z in enumerate(ZODIACS)}
    expected={'U':sorted(idx[z] for z in p['universe_zodiacs']),'top':idx[p['top_zodiac']],
      'A':idx[p['A_zodiac']],'B':idx[p['B_zodiac']],'C':idx[p['C_zodiac']],'D':idx[p['D_zodiac']],
      'top_overlap_mode':'coverage'}
    decisions['2026346']=expected
    text=text[:m.start(1)]+json.dumps(decisions,ensure_ascii=False,separators=(',',':'))+text[m.end(1):]
    text=re.sub(r'// MANUAL_SITE_DECISIONS_V50 以数据尾期号为键。[^\n]*',
      '// MANUAL_SITE_DECISIONS_V50：2026346键对应347修订01：狗为top，牛/鷄为二，牛/龍/馬为三，羊为未展示替补；原始锁定及评分见observations/2026347-amendment-01-index.html。',text,count=1)
    text=text.replace('href="observations/2026347-index.html" class="review-link">347复盘</a>',
      'href="observations/2026347-amendment-01-index.html" class="review-link">347修订</a>')
    assert 'class="review-link">347修订</a>' in text
    assert not any(s in text for s in ('来源/日期提示','sourceWarning346','sourceWarning347','2026-12-12项目时点更正'))
    path.write_text(text,encoding='utf-8')
    shutil.copyfile(path,OBS/'archive/2026347/zodiac_trend.html')

def update_frontend_smoke():
    path=OBS/'2026347-frontend-qc.js';s=path.read_text(encoding='utf-8')
    s=s.replace("assert.match(html,/class=\"review-link\">347复盘<\\/a>/);", "assert.match(html,/class=\"review-link\">347修订<\\/a>/);")
    s=s.replace("const reviewHtml=fs.readFileSync(path.join(root,'observations/2026347-index.html'),'utf8');", "const reviewHtml=fs.readFileSync(path.join(root,'observations/2026347-amendment-01-index.html'),'utf8');\nconst originalReviewHtml=fs.readFileSync(path.join(root,'observations/2026347-index.html'),'utf8');")
    s=s.replace("assert.match(reviewHtml,/来源与日期边界/);", "assert.match(reviewHtml,/修订01/);\nassert.match(originalReviewHtml,/来源与日期边界/);")
    s=s.replace("for(const z of ['狗','鷄','牛','龍','鼠'])", "for(const z of ['狗','牛','鷄','龍','馬'])")
    s=s.replace("assert(!candidateMarkup.includes('>馬</span>'),'undisplayed reserve 馬 must not appear in display chips');", "assert(!candidateMarkup.includes('>羊</span>'),'undisplayed reserve 羊 must not appear in display chips');")
    s=s.replace("assert.doesNotMatch(html,/狗为top，鷄\\/牛为二，鷄\\/龍\\/鼠为三，馬为未展示替补/);", "assert.doesNotMatch(html,/狗为top，牛\\/鷄为二，牛\\/龍\\/馬为三，羊为未展示替补/);")
    s=s.replace("assert.match(html,/狗为top，鷄\\/牛为二，鷄\\/龍\\/鼠为三，馬为未展示替补/);", "assert.match(html,/狗为top，牛\\/鷄为二，牛\\/龍\\/馬为三，羊为未展示替补/);")
    s=s.replace("candidate_ui:{top:'狗',pair:['鷄','牛'],triple:['鷄','龍','鼠'],reserve_hidden:'馬'},", "candidate_ui:{top:'狗',pair:['牛','鷄'],triple:['牛','龍','馬'],reserve_hidden:'羊',display:['狗','牛','鷄','龍','馬'],display_code_count:21},")
    assert "2026347-amendment-01-index.html" in s and "reserve_hidden:'羊'" in s
    path.write_text(s,encoding='utf-8')

def replace_section(text,start_token,end_token,new_text):
    a=text.index(start_token);b=text.index(end_token,a)
    return text[:a]+new_text.rstrip()+'\n\n'+text[b:]

def update_public_docs(amend,score_doc):
    p=amend['candidate']['proposal'];codes=' '.join(f'{n:02d}' for n in amend['candidate']['display_codes_sorted'])
    root=ROOT/'README.md';txt=root.read_text(encoding='utf-8')
    txt=txt.replace('[347候选与346复盘](https://fffsw.github.io/zodiac-trend/observations/2026347-index.html)',
      '[347候选修订01与346复盘](https://fffsw.github.io/zodiac-trend/observations/2026347-amendment-01-index.html)')
    block=f'''## 当前347版本（开奖前修订01；原始预注册保留）

- **当前候选（非官方、条件性）：**六肖{'、'.join(p['universe_zodiacs'])}；top{p['top_zodiac']}；二肖{'＋'.join(p['pair_zodiacs'])}；三肖{'＋'.join(p['triple_zodiacs'])}；展示{'、'.join(p['display_zodiacs_in_chart_order'])}，{'、'.join(p['undisplayed_reserve_zodiacs'])}为替补。展示{amend['candidate']['display_code_count']}码：`{codes}`。
- 修订01于347结果出现前完成；原始[`pre-registration/2026347.json`](pre-registration/2026347.json)不改写，新增[`修订预注册`](pre-registration/2026347-amendment-01.json)。完整理由见[修订复盘页](observations/2026347-amendment-01-index.html)、[分析全文](observations/2026347-amendment-01-analysis.md)和[分数JSON](observations/2026347-amendment-01-score.json)。
- 修订使用明示的标准化多窗口排名；该权重/规则是在查看346截点数据后按本轮需求设定，属于探索性分析，不是查看数据前预注册的模型，也未做样本外验证。三种权重下六肖池集合相同，但馬/羊的展示与替补次序敏感。历史频率不改变未来开奖结果概率。
- 346原候选结算保持原样：top狗0/1、二肖鷄/牛1/2、三肖鷄/龍/鼠1/3、六肖池2/6、展示2/5、替补馬0/1；展示20码中15、30及特码18共3/20。该结算对应原始v0，不回改为修订候选。
- 341–346与两网页端点交叉一致不等于官方/监管认证；337–340及1067条本地混合记录仍未独立核验。原始页面：[初版347页面](observations/2026347-index.html) · [初版分析](observations/2026347-analysis.md) · [初版发布快照](observations/archive/2026347-revision0/README.md)。
- [走势图](https://fffsw.github.io/zodiac-trend/) · [当前观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [发布前347状态核验](observations/2026347-prepublish-status-check.json) · [来源核验](observations/2026347-source-verification.json) · [12肖账本](observations/2026347-zodiac-ledger.csv) · [SHA清单](observations/2026347.sha256) · [验证器](observations/2026347-verify.py) · [前端smoke](observations/2026347-frontend-qc.js)。

'''
    txt=replace_section(txt,'## 当前347版本','## 346历史发布',block);root.write_text(txt,encoding='utf-8')

    obsread=OBS/'README.md';txt=obsread.read_text(encoding='utf-8')
    block=f'''## 347期：原始锁定与修订01（非官方）

- **当前修订01：**六肖{'、'.join(p['universe_zodiacs'])}；top{p['top_zodiac']}；二肖{'＋'.join(p['pair_zodiacs'])}；三肖{'＋'.join(p['triple_zodiacs'])}；展示{'、'.join(p['display_zodiacs_in_chart_order'])}，{'、'.join(p['undisplayed_reserve_zodiacs'])}为替补；展示{amend['candidate']['display_code_count']}码。
- [修订页面](2026347-amendment-01-index.html) · [修订分析](2026347-amendment-01-analysis.md) · [评分JSON](2026347-amendment-01-score.json) · [修订预注册](../pre-registration/2026347-amendment-01.json) · [原始预注册v0](../pre-registration/2026347.json) · [原始页面v0](2026347-index.html) · [发布前状态核验](2026347-prepublish-status-check.json)。原始预注册未覆盖；修订前与发布前均检查到两个端点尚未出现347。
- 新方案的六肖池相对初版为鼠→羊；展示位鼠→馬；替补馬→羊。评分权重/规则是在查看346截点数据后设定，属于探索性分析，并非查看数据前预注册或样本外验证的模型；馬/羊第五与第六名对权重敏感。
- 346原候选结算仍为top0/1、二肖1/2、三肖1/3、池2/6、展示2/5、替补0/1。不得用修订01回写346赛前命中。
- [底表](2026347-all7-draws.csv) · [来源审计](2026347-user-input-audit.csv) · [窗口账本](2026347-zodiac-ledger.csv) · [原候选结算](2026347-plan-settlement.csv) · [独立验证](2026347-verify-report.json) · [smoke](2026347-frontend-qc.json) · [SHA](2026347.sha256)。341–346交叉一致不等于官方认证；337–340及1067条旧记录未独立核验。
- [修订构建器](2026347-amendment-01-build.py) · [原始构建器v0](2026347-build.py) · [当前验证器](2026347-verify.py) · [前端测试](2026347-frontend-qc.js)。

'''
    txt=replace_section(txt,'## 347期：','## 346历史发布页',block);obsread.write_text(txt,encoding='utf-8')

    pread=ROOT/'pre-registration/README.md';txt=pread.read_text(encoding='utf-8')
    preblock='''## 2026347：原始锁定与修订01

- **初版锁定（保留、不覆盖）：**[2026347.json](2026347.json)，截止346；完整内容与self-MD5保持原样。
- **当前修订01（347结果前追加）：**[amendment-01 JSON](2026347-amendment-01.json) · [修订分析](../observations/2026347-amendment-01-analysis.md) · [候选页面](../observations/2026347-amendment-01-index.html) · [分数/敏感性JSON](../observations/2026347-amendment-01-score.json) · [修订时检查](../observations/2026347-amendment-01-forward-check.json) · [发布前状态核验](../observations/2026347-prepublish-status-check.json)。原始候选因用户要求重新分析而保留作v0，修订01为当前站点展示候选；两者时间和内容均可区分。
- 评分权重/规则在查看346截点数据后设定，属于探索性分析，并非查看数据前预注册或样本外验证的模型。
- 修订重新检查API为0条、历史档案无347条目。self-MD5/SHA是内容完整性校验，不是数字签名、可信时间戳或官方开奖时间证明。

'''
    txt=replace_section(txt,'## 2026347：','2026310：',preblock);pread.write_text(txt,encoding='utf-8')

    landing=OBS/'index.html';txt=landing.read_text(encoding='utf-8')
    txt=txt.replace('当前候选为347（已开奖前预注册；非官方、条件性）；341–346逐球复盘',
      '当前候选为347修订01（开奖前追加修订；初版预注册保留）；341–346逐球复盘')
    card_start=txt.index('<section class="card">',txt.index('</header>'))
    card_end=txt.index('</section>',card_start)+len('</section>')
    card=f'''<section class="card">
<h2>347候选修订01与346复盘（当前；非官方、条件性）</h2>
<p><strong>当前修订：</strong>六肖{'、'.join(p['universe_zodiacs'])}；top{p['top_zodiac']}；二肖{'＋'.join(p['pair_zodiacs'])}；三肖{'＋'.join(p['triple_zodiacs'])}；展示{'、'.join(p['display_zodiacs_in_chart_order'])}，{'、'.join(p['undisplayed_reserve_zodiacs'])}为替补。展示{amend['candidate']['display_code_count']}码 <code>{codes}</code>。</p>
<p><strong>版本对照：</strong>原始候选保留于<a href="../pre-registration/2026347.json">v0预注册</a>；当前修订另记于<a href="../pre-registration/2026347-amendment-01.json">amendment-01</a>。346原候选结算仍为top0/1、池2/6、展示2/5，不用修订方案倒改。</p>
<p><strong>分析边界：</strong>评分权重/规则是在查看346截点数据后设定，属于探索性修订，不是查看数据前预注册或经样本外验证的模型。馬/羊显示位对窗口权重敏感，不能声称存在预测优势。</p>
<ul><li><a href="2026347-amendment-01-index.html">当前修订页面</a> · <a href="2026347-amendment-01-analysis.md">完整分析与逐肖取舍</a> · <a href="2026347-amendment-01-score.json">评分JSON</a> · <a href="2026347-amendment-01-forward-check.json">修订时新鲜度检查</a> · <a href="2026347-prepublish-status-check.json">发布前347状态核验</a></li><li><a href="2026347-index.html">原始347页面v0</a> · <a href="2026347-analysis.md">原始分析</a> · <a href="2026347-source-verification.json">双源记录</a> · <a href="2026347-zodiac-ledger.csv">窗口账本</a> · <a href="../zodiac_trend.html">当前走势图</a></li><li><a href="2026347-verify-report.json">独立验证报告</a> · <a href="2026347-frontend-qc.json">前端smoke</a> · <a href="2026347.sha256">SHA-256</a></li></ul>
<p class="muted">历史346发布页、报告与原SHA仍保留。來源交叉一致不等于官方认证；较早记录的核验边界见修订报告。</p>
</section>'''
    txt=txt[:card_start]+card+txt[card_end:]
    landing.write_text(txt,encoding='utf-8')

    # Make the original page and report explicitly navigable as v0 without changing their candidate facts.
    oldpage=OBS/'2026347-index.html';t=oldpage.read_text(encoding='utf-8')
    notice='<section class="card warn"><strong>版本提示：</strong>此页记录347初版v0候选，原始预注册保留不改。当前网站采用开奖前修订01；请查看<a href="2026347-amendment-01-index.html">修订候选与重新分析</a>。初版候选及本页内容不代表修订后的当前选择。</section>\n'
    if '版本提示：</strong>此页记录347初版v0' not in t:
        t=t.replace('</header>\n<section class="card warn">','</header>\n'+notice+'<section class="card warn">',1)
    oldpage.write_text(t,encoding='utf-8')
    oldanalysis=OBS/'2026347-analysis.md';t=oldanalysis.read_text(encoding='utf-8')
    note='\n> **版本提示：**此文件是347初版v0记录；当前候选为修订01。原始预注册不覆盖，修订与差异分析见[修订01报告](2026347-amendment-01-analysis.md)和[当前页面](2026347-amendment-01-index.html)。\n'
    if '版本提示：**此文件是347初版v0' not in t:t=t.replace('\n\n', '\n'+note+'\n',1)
    oldanalysis.write_text(t,encoding='utf-8')

    # The previous builder is retained for provenance; prevent accidental use as the current builder.
    oldbuild=OBS/'2026347-build.py';t=oldbuild.read_text(encoding='utf-8')
    t=t.replace('"""Auditable 2026347 workflow for the static-site repository.\n',
      '"""Historical builder for the original 2026347 v0 lock.\n\nAfter amendment-01, do not use --build to restore the superseded candidate. Use 2026347-amendment-01-build.py for the current site candidate. The original registration remains untouched.\n')
    oldbuild.write_text(t,encoding='utf-8')

def refresh_manifest():
    path=OBS/'2026347.sha256'
    old_names=set()
    if path.exists():
        for line in path.read_text(encoding='utf-8').splitlines():old_names.add(line.split('  ',1)[1])
    additions={'observations/2026347-amendment-01-build.py','observations/2026347-amendment-01-analysis.md',
      'observations/2026347-amendment-01-index.html','observations/2026347-amendment-01-score.json',
      'observations/2026347-amendment-01-forward-check.json','observations/2026347-prepublish-status-check.json',
      'pre-registration/2026347-amendment-01.json'}
    for folder in ('observations/archive/2026347-revision0',):
        d=ROOT/folder
        if d.exists():additions.update(x.relative_to(ROOT).as_posix() for x in d.rglob('*') if x.is_file())
    names=old_names|additions
    assert 'observations/2026347.sha256' not in names
    lines=[]
    for rel in sorted(names):
        p=ROOT/rel;assert p.is_file(),f'missing release path {rel}'
        lines.append(f'{sha(p)}  {rel}')
    path.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return len(lines)

def build():
    if AMENDMENT.exists():raise FileExistsError('amendment-01 already exists; refusing overwrite')
    rows=read_rows();original=read_json(ORIGINAL)
    assert original['self_md5']==md5_self(original)
    base=compute_profile(rows,WEIGHTS)
    candidate=candidate_from_rank(base['ranking'])
    assert base['ranking'][:6]==['狗','牛','鷄','龍','馬','羊'],base['ranking'][:6]
    # Three predeclared weight profiles retain the same six-pool membership.
    profile_results={k:compute_profile(rows,w) for k,w in SENSITIVITY.items()}
    target_set=set(base['ranking'][:6])
    assert all(set(r['ranking'][:6])==target_set for r in profile_results.values())
    fresh=get_freshness()
    snapshot_v0()
    amend,score_doc=write_amendment(rows,base,candidate,fresh)
    # Add sensitivity results from the recomputation (not hand-copied values).
    # write_amendment has independently recomputed these into the signed-by-self-MD5 JSON.
    ANALYSIS.write_text(build_markdown(amend,score_doc,original),encoding='utf-8')
    PAGE.write_text(build_html(amend,score_doc),encoding='utf-8')
    update_chart(candidate)
    update_frontend_smoke()
    update_public_docs(amend,score_doc)
    print(json.dumps({'status':'BUILT_2026347_AMENDMENT_01','created':amend['created'],
      'original_registration_preserved':True,'candidate':candidate['proposal'],
      'display_codes':candidate['display_codes_sorted'],'balanced_ranking':score_doc['balanced_ranking'],
      'sensitivity_pool_same':True,'forward_check':fresh['status'],'manifest_entries':refresh_manifest()},
      ensure_ascii=False,indent=2))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    group=ap.add_mutually_exclusive_group(required=True)
    group.add_argument('--build',action='store_true')
    group.add_argument('--refresh-manifest',action='store_true')
    args=ap.parse_args()
    if args.build:build()
    else:print(json.dumps({'status':'MANIFEST_REFRESHED','entries':refresh_manifest()},ensure_ascii=False,indent=2))
