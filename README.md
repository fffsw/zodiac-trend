# 生肖开奖走势与非官方观察档案

这是 GitHub Pages 静态站点仓库。**当前版本入口**：[走势图](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [346候选与341–345复盘](https://fffsw.github.io/zodiac-trend/observations/2026346-index.html)。本地预览不等于上线；只有正常推送、Pages部署完成并通过线上核验，才可称正式发布。


## 当前346版本（用户授权发布；条件性、非官方）

- 346人工候选：六肖狗、鷄、牛、龍、鼠、馬；top狗；二肖鷄＋牛；三肖鷄＋龍＋鼠；馬为未展示替补；展示5肖为狗、鷄、牛、龍、鼠。二／三肖共享鷄。展示20码：`03 06 07 09 10 15 18 19 21 22 27 30 31 33 34 39 42 43 45 46`。候选为条件性人工排序，不代表预测优势、中奖或收益保证。
- 本版基于1076行混合来源七球底表：1067条本地混合来源未核验记录、4条用户提供记录、5张用户截图记录。341–344截图显示2026-12-07至12-10，与本版系统参考日期2026-10-13存在时点不一致；345截图只显示期号、不显示日期。来源、日期、号码—生肖映射均未独立认证；走势图日期留空并标记用户截图/未核验。
- 345候选严格按原开奖前方案结算：top狗1/1、二肖牛/鼠1/2、三肖牛/鷄/龍3/3、六肖池5/6、展示5肖4/5、未展示替补馬1/1（替补不计展示命中）。342–344没有可核实赛前方案，未补造成绩。341按最后赛前版本v2正式结算，v1留作版本审计。
- [346观察首页](observations/2026346-index.html) · [完整逐期分析与12生肖](observations/2026346-analysis.md) · [七球走势图](zodiac_trend.html)。
- [1076期七球底表](observations/2026346-all7-draws.csv) · [337–345用户输入审计](observations/2026346-user-input-audit.csv) · [12生肖多窗口账本](observations/2026346-zodiac-ledger.csv) · [341–345方案结算CSV/JSON](observations/2026346-plan-settlement.csv) / [JSON](observations/2026346-plan-settlement.json)。
- [346候选JSON](observations/2026346-design.json) · [来源与授权元数据](observations/2026346-manual-audit-metadata.json) · [复算生成器](observations/2026346-build.py) · [独立验证器](observations/2026346-verify.py) · [前端运行时QC脚本](observations/2026346-frontend-qc.js) · [前端QC报告](observations/2026346-frontend-qc.json) · [SHA-256清单](observations/2026346.sha256)。345历史资料与SHA保留，不回写。

## 345历史版本与原始发布说明（保留；不覆写）

- 2026345候选：六肖鼠、牛、龍、馬、鷄、狗；top狗；二肖鼠＋牛；三肖牛＋鷄＋龍；馬为未展示替补；展示5肖20码。二／三肖共享牛。它是人工结构选择，不代表预测优势、中奖或收益保证。
- 本次复盘输入为本地混合来源未核验1067期（2024001–2026336）＋337–340四期用户／页面记录＋341–344四期用户截图，共1075期。341–344号码、生肖、日期及官方来源未独立核验；截图日期标为2026-12-07至12-10，与当前系统日期2026-10-13冲突。故四期在走势图日期留空、标作用户截图未核验；345方案只在“截图记录准确”的情景下讨论，不宣称这些开奖在当前日期已经发生。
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
