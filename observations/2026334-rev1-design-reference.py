#!/usr/bin/env python3
"""Record related designs and a subjective revision before calculating new comparative scores."""
from pathlib import Path
import hashlib,json,subprocess
R=Path('/home/user');A=R/'archive/task308_334_revision';B=A/'before';Q=A/'analysis';I=A/'input';J=lambda p:json.loads(p.read_text());H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert not (Q/'revision_design.json').exists() and not (Q/'revision_candidate_audit.json').exists() and J(Q/'missed_identity_audit.json')['status']=='PASS_POSTHOC_REPEAT_AND_MISSED_IDENTITIES_NOT_FORECAST';subprocess.run(['sha256sum','--quiet','-c',str(A/'before.sha256')],cwd=B,check=True)
# 333 and past windows were already inspected. The following is a transparent manual
# continuation, not a blinded trial, statistical optimization, or a prior preregistration.
rows=[
 ('LL00','馬','狗蛇','龍兔豬','333原正式案完整沿用：保留6肖且6个同栏，但仍不包括333实际漏选的鼠牛。'),
 ('LL01','馬','狗蛇','兔鼠牛','拟修订：保留333馬狗蛇兔共4肖且均同栏，两个原漏选鼠牛同时纳入；为了不把全部333前六原样照搬，接受移除龍豬，仍保留333未出现的蛇兔。'),
 ('LL02','馬','蛇兔','狗鼠牛','与LL01完全同六肖但移动狗兔，正式重合仍4，同栏仅馬蛇2；二栏没有333前六码身份，零重情况下理论上可完整。'),
 ('LL03','馬','鼠牛','狗蛇兔','与LL01完全同六肖但改槽：二栏全部来自333前六，三栏含狗及两只333未出肖。'),
 ('LL04','馬','狗蛇','龍鼠牛','鼠牛均纳入且同栏保留馬狗蛇龍4肖，三栏移除兔豬；与333实际前六重5肖，较LL01更集中。'),
 ('LL05','馬','狗牛','龍兔豬','同栏保留333马狗龍兔豬5肖，纳入牛、移除蛇；鼠仍不选，且与333前六重5肖。'),
 ('LL06','馬','狗鼠','龍兔豬','与LL05比较以鼠替牛，同栏仍保留5肖；牛仍不选，与333前六重5肖。'),
 ('LL07','馬','狗蛇','龍兔牛','同栏保留5肖并加牛，仍保留333两只未出现生肖蛇兔；不包含鼠。'),
 ('LL08','馬','狗鼠','龍兔牛','鼠牛均纳入且保留馬狗龍兔4肖、4个同栏；移除蛇豬，和333前六重5肖。'),
 ('LL09','馬','狗蛇','龍牛鷄','同栏保留馬狗蛇龍4肖并补入牛，另加鷄而不加鼠；相对333前六重4肖。'),
 ('LL10','馬','龍羊','鷄虎蛇','334先前已经上线的KK01作为初版对照，保留333正式馬龍蛇3肖、同栏只有馬。'),
 ('LL11','馬','狗龍','鼠牛豬','保留333正式馬狗龍豬4肖并加鼠牛，正式六码恰等于333前六肖；全中必须六个前期身份全部重出。'),
 ('LL12','馬','蛇鼠','龍兔牛','与LL01均纳入鼠牛且正式保留4肖：保留馬龍蛇兔而移除狗豬；同栏仍4个，333前六重4肖。'),
 ('LL13','馬','蛇兔','龍鼠牛','与LL12同六肖换栏，二肖全属333未出、零重时理论上可能完整，保留同栏3肖。')]
Z=list('鼠牛虎兔龍蛇馬羊猴鷄狗豬');sort=lambda s:[z for z in Z if z in s];prevslots=[{'馬'},{'狗','蛇'},{'龍','兔','豬'}];prior=set().union(*prevslots);last={'鼠','牛','龍','馬','狗','豬'};init={'馬','龍','羊','鷄','虎','蛇'};cs=[]
for i,top,pair,triple,reason in rows:
 ps=set(pair);ts=set(triple);u={top}|ps|ts;assert len(ps)==2 and len(ts)==3 and len(u)==6 and len(reason)>15;cur=[{top},ps,ts];same=[sort(x&y) for x,y in zip(cur,prevslots)];zero=[n for n,s in zip(('single','pair','triple'),cur) if not s&last];cs.append({'id':i,'single':top,'pair':list(pair),'triple':list(triple),'reserves':[],'formal':sort(u),'formal_retained_from_333':sort(u&prior),'prior_formal_retained_count':len(u&prior),'normal_333_retained':sort(u&last),'prior_normal_retained_count':len(u&last),'same_column_with_333':dict(zip(('single','pair','triple'),same)),'same_column_retained_count':sum(map(len,same)),'retained_from_334_initial':sort(u&init),'previously_missed_333_identities_included':sort(u&{'鼠','牛'}),'zero_previous_normal_repeat_theoretically_possible_columns':zero,'comparison_reason':reason})
