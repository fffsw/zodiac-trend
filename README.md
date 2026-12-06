# 生肖开奖走势与非官方观察档案

这是 GitHub Pages 静态站点仓库。**当前正式站点**：[走势图](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [341全七球复盘与人工展示](https://fffsw.github.io/zodiac-trend/observations/2026341-index.html)。本地预览不等于上线；只有正常推送、Pages部署完成并通过线上核验，才可称正式发布。

## 当前341发布口径

- 每期全部七球同权计入球频和生肖身份集合；同肖重复逐球计频。独肖数、跨期交集按生肖身份去重。
- 生肖环相邻与位置数组相邻分开统计。前六位置只比1–2至5–6五条边；第七位单独审计，不混作位置6的右邻，但仍纳入七球频数与身份分析。
- 341候选：六肖龍、蛇、馬、羊、鷄、狗；top狗；二肖馬＋羊；三肖馬＋蛇＋龍；二／三肖共用馬；鷄为未展示替补。用户已授权由助手复盘定案并直接上线。
- 用户提供的340记录（24、45、01、26、03、30、27）用于341复盘；来源、日期及号码—生肖映射未独立核验。该结果没有回写340发布时的赛前状态。统计仅为描述，不保证命中或收益。
- 340发布前完整原貌和100项原SHA对应文件，保存在 [`observations/archive/2026340-v1-all7/`](observations/archive/2026340-v1-all7/README.md)。原340页面里的“结果未查询或使用”只表示发布当时状态。更早的339全七球和六球版分别保存在 [`observations/archive/2026339-v2-all7/`](observations/archive/2026339-v2-all7/README.md) 与 [`observations/archive/2026339-v1-sixball/`](observations/archive/2026339-v1-sixball/README.md)。

## 341发布文件

- `zodiac_trend.html`：保留既有走势图布局、图例、输入区、指标列和绿色特码显示；新增340记录并展示341候选。
- `observations/2026341-index.html`：341复盘首页；`observations/2026341-analysis.md`：完整12生肖、逐期方案命中/漏项、环邻/重肖/位置审计与方案报告。
- `observations/2026341-all7-draws.csv`：1071期输入底表；337–340逐行标记为用户提供、未核验。
- `observations/2026341-all7-zodiac-profile.csv`、`2026341-all7-intersections.csv`：12生肖滚动频数与相邻期身份交集。
- `observations/2026341-position-neighbor-audit.csv`、`2026341-repeat-identity-neighbor-audit.csv`：逐期位置审计及逐重肖环邻明细。
- `observations/2026341-saved-plan-review.csv`、`2026341-340-settlement.json`：已保存方案逐项命中/漏项与340赛后结算。
- `observations/2026341-design.json`、`2026341-all7-draw-structure-summary.json`、`2026341-manual-audit-metadata.json`：方案、统计与来源/授权元数据。
- `observations/2026341-all7-reanalysis.py`、`2026341-verify.py`、`2026341-frontend-qc.js`：复算、离线校验与走势图运行时检查。
- `observations/2026341.sha256`：本次发布清单，含冻结340快照对应文件的哈希校验（清单不包含自身）。

在仓库根目录复算与验证：

```bash
python3 observations/2026341-all7-reanalysis.py
python3 observations/2026341-all7-reanalysis.py --check
node observations/2026341-frontend-qc.js
python3 observations/2026341-verify.py
```

## 发布纪律

正式上线以已推送提交和GitHub Pages线上核验为准。部署只通过已审阅的常规Git提交与快进推送完成；不要运行会删除`.git`或强制覆盖远端的旧辅助脚本。历史页面、来源披露、统计口径和SHA清单须一并维护。
