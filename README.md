# 生肖开奖走势与非官方观察档案

这是GitHub Pages静态站点。**入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · [观察与复盘索引](https://fffsw.github.io/zodiac-trend/observations/) · [2026355候选与354复盘](https://fffsw.github.io/zodiac-trend/observations/2026355-index.html)。走势图已追加用户截图提供的354结果（06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊；K=7；第三方年度历史接口在期号、顺序、生肖与时间上一致，与2405期历史文件同源，非官方认证），日期标作手工未核验；353为文字消息转录；原始CSV不覆盖。2026355为新一轮探索性人工候选（2026-12-20），改为按状态类命中率排序，不保证命中，也不是可信赛前时间戳。

## 历史数据（2405期，2020130–2026354）

- [observations/macaujc2-history-2020130-2026354.csv](observations/macaujc2-history-2020130-2026354.csv)：**2405 期**（2020130–2026354，含354追加行；354来自用户截图）；此前 2404 期版本 [macaujc2-history-2020130-2026353.csv](observations/macaujc2-history-2020130-2026353.csv) 与 2403 期版本 [macaujc2-history-2020130-2026352.csv](observations/macaujc2-history-2020130-2026352.csv) 保留不覆盖。
- [observations/macaujc2-history-2020130-2026352.csv](observations/macaujc2-history-2020130-2026352.csv)：第三方历史接口（history.macaumarksix.com，2020–2026 年度文件）合并清理后的 2403 期完整开奖，含 7 个号码、7 个生肖、去重生肖数与重肖数；与站内 1083 期逐码零差异。来源与清理说明见 [2026353-history-source-note.json](observations/2026353-history-source-note.json)。
- 统计口径（2405 期）：每期不同生肖均值 5.67（K=7 占 13.6%）；相邻期重肖均值 2.75（恰好3个占 37.9%）；K=7 的期之后重肖均值 3.42；四码肖上一期出现→次期再现 46.8%、缺席→出现 45~47%，五码肖出现 57.3%。

## 2026355条件候选（当前展示；规则已改）

- 六肖池**馬、狗、牛、鷄、鼠、兔**；Top**馬**；A狗/B牛/C鷄/D鼠；二肖**狗＋牛**；三肖**狗＋鷄＋鼠**；展示五肖**馬、狗、牛、鷄、鼠**；**兔**替补。
- 展示21码：`01 06 07 09 10 13 18 19 21 22 25 30 31 33 34 37 42 43 45 46 49`；六肖池25码：`01 04 06 07 09 10 13 16 18 19 21 22 25 28 30 31 33 34 37 40 42 43 45 46 49`。
- **规则改动**：不再用“上期3个身份 + 缺席五码肖 + 1个新肖”（3旧2新）约定，也不再按连开期数排序；改为把354之后的每个生肖归入一个状态类，按该类在2405行历史（2398个同年相邻期对）的次期出现率排序：five_present 57.3% > old4_streak2p_single 49.4% > new4_gap1 47.0% > old4_streak1_single 46.8% > new4_gap2_3 45.2% > old4_streak1_multi 44.4% > new4_gap4p 42.3%，并列按近30期 → 近50期 → 页面顺序，取前5展示、第6替补。Top 仍是 馬，但它现在是类命中率最高才排第一，五码肖身份不再单独给位。
- 期望命中身份数：展示约2.50（类模型，样本内偏乐观）／2.92（均匀K/12）；六肖池 2.97／3.50。差约+0.08，**不构成预测优势**；走前向回放显示新规则与旧约定无显著差别（2.454 vs 2.467，配对差-0.010）。
- 集中风险：狗 同时是 A 位、二肖与三肖成员（狗不开则两栏同时不完整）；馬 是 Top 单点（五码肖每期约45%不开）。
- [355说明页](observations/2026355-index.html) · [354复盘与355完整分析](observations/2026354-settlement.md) · [候选JSON](observations/2026355-candidate.json) · [机器审计](observations/2026355-analysis-audit.json) · [冻结记录（非预注册）](observations/2026355-freeze-record.json) · [SHA清单](observations/2026355.sha256)。

## 2026354已发布候选结算与近40期失利审计

- 用户截图结果：`06牛、41虎、02蛇、49馬、23猴、45狗 + 24羊`（截图可见期号与 2026-12-20 21:32:32；K=7；与353只重复 牛、狗 2 个身份）。第三方年度历史接口给出相同期号、顺序、生肖与时间（与仓库历史文件同源，非官方认证）。
- 354候选结算：Top馬 **命中**（49）1/1；二肖鷄＋鼠 0/2；三肖鷄＋羊＋兔 1/3（羊）；展示五肖 **2/5** 身份、21码命中 `24 49` 2个（均匀期望3.00）；六肖池 3/6 身份、25码命中 `02 24 49` 3个（期望3.57）；替补蛇命中（02）。
- **近40期审计（2026309–2026354，已发布名单）**：展示五肖身份命中均值 **2.70**（均匀基线 2.46，差 +0.24，t=+1.74）；Top 命中率 60%；二肖完整 25%、三肖完整 5%（均匀 20.5%／8.05%）；六肖池 3.15（均匀 2.95）；展示号码 3.17（均匀 3.00）。最近 8 期偏低（配对差 -0.30，t=-0.97）在统计上是普通波动。主因：五个身份的格式上限、二肖/三肖栏位天然难完整、“3旧2新”约定与实际重肖数不符（实际刚好重3个身份只占 37.9%）、状态信号本身很薄、K=7 期均匀基线升到 2.92。
- [354复盘与355完整分析](observations/2026354-settlement.md) · [机器结算](observations/2026354-settlement.json) · [354来源记录](observations/2026355-source-354.json) · [第三方核对](observations/2026355-source-crosscheck.json) · [录入审计](observations/2026355-user-input-audit.csv) · [354候选（保留）](observations/2026354-candidate.json) · [354分析（保留）](observations/2026354-analysis.md)。

## 2026354条件候选（历史候选；已按354结算）

- 六肖池**馬、鷄、鼠、羊、兔、蛇**；Top**馬**（五码肖）；A鷄/B鼠/C羊/D兔；二肖鷄＋鼠；三肖鷄＋羊＋兔；展示五肖**馬、鷄、鼠、羊、兔**；**蛇**替补。展示五肖中鷄、鼠、兔是353的3个身份，馬（五码肖，353缺席2期）、羊为新身份；3旧2新是名单结构约定，不是预测重3肖。
- 展示21码：`01 04 07 10 12 13 16 19 22 24 25 28 31 34 36 37 40 43 46 48 49`；六肖池25码：`01 02 04 07 10 12 13 14 16 19 22 24 25 26 28 31 34 36 37 38 40 43 46 48 49`（含馬的五码，故为21/25）。
- 规则与 353 v2 同一套，只换数据：旧肖按连开期数取 鼠（连6）、兔（连2）、鷄（连1）；新肖必含缺席的五码肖 馬，再取 gap 1 且近30期最高的 羊，蛇为替补；A–D 按近30期出场率排序。**Top 仍押五码肖 馬（与353相同），约45%概率不开、一旦不开该栏归零。** 期望命中身份数：展示约2.44、池约2.89，与均匀基线差约0.03–0.06，几乎全部来自"把五码肖放进名单"，**不构成预测优势**；规则在353结果后写下，无样本外地位。
- [354说明页](observations/2026354-index.html) · [完整分析](observations/2026354-analysis.md) · [候选JSON](observations/2026354-candidate.json) · [机器审计](observations/2026354-analysis-audit.json) · [冻结记录（非预注册）](observations/2026354-freeze-record.json) · [353复盘](observations/2026353-settlement-v2.md) · [SHA清单](observations/2026354.sha256)。

## 2026353已发布候选结算（v2为结算对象；v1留档，不混算）

- 用户文字消息结果：`34鷄、46鷄、43鼠、16兔、42牛、31鼠 + 21狗`（鷄、鼠各2球；去重5个身份；352→353只重复兔、鼠2个身份）。第三方年度历史接口给出相同期号、顺序、生肖与时间（与仓库历史文件同源，非官方认证）。
- **v2（当期展示版本）**：Top馬0/1；二肖鼠＋虎1/2（中鼠，2球）；三肖鼠＋蛇＋鷄2/3（中鼠、鷄，4球）；展示五肖2/5身份、21码命中`31 34 43 46`共4个（期望3.00）；六肖池3/6身份、25码命中5个（期望3.57）；替补牛命中42。
- **v1（赛前已被v2取代，仅留档）**：Top狗1/1；二肖牛＋鼠2/2完整；三肖牛＋羊＋猴1/3；展示五肖3/5身份、20码4个；六肖池4/6身份、24码6个；替补鷄命中34、46。**本次应要求做的 v2 修订在当期降低了命中**，已如实记录；单期结果不能证明任何规则优劣。
- 失败主因：Top押五码肖馬而馬缺席；旧肖按连开排序挑出虎、蛇均未开（连开信号的预测力本就不显著，z≈0.6）；"展示含3个旧身份"连续第二期与现实不符（实际重2个）。
- [353复盘](observations/2026353-settlement-v2.md) · [机器结算](observations/2026353-settlement-v2.json) · [353来源记录](observations/2026354-source-353.json) · [第三方核对](observations/2026354-source-crosscheck.json) · [录入审计](observations/2026354-user-input-audit.csv) · [v2候选（保留）](observations/2026353-candidate-v2.json) · [v1候选（保留）](observations/2026353-candidate.json)。

## 2026353候选修订 v2（历史候选；已于353结算）

- 六肖池**馬、鼠、虎、蛇、鷄、牛**；Top**馬**（五码肖）；A鼠/B虎/C蛇/D鷄；二肖鼠＋虎；三肖鼠＋蛇＋鷄；展示五肖**馬、鼠、虎、蛇、鷄**；**牛**替补。展示五肖中鼠、虎、蛇是352的3个身份，馬、鷄为新身份；3旧2新是名单结构约定，不是预测重3肖。
- 展示21码：`01 02 05 07 10 13 14 17 19 22 25 26 29 31 34 37 38 41 43 46 49`；六肖池25码：`01 02 05 06 07 10 13 14 17 18 19 22 25 26 29 30 31 34 37 38 41 42 43 46 49`（含馬的五码，故为21/25）。
- 规则：旧肖一侧按连续开出期数取鼠（5期）、虎（3期）、蛇；新肖一侧必含五码肖馬，另取刚缺席的四码肖鷄、牛。**改版主因是 v1 完全漏掉五码肖**（单肖出现概率 55.4% 对 44.8%）。期望命中身份数：展示约2.44、池约2.89，与均匀基线差约0.02，**不构成预测优势**。
- [v2说明页](observations/2026353-reforecast-v2-index.html) · [修订报告](observations/2026353-reforecast-v2.md) · [v2候选JSON](observations/2026353-candidate-v2.json) · [v2机器审计](observations/2026353-reforecast-v2.json) · [v1候选（保留）](observations/2026353-candidate.json) · [v1完整分析](observations/2026353-analysis.md) · [352复盘](observations/2026352-settlement.md) · [v2 SHA清单](observations/2026353-reforecast-v2.sha256)。

## 2026352已发布候选结算（原候选不回写）

- 截图结果：`31鼠、02蛇、23猴、12羊、44豬、17虎 + 16兔`（2026-12-18 21:32:32）；七个身份互不相同，351→352只重复虎、鼠两个身份。
- 原Top狗0/1；二牛＋鼠1/2（中鼠31）；三牛＋龍＋馬0/3；展示五肖1/5身份、21码命中1；六肖池1/6身份、25码命中1；替补鷄0/1。失败主因是当期7个身份中5个不在池内，且实际只重2个身份使"展示含3个旧身份"的结构要求无法被满足。
- [352结算](observations/2026352-settlement.md) · [机器结算](observations/2026352-settlement.json) · [352原候选（保留）](observations/2026352-candidate.json)。

## 2026352历史候选（原发布版本保留）

- 六肖狗、牛、鼠、鷄、龍、馬；Top狗；A牛/B鼠/C龍/D馬；二牛＋鼠；三牛＋龍＋馬；展示狗、牛、鼠、龍、馬；鷄替补。展示五肖中的牛、鼠、馬正好是351的3个身份；这是名单结构约束，不是预测实际重复数。
- 展示21码：`01 03 06 07 09 13 15 18 19 21 25 27 30 31 33 37 39 42 43 45 49`；六肖池25码：`01 03 06 07 09 10 13 15 18 19 21 22 25 27 30 31 33 34 37 39 42 43 45 46 49`。
- [候选页](observations/2026352-index.html) · [完整分析](observations/2026352-analysis.md) · [候选JSON](observations/2026352-candidate.json) · [审计JSON](observations/2026352-analysis-audit.json) · [351复盘](observations/2026351-settlement.md) · [来源与SHA清单](observations/2026352.sha256)。主窗排序属事后探索；不证明预测优势。候选记录不是方法的预注册或验证。

## 351本地复核修订 v2（历史候选；已按用户截图结算）

- 截点350，目标351。六肖：馬、龍、狗、鷄、牛、鼠；Top馬；A=狗、B=龍；二肖狗＋龍；三肖狗＋鷄＋牛；展示馬、狗、龍、鷄、牛；鼠替补。二/三肖共享A=狗。
- 展示21码：`01 03 06 09 10 13 15 18 21 22 25 27 30 33 34 37 39 42 45 46 49`；Universe25码：`01 03 06 07 09 10 13 15 18 19 21 22 25 27 30 31 33 34 37 39 42 43 45 46 49`。本次仅调整A/B角色及三肖；六肖、Top、展示五肖成员、替补与21/25码不变（显示顺序随A/B调整为馬、狗、龍、鷄、牛）。主窗证据与短窗反证见[完整复核报告](observations/2026351-reforecast-v2.md)。
- [351说明页](observations/2026351-index.html) · [当前修订候选](observations/2026351-candidate-v2.json) · [复核记录JSON](observations/2026351-reforecast-v2.json) · [修订登记](pre-registration/2026351-reforecast-v2.json) · [初版v5候选](observations/2026351-candidate.json) · [初始预注册](pre-registration/2026351.json) · [v2发布档案](observations/archive/2026351-reforecast-v2-release/README.md) · [SHA-256](observations/2026351.sha256)。
- 351结果现按用户提供截图追加赛后结算（日期不可见、未独立认证），见[结算复盘](observations/2026351-settlement.md)；此记录不回写351原预注册、v5冻结候选或v2候选。
- [首次公开来源复核档案](observations/2026351-reforecast.md)与[来源证据](observations/2026351-reforecast-evidence.json)仍保留；未核实论坛和非本期期号的外部预测权重为0。

## 350已发布候选结算（原候选不回写）

- 截图结果：`15龍、39龍、37馬、07鼠、23猴、20豬 + 17虎`。原Top馬1/1；二牛＋狗0/2；三牛＋龍＋鷄1/3；六肖3/6、展示2/5、替补鼠1/1；展示码3/21、Universe码4/25。失败原因重点见[350复盘](observations/2026351-analysis.md)。
- [350结算](observations/2026350-settlement.md) · [机器结算](observations/2026350-settlement.json) · [350原发布冻结快照](observations/archive/2026350-release-snapshot/README.md)。

## 350历史候选（原发布版本保留）

六肖馬、牛、狗、龍、鷄、鼠；Top馬；二牛＋狗；三牛＋龍＋鷄；展示馬、牛、狗、龍、鷄；鼠替补。原候选、分析、审计与预注册见[350候选报告](observations/2026350-analysis.md)，原发布清单见[冻结SHA](observations/archive/2026350-release-snapshot/2026350-original.sha256)。

## 349已发布候选结算（原候选不回写）

- 用户截图转录结果：`47猴、49馬、33狗、18牛、21狗、31鼠 + 48羊`。原349候选Top龍0/1；二牛＋狗2/2完整；三牛＋鷄＋馬2/3未完整；六肖4/6、展示五肖3/5、替补羊1/1；展示21码命中18、21、33、49共4/21；Universe 25码命中18、21、33、48、49共5/25。
- [349结算说明](observations/2026349-settlement.md) · [机器结算](observations/2026349-settlement.json) · [349原发布冻结快照](observations/archive/2026349-release-snapshot/README.md) · [349原候选页](observations/2026349-index.html)。

## 349历史候选（原版本保留）

六肖龍、牛、狗、鷄、馬、羊；Top龍；二牛＋狗；三牛＋鷄＋馬；展示龍、牛、狗、鷄、馬，羊替补。原分析、预注册与SHA不回写，详见[349原候选报告](observations/2026349-analysis.md)及[349原发布SHA（冻结快照）](observations/archive/2026349-release-snapshot/2026349-original.sha256)。

## 348已发布候选结算（原候选不回写）

结果`43鼠、12羊、15龍、31鼠、17虎、26蛇 + 23猴`；Top龍1/1；二虎＋豬1/2未完整；三虎＋馬＋牛1/3未完整；六肖2/6、展示五肖2/5、替补鷄0/1；展示21码中15、17共2/21。原始快照保留于[348冻结档案](observations/archive/2026348-release-snapshot/README.md)，结算见[348 settlement](observations/2026348-settlement.md)。

## 347历史版本（开奖前修订01；原始预注册保留）

- **347开奖前历史候选（非官方、条件性）：**六肖狗、牛、鷄、龍、馬、羊；top狗；二肖牛＋鷄；三肖牛＋龍＋馬；展示狗、牛、鷄、龍、馬，羊为替补。展示21码：`01 03 06 09 10 13 15 18 21 22 25 27 30 33 34 37 39 42 45 46 49`。
- 347结果后来由用户截图转录为`46鷄、15龍、49馬、04兔、41虎、32豬＋02蛇`；截图可见期号2026347但未显示开奖日期，结果未独立核验。该截图不回写或覆盖347开奖前原始预注册及修订01。
- 修订01于347结果出现前记录；原始[`pre-registration/2026347.json`](pre-registration/2026347.json)不改写，另存[`修订预注册`](pre-registration/2026347-amendment-01.json)。完整理由见[修订复盘页](observations/2026347-amendment-01-index.html)、[分析全文](observations/2026347-amendment-01-analysis.md)和[分数JSON](observations/2026347-amendment-01-score.json)。
- 修订使用明示的标准化多窗口排名；权重/规则是在查看346截点数据后按当时需求设定，属于探索性分析，不是查看数据前预注册的模型，也未做样本外验证。三种权重下六肖池集合相同，但馬/羊的展示与替补次序敏感；历史频率不改变未来开奖结果概率。
- 346原候选结算保持原样：top狗0/1、二肖鷄/牛1/2、三肖鷄/龍/鼠1/3、六肖池2/6、展示2/5、替补馬0/1；展示20码中15、30及特码18共3/20。该结算对应原始v0，不回改为修订候选。
- 341–346与两网页端点交叉一致不等于官方/监管认证；337–340及1067条本地混合记录仍未独立核验；347截图结果的日期未显示，不由348日期反推。原始页面：[初版347页面](observations/2026347-index.html) · [初版分析](observations/2026347-analysis.md) · [初版发布快照](observations/archive/2026347-revision0/README.md)。
- [走势图](https://fffsw.github.io/zodiac-trend/) · [当前观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [发布前347状态核验](observations/2026347-prepublish-status-check.json) · [来源核验](observations/2026347-source-verification.json) · [12肖账本](observations/2026347-zodiac-ledger.csv) · [SHA清单](observations/2026347.sha256) · [验证器](observations/2026347-verify.py) · [前端smoke](observations/2026347-frontend-qc.js)。

## 346历史发布（保留；赛后在347复盘中结算）

346原始候选页与SHA保留于[346历史首页](observations/2026346-index.html)、[346完整分析](observations/2026346-analysis.md)、[346原SHA](observations/2026346.sha256)。历史文件不回写；共享入口的346发布原貌由`observations/archive/2026346-release-snapshot/`按原SHA保全。

## 345历史版本与原始发布说明（保留；不覆写）

- 2026345候选：六肖鼠、牛、龍、馬、鷄、狗；top狗；二肖鼠＋牛；三肖牛＋鷄＋龍；馬为未展示替补；展示5肖20码。二／三肖共享牛。它是人工结构选择，不代表预测优势、中奖或收益保证。
- 345历史发布时的输入快照为1067条本地混合来源记录＋337–340四条用户记录＋341–344四张截图。旧版当时以2026-10-13为参考时点，将后续日期记作顺序冲突；这是历史版本判断，不沿用为当前发布阻碍。在该后期历史工作记录中曾按2026-12-14 UTC参考日期，341–346所列日期2026-12-07至12-12均已过去；到2026-12-12，这些期号、日期、顺序及生肖标签已与macaujc和kj.10260两个端点交叉核对一致。此一致性不是官方认证；345旧报告及SHA保留为历史版本。
- 341只按最后赛前版本v2正式结算，首版v1保留作版本审计；没有找到342–344赛前保存方案，不虚构命中率。309–340共29条历史方案在`observations/2026341-saved-plan-review.csv`保存，本次引用而不覆盖。
- 七球口径：每球等权计球频；同一期独肖和跨期交集按生肖身份去重。第七球计入七球频数/身份集合，但不接成位置6的右邻。当前窗与紧邻前一个、不重叠N期比较；窗口相互相关，不能把差值当独立证据累加。
- `observations/2026345-index.html`：当期入口；`2026345-analysis.md`：逐期结算、完整12生肖、窗口解释和345候选。
- `2026345-all7-draws.csv`、`2026345-user-input-audit.csv`：1075期底表及337–344用户输入/截图审计（截图日期只在审计表保留，走势图日期留空）。
- `2026345-zodiac-ledger.csv`、`2026345-plan-settlement.csv`、`2026345-v2-fixed-list-stress.csv`：12生肖多窗口账本、341方案结算及342–344缺档、事后固定名单压力测试（不是赛前预测成绩）。
- `2026345-design.json`、`2026345-manual-audit-metadata.json`、`2026345-plan-settlement.json`：方案、来源/日期冲突/授权和机器可读结算。
- `2026345-build.py`、`2026345-verify.py`、`2026345-frontend-qc.js`、`2026345.sha256`：生成、独立验证、运行时QC和本版SHA清单。旧341页面、资料、快照及SHA不回写。

## 341历史发布口径（不覆写）

- 每期全部七球同权计入球频和生肖身份集合；同肖重复逐球计频。独肖数、跨期交集按生肖身份去重。
- 生肖环相邻与位置数组相邻分开统计。前六位置只比1–2至5–6五条边；第七位单独审计，不混作位置6的右邻，但仍纳入七球频数与身份分析。
- 341候选（短期波动重析）：六肖鼠、牛、虎、兔、蛇、猴；top鼠；二肖牛＋虎；三肖牛＋猴＋兔；二／三肖共用牛；蛇为未展示替补。显示5肖、20码；与340独肖仅重牛（1/5），上一版显示5肖与340全重合。用户已授权复盘定案并直接上线。
- 用户提供的340记录（24、45、01、26、03、30、27）用于341复盘；来源、日期及号码—生肖映射未独立核验。337–340四期均由用户提供且未独立核验。短期波动分析比较近5/10/20/45期与紧邻同长窗口，并另用本地数据截止336做敏感性复核；341候选不代表预测优势。该结果没有回写340发布时的赛前状态，统计不保证命中或收益。
- 341初版展示狗、馬、羊、蛇、龍，被短期波动重析取代后，原始126项SHA与文件快照冻结于 [`observations/archive/2026341-v1-all7/`](observations/archive/2026341-v1-all7/README.md)；340发布前完整原貌和100项SHA对应文件另存于 [`observations/archive/2026340-v1-all7/`](observations/archive/2026340-v1-all7/README.md)。原340页面里的“结果未查询或使用”只表示发布当时状态。更早的339全七球和六球版分别保存在 [`observations/archive/2026339-v2-all7/`](observations/archive/2026339-v2-all7/README.md) 与 [`observations/archive/2026339-v1-sixball/`](observations/archive/2026339-v1-sixball/README.md)。

## 341发布文件

- `zodiac_trend.html`：保留既有走势图布局、图例、输入区、指标列和绿色特码显示；新增340记录并展示341候选。
- `observations/2026341-index.html`：341复盘首页；`observations/2026341-analysis.md`：完整12生肖、逐期方案命中/漏项、环邻/重肖/位置审计与方案报告。
- `observations/2026341-all7-draws.csv`：1071期输入底表；337–340逐行标记为用户提供、未核验。
- `observations/2026341-all7-zodiac-profile.csv`、`2026341-all7-intersections.csv`：12生肖滚动频数与相邻期身份交集。
- `observations/2026341-short-window-volatility.csv`、`2026341-short-window-5draw-blocks.csv`：最近5/10/20/45期与前一紧邻窗口的球数／出镜期差，以及近45期九组不重叠5期块。
- `observations/2026341-position-neighbor-audit.csv`、`2026341-repeat-identity-neighbor-audit.csv`：逐期位置审计及逐重肖环邻明细。
- `observations/2026341-saved-plan-review.csv`、`2026341-340-settlement.json`：已保存方案逐项命中/漏项与340赛后结算。
- `observations/2026341-design.json`、`2026341-all7-draw-structure-summary.json`、`2026341-manual-audit-metadata.json`：方案、统计与来源/授权元数据。
- `observations/2026341-all7-reanalysis.py`、`2026341-verify.py`、`2026341-frontend-qc.js`：复算、离线校验与走势图运行时检查。
- `observations/2026341.sha256`：重析后发布清单，含冻结340快照与341 v1初版快照对应文件的哈希校验（清单不包含自身）。

在仓库根目录复算与验证：

```bash
python3 observations/2026341-all7-reanalysis.py
python3 observations/2026341-all7-reanalysis.py --check
node observations/2026341-frontend-qc.js
python3 observations/2026341-verify.py
```

## 发布纪律

正式上线以已推送提交和GitHub Pages线上核验为准。部署只通过已审阅的常规Git提交与快进推送完成；不要运行会删除`.git`或强制覆盖远端的旧辅助脚本。历史页面、来源披露、统计口径和SHA清单须一并维护。
