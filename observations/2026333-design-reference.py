#!/usr/bin/env python3
"""Record related 333 structures after user explicitly chose six distinct formal signs."""
from pathlib import Path
import hashlib,json
R=Path('/home/user');A=R/'archive/task306_332_review_333';Q=A/'analysis';I=A/'input';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert J(Q/'review_independent_qc.json')['status']=='PASS' and J(Q/'retrospective.json')['settlement']['complete_columns']==0 and J(I/'user-333-structure-selection.json')['selected_option_id']=='fully_disjoint' and not (Q/'candidate_design.json').exists()
# All JJ01–JJ15/JJ18–JJ20 have six non-overlapping formal identities; JJ00/JJ16/JJ17 are clearly labeled comparisons only.
rows=[
('JJ00','馬','虎牛','虎鷄羊','龍','shared_baseline','332实际发布HH01，二三共同虎缺失；原结构对照，不是333新方案。'),
('JJ01','馬','狗蛇','龍兔豬','','fully_disjoint','选案；二狗蛇跨0/2路且一奇一偶，三龍兔豬跨三路；单二三六肖完全不重叠。332前六狗兔各落一个组合，正式仅保留旧案的馬。'),
('JJ02','馬','狗豬','龍兔蛇','','fully_disjoint','同六肖互换蛇豬位置；二狗豬跨0/2，三龍兔蛇跨三路。'),
('JJ03','馬','狗兔','龍蛇豬','','fully_disjoint','同六肖；332的狗兔同时进入二栏，三龍蛇豬无332前六肖但需两个2路。'),
('JJ04','兔','狗蛇','龍馬豬','','fully_disjoint','同六肖；兔改单肖，馬进入三肖；四码单肖与五码单肖在理想模型不同。'),
('JJ05','狗','馬蛇','龍兔豬','','fully_disjoint','同六肖；狗改单肖，馬进入二肖；两栏仍不共享，但单肖组码数变为4。'),
('JJ06','馬','龍兔','狗蛇豬','','fully_disjoint','同六肖；上期兔和狗分属二、三栏，但三肖含两个2路身份。'),
('JJ07','馬','猴羊','龍兔蛇','','fully_disjoint','六肖中保留旧案馬羊；上期猴兔分属二三，二跨2/0路、三跨三路。'),
('JJ08','猴','馬羊','龍兔蛇','','fully_disjoint','同JJ07六肖；猴改单肖，馬进二栏；332猴单会完整仅为事后回放。'),
('JJ09','兔','猴羊','馬龍蛇','','fully_disjoint','同JJ07六肖；兔改单肖，馬进三肖；332兔单会完整仅为事后回放。'),
('JJ10','馬','猴兔','龍羊蛇','','fully_disjoint','同JJ07六肖；上期猴兔同属二栏，三肖有两个0路。'),
('JJ11','羊','猴兔','虎龍蛇','','fully_disjoint','不含五码馬；全部正式生肖均为四码，单羊非前六重肖，二猴兔均属上期。'),
('JJ12','龍','狗蛇','虎兔豬','','fully_disjoint','不含馬；四码龍为单肖、上期狗兔分属二三；三肖含两个2路身份。'),
('JJ13','馬','鼠蛇','龍猴羊','','fully_disjoint','上期鼠猴分属二三；保持六肖不同，三肖含两个0路，六肖奇偶为4/2。'),
('JJ14','馬','龍蛇','虎羊豬','','fully_disjoint','全部六个正式生肖均不在332前六；零重依赖压力对照，不代表下期零重。'),
('JJ15','馬','牛虎','龍兔蛇','','fully_disjoint','保留旧案馬虎牛3肖；二牛虎跨路、三肖跨三路；更改身份较少的反方。'),
('JJ16','馬','狗蛇','馬龍兔','豬','pair_triple_disjoint_only','理论对照：二、三不共享但單馬与三肖共享；五正式加豬替补，不是用户选定的三栏全分离。'),
('JJ17','馬','狗蛇','狗龍兔','豬','shared_comparison','理论对照：与JJ01同六肖全集，狗二三共享、豬仅替补；不是用户选定的全分离。'),
('JJ18','馬','蛇兔','狗龍豬','','fully_disjoint','同JJ01六肖；二肖同偶，三肖狗龍同0路，保留更集中风险作反方。'),
('JJ19','馬','狗龍','蛇兔豬','','fully_disjoint','同JJ01六肖；二肖同0路同奇、三肖全偶且两肖属2路，集中暴露作反方。'),
('JJ20','馬','龍蛇','狗兔豬','','fully_disjoint','同JJ01六肖；二栏两个上期未出，三肖两肖属于332前六，条件风险改变。')]
Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');prev={'鼠','牛','兔','猴','鷄','狗'};old={'馬','虎','牛','鷄','羊'};out=[]
for id,top,pair,triple,reserves,arch,reason in rows:
 pair=list(pair);triple=list(triple);reserves=list(reserves);shown={top}|set(pair)|set(triple);U=shown|set(reserves);assert U<=set(Z) and len(U)==6 and len(pair)==len(set(pair))==2 and len(triple)==len(set(triple))==3 and not shown.intersection(reserves) and len(reason)>15
 if arch=='fully_disjoint':assert not set(pair)&set(triple) and top not in set(pair)|set(triple) and len(shown)==6 and not reserves
 elif arch=='pair_triple_disjoint_only':assert not set(pair)&set(triple) and top in triple and len(shown)==5 and len(reserves)==1
 else:assert len(set(pair)&set(triple))==1 and len(shown)==5 and len(reserves)==1
 out.append({'id':id,'single':top,'pair':pair,'triple':triple,'reserves':reserves,'architecture':arch,'previous_332_six_overlap':sorted(shown&prev,key=Z.index),'previous_332_formal_overlap':sorted(shown&old,key=Z.index),'added_formal_vs_332':sorted(shown-old,key=Z.index),'removed_formal_vs_332':sorted(old-shown,key=Z.index),'comparison':reason})
