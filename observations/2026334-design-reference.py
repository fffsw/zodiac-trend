#!/usr/bin/env python3
"""Record 334 design and related comparisons before computing their retrospective scores."""
from pathlib import Path
import hashlib,json
R=Path('/home/user');A=R/'archive/task307_333_review_334';Q=A/'analysis';I=A/'input';H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();J=lambda p:json.loads(p.read_text());assert J(Q/'review_independent_qc.json')['status']=='PASS' and J(Q/'retrospective.json')['settlement']['complete_columns']==1 and J(I/'structure-continuity.json')['prior_choice']=='fully_disjoint' and not (Q/'candidate_design.json').exists() and not (Q/'candidate_audit.json').exists()
# Design is an explicit subjective choice made after inspecting 333 and descriptive history; none is a blind forecast.
# KK00 is the actual 333 baseline; KK17 is the actual 332 shared baseline, not a 334 proposal.
rows=[
('KK00','馬','狗蛇','龍兔豬','','fully_disjoint','333实际JJ01作为旧案对照；不同缺失使二、三栏同时不完整。'),
('KK01','馬','龍羊','鷄虎蛇','','fully_disjoint','334选案：二栏仅0路、三肖仅1和2路，让整条0路或2路缺失不会直接同时拖断二三；三肖均非333前六肖。'),
('KK02','馬','龍虎','鷄羊蛇','','fully_disjoint','与选案同六肖；二跨0和2路、三肖跨三路，供比较分散与共享道路暴露。'),
('KK03','馬','羊蛇','龍鷄虎','','fully_disjoint','与选案同六肖；二栏均非333前六肖、三肖含上期龍，零重身份时二栏仍可能完整。'),
('KK04','馬','龍鷄','羊虎蛇','','fully_disjoint','与选案同六肖；二栏跨0／1路，三肖含0／2路，展示路缺失对不同行的条件影响。'),
('KK05','馬','虎蛇','龍羊鷄','','fully_disjoint','与选案同六肖；二仅2路，三肖仅0／1路；二栏均非333前六肖。'),
('KK06','馬','羊鷄','龍虎蛇','','fully_disjoint','与选案同六肖；二栏无上期身份，三肖含龍，重新分配并非新增独立样本。'),
('KK07','鷄','龍羊','馬虎蛇','','fully_disjoint','与选案同六肖但鷄改单肖，馬放入三肖；理想映射中五码馬的位置不同。'),
('KK08','馬','龍羊','虎蛇豬','','fully_disjoint','单、二、三分别只用1／0／2路；三肖需要3个2路球，集中风险更高。'),
('KK09','馬','狗羊','鷄虎豬','','fully_disjoint','二、三无共享道路，但各栏均含333前六肖；零重时三栏均断。'),
('KK10','馬','狗豬','鷄羊虎','','fully_disjoint','与KK09同六肖换栏，二、三跨路；知道333后事后套用会不同，不是333实际盘。'),
('KK11','馬','牛狗','鷄虎蛇','','fully_disjoint','二栏两个都是333前六肖、三肖均不是；零重时三肖仍可能完整但全中需3个旧身份。'),
('KK12','馬','牛虎','龍兔猴','','fully_disjoint','二跨0／2路，三肖跨三路；正式含333马牛龙三肖，结构风险不同。'),
('KK13','馬','牛羊','兔猴虎','','fully_disjoint','二仅0路且同偶，三肖无333前六肖；一条路缺失不直接同时切断二三，但二栏奇偶更集中。'),
('KK14','馬','龍羊','兔虎蛇','','fully_disjoint','与选案相比只用兔替换鷄；兔与蛇均曾在333正式栏缺失，不意味着必须回补。'),
('KK15','馬','牛龍','虎蛇豬','','fully_disjoint','二栏两个333前六肖，三肖含豬；零重时所有栏目都会断。'),
('KK16','羊','龍鷄','馬虎蛇','','fully_disjoint','与选案同六肖但羊改单肖、馬进三肖，比较四码单肖与五码單肖的理想模型。'),
('KK17','馬','虎牛','虎鷄羊','龍','legacy_shared_comparison','332实际HH01的共享虎结构仅作旧型对照，不符合全分离334默认结构。')]
Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');prev={'鼠','牛','龍','馬','狗','豬'};old={'馬','狗','蛇','龍','兔','豬'};sort=lambda a:[z for z in Z if z in a];out=[]
for name,top,pair,triple,reserves,arch,reason in rows:
 pair=list(pair);triple=list(triple);reserves=list(reserves);shown={top,*pair,*triple};all6=shown|set(reserves);assert len(all6)==6 and len(pair)==len(set(pair))==2 and len(triple)==len(set(triple))==3 and not shown&set(reserves) and len(reason)>15
 if arch=='fully_disjoint':assert len(shown)==6 and not set(pair)&set(triple) and top not in set(pair)|set(triple) and not reserves
 else:assert name=='KK17' and len(shown)==5 and set(pair)&set(triple)=={'虎'} and len(reserves)==1
 out.append({'id':name,'single':top,'pair':pair,'triple':triple,'reserves':reserves,'architecture':arch,'previous_333_six_overlap':sort(shown&prev),'previous_333_formal_overlap':sort(shown&old),'added_formal_vs_333':sort(shown-old),'removed_formal_vs_333':sort(old-shown),'comparison':reason})
