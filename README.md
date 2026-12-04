# 生肖开奖走势与非官方观察档案

这是 GitHub Pages 静态站点仓库。**正式网站**：[走势图](https://fffsw.github.io/zodiac-trend/) · [观察索引](https://fffsw.github.io/zodiac-trend/observations/) · [339全七球同权复盘](https://fffsw.github.io/zodiac-trend/observations/2026339-index.html)。本地文件预览或 Arena 临时预览均不代表正式网站已上线；只有推送后完成线上核验才可称正式发布。

## 当前339发布口径

- 统计以每期全部七球同权；同一生肖出现多球时球频数逐球累加。
- 只有统计不同生肖数或相邻期交集时，才按生肖身份去重；不把第七位置列为特殊类别。
- 当前人工展示：六肖鼠、虎、馬、蛇、鷄、狗；top狗；A蛇、B鼠、C鷄、D馬；二蛇鼠；三蛇鷄馬；虎为未展示替补。
- 339开奖结果未查询或使用。337、338由用户提供，来源、日期、映射和赛前状态未独立核验；本地历史源亦非官方认证。分析不能证明预测能力，不保证命中或收益。
- 原先的六球口径339方案完整保留在 [`observations/archive/2026339-v1-sixball/`](observations/archive/2026339-v1-sixball/README.md)，不是当前版。

## 发布文件

- `index.html`：站点根路径跳转。
- `zodiac_trend.html`：七球同权走势图与当前人工方案展示。
- `observations/2026339-index.html`：当前339页面。
- `observations/2026339-analysis.md`：最终复盘与方法边界。
- `observations/2026339-all7-draws.csv`：1069期七球输入表；来源类型逐行标记。
- `observations/2026339-all7-reanalysis.py`：复算滚动生肖账本、身份交集和精确组合参照。
- `observations/2026339-verify.py`：发布内容、生成附件、前端方案和SHA清单离线验证器。
- `observations/2026339.sha256`：本次发布文件SHA-256清单（自身不纳入）。

在仓库根目录可复算与验证：

```bash
python3 observations/2026339-all7-reanalysis.py
python3 observations/2026339-all7-reanalysis.py --check
python3 observations/2026339-verify.py
```

## 发布纪律

正式上线以 `main` 上的提交及 GitHub Pages 线上核验为准。部署只通过已审阅的常规提交/快进推送完成；不要使用会删除 `.git` 或强制覆盖远端的旧辅助脚本。历史方案、来源披露和统计口径变更须一并更新页面、复算附件、验证器与SHA清单。
