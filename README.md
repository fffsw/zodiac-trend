# 生肖开奖走势与非官方观察档案

这是 GitHub Pages 静态站点仓库。**当前版本入口**：[走势图（347候选）](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [347候选与346复盘](https://fffsw.github.io/zodiac-trend/observations/2026347-index.html)。本地预览不等于上线；只有正常推送、Pages部署完成并通过线上核验，才可称正式发布。


## 当前347版本（开奖前已预注册；非官方、条件性）

- **347候选：**六肖狗、鷄、牛、龍、鼠、馬；top狗；二肖鷄＋牛；三肖鷄＋龍＋鼠；展示5肖狗、鷄、牛、龍、鼠，馬为未展示替补。展示20码`03 06 07 09 10 15 18 19 21 22 27 30 31 33 34 39 42 43 45 46`。完整理由与风险见[347复盘首页](observations/2026347-index.html)和[完整分析](observations/2026347-analysis.md)。
- 347候选已在开奖前登记于[`pre-registration/2026347.json`](pre-registration/2026347.json)，截止346。数据SHA、来源证据SHA、窗口指标、候选与Asia/Hong_Kong时点均记录；self-MD5不是签名或可信时间戳。
- 346为`30牛、15龍、36羊、20豬、05虎、47猴＋18牛`。341–346期号、日期、顺序及标签与macaujc历史JSON、kj.10260归档相符，但非官方/监管认证。341–344日期见用户截图，345–346日期来自网页端点；337–340与1067条本地旧记录仍未独立核验。
- 346原候选结算：top狗0/1、二肖鷄/牛1/2、三肖鷄/龍/鼠1/3、六肖池2/6、展示2/5、替补馬0/1；20码中15、30及特码18共3/20。见[结算CSV/JSON](observations/2026347-plan-settlement.csv)和[完整结算](observations/2026347-plan-settlement.json)。
- [双源记录](observations/2026347-source-verification.json) · [1077期底表](observations/2026347-all7-draws.csv) · [来源审计](observations/2026347-user-input-audit.csv) · [12肖账本](observations/2026347-zodiac-ledger.csv) · [SHA清单](observations/2026347.sha256)。
- [构建器](observations/2026347-build.py) · [独立验证器](observations/2026347-verify.py) · [前端smoke](observations/2026347-frontend-qc.js) · [独立验证报告](observations/2026347-verify-report.json) · [smoke结果](observations/2026347-frontend-qc.json)。旧346页面、报告和SHA清单保留；本版在[更正说明](observations/2026347-analysis.md)更新其过时日期提示。

## 346历史发布（保留；赛后在347复盘中结算）

346原始候选页与SHA保留于[346历史首页](observations/2026346-index.html)、[346完整分析](observations/2026346-analysis.md)、[346原SHA](observations/2026346.sha256)。历史文件不回写；共享入口的346发布原貌由`observations/archive/2026346-release-snapshot/`按原SHA保全。

## 345历史版本与原始发布说明（保留；不覆写）

- 2026345候选：六肖鼠、牛、龍、馬、鷄、狗；top狗；二肖鼠＋牛；三肖牛＋鷄＋龍；馬为未展示替补；展示5肖20码。二／三肖共享牛。它是人工结构选择，不代表预测优势、中奖或收益保证。
- 345历史发布时的输入快照为1067条本地混合来源记录＋337–340四条用户记录＋341–344四张截图。原版以2026-10-13为参考时点，故当时把截图日期写作冲突；到2026-12-12，341–346期号、日期、顺序及生肖标签已与macaujc和kj.10260两个端点交叉核对一致。此一致性不是官方认证；345旧报告及SHA保留为历史版本。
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