sel=out[1];assert len(out)==18 and len({x['id'] for x in out})==18 and sel['id']=='KK01' and set(sel['previous_333_six_overlap'])=={'馬','龍'} and set(sel['previous_333_formal_overlap'])=={'馬','龍','蛇'} and set(sel['added_formal_vs_333'])=={'羊','鷄','虎'} and set(sel['removed_formal_vs_333'])=={'狗','兔','豬'}
doc={'status':'MANUAL_RELATED_COMPARISONS_NOT_A_FORECAST','target':2026334,'choice':'KK01','selected_single':'馬','selected_pair':['龍','羊'],'selected_triple':['鷄','虎','蛇'],'selected_reserves':[],'structure_continuity':'The user explicitly chose fully disjoint six formal signs for 333; preserve that existing structure in 334 as continuity, not a new 334-specific user vote.','structure_continuity_sha256':H(I/'structure-continuity.json'),'previous_333_six':sort(prev),'previous_333_seventh':'鼠','target_334_result_queried_or_used':False,'candidate_count':len(out),'selection_basis':'Mainly a transparent structural tradeoff: single 馬 has five numbers in the assumed 2026 mapping; pair 龍羊 consists only of 0-road, triple 鷄虎蛇 consists only of 1- and 2-road, so no wholly missing road directly makes both the pair and triple impossible. The pair has one previous 333 first-six identity, while the triple has none; therefore zero identity repeats need not make all three columns impossible. Six formal identities are disjoint and there is no reserve. No claim these choices predict which signs will appear.','exploration_disclosure':'333, historical windows, previous releases, road definitions, 6/6 and 6/7 cohorts were inspected before this subjective design. This file locks the chosen identities before running the fixed-window candidate score calculations, but is not a preregistration, blind test or proof that 334 has not already occurred. 18 related designs are comparisons, not independent trials; KK17 is not the selected layout. No 334 result queried or used.','primary_risks':'333 failed because two distinct identities were absent, not because an entire road was absent; this design does not fix that failure and 羊 and either 虎/蛇/鷄 could similarly be absent. Pair requires >=2 0-road balls (龍 and 羊), triple requires >=1 1-road and >=2 2-road balls (鷄虎蛇); concentrated requirements may break the columns even when every road occurs. No 1-road breaks the single and triple simultaneously; multiple missing identities may break any/all columns. Full completion needs six separate selected identities, 2/2/2 road, 3 odd and 3 even, exactly two 333 previous identities 馬龍: all are necessary not sufficient. Zero previous repeats permits only the triple, not a guarantee. No reserve or substitution. A previous miss does not imply a rebound and a previous hit does not imply continuation. Equal-model chances are not proof of real-world odds.','candidates':out};p=Q/'candidate_design.json';p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':doc['status'],'choice':doc['choice'],'candidate_count':len(out),'single':sel['single'],'pair':sel['pair'],'triple':sel['triple'],'reserve':sel['reserves'],'previous_six_overlap':sel['previous_333_six_overlap'],'old_formal_kept':sel['previous_333_formal_overlap'],'target_334_result_queried_or_used':False,'design_sha256':H(p)},ensure_ascii=False,indent=2))
