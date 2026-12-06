# 生肖开奖走势与非官方观察档案

这是 GitHub Pages 静态站点仓库。**正式网站**：[走势图](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [340全七球复盘与人工展示](https://fffsw.github.io/zodiac-trend/observations/2026340-index.html)。本地文件预览或 Arena 临时预览均不代表正式网站已上线；只有推送后完成线上核验才可称正式发布。

## 当前340发布口径

- 计数以每期全部七球同权；重复生肖按球数累加，单期独肖数和跨期交集才按生肖身份去重。
- 生肖环相邻与位置数组相邻分开统计。位置1–6只比较五条相邻边；第七位单独审计、不混作位置6的右邻，但照常纳入所有七球频数及身份集合。
- 340候选：六肖蛇、馬、羊、猴、鷄、狗；top鷄；二馬＋蛇；三馬＋羊＋猴；二／三肖共用馬；狗为未展示替补。
- 用户提供的339结果已用于340赛后复盘；来源、日期及生肖映射未独立核验。340结果未查询或使用。统计不证明预测能力，不保证命中或收益。
- 339赛前七球版本保存在 [`observations/archive/2026339-v2-all7/`](observations/archive/2026339-v2-all7/README.md)，含原33项SHA校验对应的完整冻结快照。此前六球口径也保留在 [`observations/archive/2026339-v1-sixball/`](observations/archive/2026339-v1-sixball/README.md)。

## 发布文件

- `zodiac_trend.html`：七球同权走势图与340人工方案；保留原走势图布局、图例、输入和指标展示。
- `observations/2026340-index.html`：340复盘首页；`observations/2026340-analysis.md`：完整报告。
- `observations/2026340-all7-draws.csv`：1070期输入底表，逐行保留来源标记。
- `observations/2026340-all7-zodiac-profile.csv`：12生肖滚动球频与出镜期账本。
- `observations/2026340-position-neighbor-audit.csv`、`observations/2026340-repeat-identity-neighbor-audit.csv`：环邻与位置邻位逐期/逐重肖审计。
- `observations/2026340-saved-plan-review.csv`：保存方案逐项命中、漏项回看；`2026340-339-settlement.json`：339赛后结算。
- `observations/2026340-all7-reanalysis.py`：从输入表复算附件与报告；`observations/2026340-verify.py`：发布内容、图表、归档快照和SHA验证器。
- `observations/2026340.sha256`：本次发布SHA-256清单（不含清单自身）。

在仓库根目录复算与验证：

```bash
python3 observations/2026340-all7-reanalysis.py
python3 observations/2026340-all7-reanalysis.py --check
python3 observations/2026340-verify.py
```

## 发布纪律

正式上线以 `main` 上的提交及 GitHub Pages 线上核验为准。部署只通过已审阅的常规提交/快进推送完成；不要使用会删除 `.git` 或强制覆盖远端的旧辅助脚本。历史方案、来源披露和统计口径变更须一并更新页面、复算附件、验证器与SHA清单。