sel=out[1];assert len(out)==21 and len({x['id'] for x in out})==21 and sel['id']=='JJ01' and sel['previous_332_six_overlap']==['兔','狗'] and sel['previous_332_formal_overlap']==['馬'] and set(sel['added_formal_vs_332'])=={'狗','蛇','龍','兔','豬'} and set(sel['removed_formal_vs_332'])=={'虎','牛','鷄','羊'}
doc={'status':'MANUAL_RELATED_COMPARISONS_NOT_A_FORECAST','target':2026333,'choice':'JJ01','selected_single':'馬','selected_pair':['狗','蛇'],'selected_triple':['龍','兔','豬'],'selected_reserves':[],'user_explicit_structure_authorization':'fully_disjoint','user_structure_choice_sha256':H(I/'user-333-structure-selection.json'),'previous_332_six':sorted(prev,key=Z.index),'previous_332_seventh':'馬','target_333_result_queried_or_used':False,'candidate_count':len(out),'selection_basis':'User chose six fully disjoint formal signs with no reserve. JJ01 has two 332 first-six identities (狗 and 兔, split between pair and triple), retains only 馬 from the five 332 formal identities, and spans all three roads in the triple. Under the unverified current mapping, the six identities require two balls per road and three odd plus three even for a full three-column outcome; the pair mixes odd/even and two roads. 馬 remains single because it has five mapped numbers rather than four under the equal-code model, not because 13馬 was seventh twice. These are transparent structural preferences only, not evidence that these signs will occur.','exploration_disclosure':'332 result, historical windows, previous displays and comparison structures were inspected before this hand choice. The 21 related designs are not independent trials, preregistered or blind forecasts. JJ00/JJ16/JJ17 are counterfactual structural controls and not the selected user-approved layout. No 333 result queried or used; this does not prove pre-draw timing.','primary_risks':'No single zodiac belongs to multiple columns, so its absence cannot directly break two columns via identity sharing. Different missing signs can still break all columns, and one missing road can break multiple columns: no 0 road breaks pair/triple, no 1 road breaks single/triple, no 2 road breaks pair/triple. All three complete needs six distinct identities in six balls and at least exactly 2/2/2 road, 3 odd/3 even under the current mapping, plus the required identities. This is less likely than five-identity all-complete in the equal model. No reserve is available. Single horse absent breaks the single; its previous two seventh appearances do not imply next-six occurrence.','candidates':out};p=Q/'candidate_design.json';p.write_text(json.dumps(doc,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':doc['status'],'choice':doc['choice'],'candidate_count':len(out),'single':doc['selected_single'],'pair':doc['selected_pair'],'triple':doc['selected_triple'],'reserve':doc['selected_reserves'],'former_six_overlap':sel['previous_332_six_overlap'],'old_formal_kept':sel['previous_332_formal_overlap'],'target_333_result_queried_or_used':False,'design_sha256':H(p)},ensure_ascii=False,indent=2))