c={x['id']:x for x in cs};assert len(cs)==14 and (c['LL01']['single'],c['LL01']['pair'],c['LL01']['triple'])==('馬',['狗','蛇'],['兔','鼠','牛']) and c['LL01']['formal_retained_from_333']==['兔','蛇','馬','狗'] and c['LL01']['normal_333_retained']==['鼠','牛','馬','狗'] and c['LL01']['same_column_retained_count']==4 and c['LL01']['previously_missed_333_identities_included']==['鼠','牛'] and c['LL01']['zero_previous_normal_repeat_theoretically_possible_columns']==[] and c['LL02']['zero_previous_normal_repeat_theoretically_possible_columns']==['pair'] and c['LL11']['prior_normal_retained_count']==6 and c['LL10']['prior_formal_retained_count']==3 and c['LL10']['same_column_retained_count']==1
out={'status':'MANUAL_REVISION_DESIGN_NOT_FORECAST','target':2026334,'choice':'LL01','prior_original_release_commit':'4eb0f4a8687cbf2bc438db4fc5eac568e21af40c','user_directive':J(I/'user-repeat-preference.json')['user_clarification_original'],'baseline_clarification':'332正式五肖与333正式六肖仅同馬1肖；334初版与333正式六肖同馬龍蛇3肖、与333正码同馬龍2肖、同栏仅馬1肖。将目标解释为增加上期正式推荐交集，并额外披露同栏及上期实际前六。用户没有指定精确重合数。','selection_basis':'主观结构取舍，不是概率发现：沿用六肖全正式、无替补，保留原单馬和333原二狗蛇、以及333原三中的兔，总共保留333正式身份4肖且同栏4肖；同时把333实际开出但未选的鼠、牛都加入，三栏为兔鼠牛。与333前六重鼠牛馬狗4肖，另有蛇兔2肖不在333前六。为保留鼠牛与四个上期正式身份、并避免直接复制333六个已出身份，接受移除当期已出且原正式的龍豬；不能称龍豬会停或蛇兔会补。选择保留完整旧二栏而非LL12保留龍，是连续性偏好而非更准证明。','reason_not_six_or_five':'原案不改虽保留6个但仍漏鼠牛；六个总席位下若同时加入鼠牛，最多只能保留4个旧正式生肖。5个保留案必须在鼠与牛至少舍弃一个，LL05、LL06、LL07示例；5不是被禁止，也不是比4更差的预测。用户只表达增加重复，没有指定应是几肖。','risk_and_counterexample':'被选方案单馬、二狗蛇、三兔鼠牛都依赖至少一个333前六生肖；若与333前六零重，三个栏目必然均不完整。全栏需馬狗蛇兔鼠牛六个不同身份且与333前六恰好重馬狗鼠牛四肖；仅是必要非充分条件。蛇兔333缺失仍在选案，缺蛇或兔会再次拖断各自栏目；不同身份缺失仍可同时拖断二三。相同六肖换成LL02可让二蛇兔在零重时有理论完整可能，但同栏保留由4减至2。LL12保留龍而不保留狗，同样兼顾鼠牛、4个正式及4个同栏，说明选择不是唯一解。','selection_timing_disclosure':'333前六结果、历史窗口、此前334初版及其候选分析均已看过；本文件在本次候选回放计算之前记录主观选择，但不是赛前注册、独立盲测或未过拟合证明。未查询或使用334结果，不代表尚未开奖。','structure_continuity':'此前用户选择的六肖全正式、互不重复且无替补结构，沿用到修订；不声称用户为本次具体生肖另行投票。','target_334_result_queried_or_used':False,'candidates':cs,'input_sha256':{'missed_identity_audit':H(Q/'missed_identity_audit.json'),'user_preference':H(I/'user-repeat-preference.json'),'frozen_baseline_manifest':H(A/'before.sha256')}};(Q/'revision_design.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(json.dumps({'status':out['status'],'choice':out['choice'],'candidate_count':len(cs),'selection':c['LL01'],'target_334_result_queried_or_used':False,'design_sha256':H(Q/'revision_design.json')},ensure_ascii=False,indent=2))
