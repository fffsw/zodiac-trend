#!/usr/bin/env python3
"""Freeze and publish a source-aware second review of the local 2026351 candidate.

This script deliberately does not change the 350 settlement, historical inputs, or the
original 351 decision. It records why a fresh source review did not justify a forced
selection change, updates the 351 landing surfaces, and preserves the initial release.
"""
from __future__ import annotations
import hashlib, html, json, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / "observations"
PRE = ROOT / "pre-registration"
ARCHIVE = OBS / "archive/2026351-initial-release"
SNAPSHOT = ARCHIVE / "snapshot"
ORIGINAL_COMMIT = "732a5fd0bd0ac37baae6409ada847cc9bafa6a29"
ORIGINAL_MANIFEST_SHA256 = "e1dcee2f3107986119256b40a33ea245b6c239975e68d62157ad390107813752"
SNAPSHOT_PATHS = [
    "README.md",
    "zodiac_trend.html",
    "observations/README.md",
    "observations/index.html",
    "observations/2026351-analysis.md",
    "observations/2026351-build.py",
    "observations/2026351-candidate.json",
    "observations/2026351-frontend-qc.js",
    "observations/2026351-frontend-qc.json",
    "observations/2026351-index.html",
    "observations/2026351-manual-decisions.json",
    "observations/2026351.sha256",
    "observations/2026351-verify.py",
    "observations/2026351-verify-report.json",
    "pre-registration/README.md",
    "pre-registration/2026351.json",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def readj(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def writej(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def freeze_initial_release():
    index_path = ARCHIVE / "snapshot-index.json"
    if index_path.exists():
        index = readj(index_path)
        assert index["source_commit"] == ORIGINAL_COMMIT
        assert index["entry_count"] == len(index["entries"]) == len(SNAPSHOT_PATHS)
        for entry in index["entries"]:
            p = ARCHIVE / entry["path"]
            assert p.is_file() and sha(p) == entry["sha256"], f"initial snapshot changed: {entry['path']}"
        expected = "\n".join(f"{entry['sha256']}  {entry['path']}" for entry in sorted(index["entries"], key=lambda x: x["path"])) + "\n"
        assert (ARCHIVE / "snapshot-files.sha256").read_text(encoding="utf-8") == expected, "snapshot checksum list changed"
        assert sha(SNAPSHOT / "observations/2026351.sha256") == ORIGINAL_MANIFEST_SHA256
        return index

    assert not ARCHIVE.exists(), "partial initial-release archive exists; inspect before continuing"
    SNAPSHOT.mkdir(parents=True)
    entries = []
    for rel in SNAPSHOT_PATHS:
        source = ROOT / rel
        assert source.is_file(), f"initial source missing: {rel}"
        target = SNAPSHOT / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        entries.append({"path": f"snapshot/{rel}", "sha256": sha(target), "bytes": target.stat().st_size})
    index = {
        "schema_version": "2026351-initial-release-snapshot-v1",
        "source_commit": ORIGINAL_COMMIT,
        "original_release_manifest": "snapshot/observations/2026351.sha256",
        "original_release_manifest_sha256": ORIGINAL_MANIFEST_SHA256,
        "entries": entries,
        "entry_count": len(entries),
    }
    writej(index_path, index)
    lines = [f"{entry['sha256']}  {entry['path']}" for entry in sorted(entries, key=lambda x: x["path"])]
    (ARCHIVE / "snapshot-files.sha256").write_text("\n".join(lines) + "\n", encoding="utf-8")
    readme = f'''# 2026351初次发布关键文件快照

- 原发布提交：`{ORIGINAL_COMMIT}`（`main`，2026351 v5.0候选）。
- 原发布清单文件SHA-256：`{ORIGINAL_MANIFEST_SHA256}`；完整原清单副本位于 `snapshot/observations/2026351.sha256`。
- 本快照保存初次发布的候选、页面、复盘、决策、入口、前端检查与预注册关键文件；逐项校验见 [`snapshot-index.json`](snapshot-index.json) 与 [`snapshot-files.sha256`](snapshot-files.sha256)。
- 这是351版本审计，不替代或改写 [`2026350原发布冻结快照`](../2026350-release-snapshot/README.md)。350冻结档案保持独立且不变。
'''
    (ARCHIVE / "README.md").write_text(readme, encoding="utf-8")
    # Verify the original published manifest itself was the expected file before editing any surfaces.
    frozen_manifest = SNAPSHOT / "observations/2026351.sha256"
    assert sha(frozen_manifest) == ORIGINAL_MANIFEST_SHA256
    return index


def make_prereforecast(candidate, evidence):
    return {
        "schema_version": "2026351-reforecast-review-v1",
        "record_type": "post-publication source reassessment",
        "review_context_date": evidence["review_context_date"],
        "review_timezone": evidence["review_timezone"],
        "publication_status": evidence["release_gate"]["status"],
        "publication_authorization": evidence["release_gate"]["authorization_basis"],
        "target_period": 2026351,
        "analysis_cutoff_period": 2026350,
        "is_original_preregistration": False,
        "is_official_draw_status_confirmation": False,
        "draw_status": evidence["project_target"]["status_of_2026351_draw"],
        "original_release_commit": ORIGINAL_COMMIT,
        "original_candidate_path": "observations/archive/2026351-initial-release/snapshot/observations/2026351-candidate.json",
        "original_candidate_sha256": sha(SNAPSHOT / "observations/2026351-candidate.json"),
        "source_review_path": "observations/2026351-reforecast-evidence.json",
        "source_report_path": "observations/2026351-reforecast.md",
        "original_pre_registration_path": "pre-registration/2026351.json",
        "selection_decision": evidence["decision"]["outcome"],
        "selection_unchanged": evidence["decision"]["selection_unchanged"],
        "reason": evidence["decision"]["reason"],
        "candidate": candidate["selection"],
        "caveat": "Nonofficial descriptive review only. The 2026350 screenshot timestamp (2026-12-16) is later than this review date (2026-10-13); preserve the archived record but do not publish it as a current verified result until chronology is reconciled. Do not treat local 2026351 as HKJC 26/133 or as proof that a draw is pending. Historical windows and forum material do not change independent draw odds.",
        "publication_blockers": evidence["release_gate"]["blockers"],
        "publication_caveats": evidence["release_gate"]["caveats"],
    }


def make_report(candidate, evidence, prereforecast):
    s = candidate["selection"]
    code = lambda xs: " ".join(f"{n:02d}" for n in xs)
    rows = []
    for item in evidence["sources"]:
        name = item["url"].replace("https://", "").replace("http://", "")
        rows.append(f"| [{name}]({item['url']}) | {item['observed']} | {item['use']} |")
    return f'''# 2026351候选：公开来源二次复核

> **结论：**二次复核后保留原v5.0候选，没有为了“看起来不同”而硬改生肖。公开页面未提供足以验证、且与项目期号可比的新证据。**开奖状态未能独立确认**：本页只记录项目序列下的条件候选，不宣称2026351仍待开奖，也不将其冒称为香港赛马会期号。
>
> **发布授权：已批准按本版带限制上线。**本次复核日期为{evidence['review_context_date']}（{evidence['review_timezone']}）；350用户截图标示时间`2026-12-16 21:32:32`，晚于复核日。香港公开搜索结果亦出现{', '.join(evidence['project_target']['timeline_check']['external_search_results_with_future_dates'])}等未来日期。用户已明确授权按本版上线；该授权不等于验证截图日期或开奖结果。日期仍只作为用户截图/动态网页所示信息，未被独立验证；页面不把它表述为当前已核实开奖结果。350原结算与冻结快照保持不变。

## 复核范围与期号边界

本项目沿用本地资料标记的2026350→2026351序列；350记录来自用户截图，未声称独立官方核验。香港赛马会官方页面使用`26/132`、`26/133`等香港期号，和本地编号不是一套；但本轮搜索结果给出的26/133日期为2026-12-17，晚于复核日，因此只用页面编号说明期号边界，不采信未来日程或开奖状态。第三方香港论坛、生肖统计亦使用各自期号。它们不能并入本地开奖底表，也不能拿来给351选肖。

与此相反，若干营销型或搜索摘要页面把“351”写成待开奖，也有页面把351当作已开出并附带事后命中说法；这些内容互相冲突，部分页面无法抓取、仅有摘要，或带有晚于复核日的日期。故不依据其断言开奖状态，不回填所谓开奖结果，不采信自报命中率。

## 公开来源核对

|来源|观察到的内容|处理|
|---|---|---|
{chr(10).join(rows)}

详细来源状态、检索/抓取限制与使用范围见[机器可读来源记录](2026351-reforecast-evidence.json)。所有论坛材料均按非权威、可能动态变更处理；“精准”“必中”等宣传语不构成准确率证据。

## 候选重审决定

原候选来自截至350的项目底表，多窗分析采用W35/W40/W45为主、W10/W20为短端、W60/W100/W250作背景，十二肖逐一复核且不合成分数。二次来源审查后，外部信息**没有增加选肖权重**：虽有一站给出“小肖”六肖组，但其它说法相互冲突、期号不一致，或只有不可核验的搜索摘要；没有可比且经独立核验的同一期证据足以改变名单。强行改名单会制造虚假的确定性。

因此，本次复核保留的候选内容仍为：

- **六肖：**{'、'.join(s['universe_zodiacs'])}；**Top：**{s['top_zodiac']}。
- **二肖：**{'＋'.join(s['pair_zodiacs'])}；**三肖：**{'＋'.join(s['triple_zodiacs'])}；共享A=`{s['A_zodiac']}`。
- **展示五肖：**{'、'.join(s['display_zodiacs'])}；**替补：**{'、'.join(s['reserve_zodiacs'])}。
- **展示21码：**`{code(s['display_codes_sorted'])}`；**六肖25码：**`{code(s['universe_codes_sorted'])}`。

这代表“重新审查后仍维持同一候选”，不是预测命中保证。共用A缺席仍会令二、三肖一起不完整；历史频率、论坛共识或遗漏值均不会改变独立开奖的公平概率。建议把它当作资料观察，不据此加码或追损。

## 审计记录

- 初次351发布提交：`{ORIGINAL_COMMIT}`；初次候选SHA-256：`{prereforecast['original_candidate_sha256']}`。
- 初次发布关键面快照：[快照说明](archive/2026351-initial-release/README.md)；初次完整预注册保留于[原始预注册](../pre-registration/2026351.json)，未覆盖。
- 本次机器可读复核记录：[二次复核JSON](../pre-registration/2026351-reforecast.json)；项目全部验证与350冻结快照核对见[独立验证报告](2026351-verify-report.json)。
- **状态限制：**本轮未找到与项目本地期号相匹配的独立官方结果接口，所以不能认证351开奖开放/关闭状态。香港赛马会期号不等于本项目的2026351。
- **时序限制：**复核日为{evidence['review_context_date']}，用户350截图标示时间为`2026-12-16 21:32:32`；该时间在未来。记录与冻结快照仅按原样保留，时间线尚未由独立来源澄清。
- **发布决定：**`{evidence['release_gate']['status']}`。依据用户明确授权发布；这不等于确认截图日期或开奖结果。保留日期/来源限制，不据此声称本地351仍待开奖或已经结算。
'''


def insert_once(text: str, marker: str, insertion: str, label: str) -> str:
    if insertion.strip() in text:
        return text
    assert text.count(marker) == 1, f"{label}: expected one insertion marker"
    return text.replace(marker, insertion + marker, 1)


def update_surfaces(candidate, evidence, prereforecast, report):
    # Add a visible source-status/reforecast card to the current 351 landing page.
    landing = OBS / "2026351-index.html"
    text = landing.read_text(encoding="utf-8")
    card = '''<section class="card"><h2>公开来源二次复核（用户授权发布）</h2><p><strong>复核结论：</strong>保留同一候选；查阅的论坛材料没有形成可核验、同一期号的一致预测，不采信自报命中率，也不因论坛摘要硬改名单。</p><p class="muted"><strong>期号边界：</strong>此处2026351是项目本地序列。香港赛马会使用26/133等期号，不能与本项目混为一谈。<strong>开奖状态未能独立确认。</strong>本轮不声称本地351仍待开奖或已结算。</p><p class="muted"><strong>日期/来源提示：</strong>复核日2026-10-13；350用户截图标示2026-12-16 21:32:32，属未来日期。用户授权按此版本上线；时间戳仅按截图原文保留，不代表独立核验或当前已确认开奖事实。</p><div class="links"><a href="2026351-reforecast.md">二次复核全文</a><a href="2026351-reforecast-evidence.json">来源与抓取限制</a><a href="../pre-registration/2026351-reforecast.json">复核决定记录</a><a href="archive/2026351-initial-release/README.md">初次351发布快照</a></div></section>'''
    heading = '<section class="card"><h2>公开来源二次复核'
    if heading in text:
        start = text.index(heading)
        end = text.index('</section>', start) + len('</section>')
        assert heading not in text[end:], "duplicate source review card"
        text = text[:start] + card + text[end:]
    else:
        text = insert_once(text, '<section class="card"><h2>350原候选结算</h2>', card, "351 landing source-review card")
    landing.write_text(text, encoding="utf-8")

    # Link the new review from the full original analysis, without rewriting its historical sections.
    analysis = OBS / "2026351-analysis.md"
    text = analysis.read_text(encoding="utf-8")
    old_notes = [
        '> **后续来源复核：**公开来源审查后保留原候选；项目期号状态未能独立确认。见[2026351二次复核](2026351-reforecast.md)与[来源记录](2026351-reforecast-evidence.json)。',
        '> **后续复核与发布门禁：**候选维持不变，351开奖状态未能独立确认；另发现350截图标示2026-12-16，晚于复核日2026-10-13。原始记录与快照保留，但时间线未澄清前暂停发布。见[2026351二次复核](2026351-reforecast.md)与[来源记录](2026351-reforecast-evidence.json)。',
    ]
    note = '> **后续复核与发布授权：**候选维持不变，351开奖状态未能独立确认。350截图标示2026-12-16，晚于复核日2026-10-13；用户允许不因时间差异阻止上线，但该授权不验证日期或开奖事实。见[2026351二次复核](2026351-reforecast.md)与[来源记录](2026351-reforecast-evidence.json)。'
    replaced = False
    for old_note in old_notes:
        if old_note in text:
            text = text.replace(old_note, note, 1)
            replaced = True
            break
    if not replaced and note not in text:
        text = insert_once(text, '## 数据与计数口径', note + '\n\n', "analysis source-review note")
    analysis.write_text(text, encoding="utf-8")

    # Landing index card: keep the existing exact candidate but make its revised status obvious.
    idx = OBS / "index.html"
    text = idx.read_text(encoding="utf-8")
    old_paragraphs = [
        '<p>走势图已录入用户截图所示2026350结果；当前为351 v5.0人工候选。350候选结算、失手复盘与冻结原档另列于下。</p>',
        '<p>走势图已录入用户截图所示2026350结果；当前为351 v5.0候选复核版。项目本地2026351与香港赛马会期号不同，开奖状态未能独立确认。350候选结算、失手复盘与冻结原档另列于下。</p>',
        '<p>走势图所载本地350记录按用户截图保留；351 v5.0二次复核为工作草稿，发布暂停。复核日2026-10-13早于截图标示的2026-12-16，时间线未核实。</p>',
    ]
    new_paragraph = '<p>走势图所载本地350记录按用户截图保留；351 v5.0二次复核版按用户指示发布，仍附日期/来源提示。复核日2026-10-13早于截图标示的2026-12-16，该时间未独立核验。</p>'
    for old_paragraph in old_paragraphs:
        text = text.replace(old_paragraph, new_paragraph, 1)
    old_headings = ['<h2>351人工候选（v5.0；非官方条件展示）</h2>', '<h2>351人工候选复核版（v5.0；非官方条件展示）</h2>', '<h2>351候选复核草稿（v5.0；发布暂停）</h2>']
    for old_heading in old_headings:
        text = text.replace(old_heading, '<h2>351候选二次复核版（v5.0；用户授权发布）</h2>', 1)
    old_extras = [
        '<p class="muted">二次公开来源复核未发现可比、可核验的新预测，故保留原名单；项目本地2026351与香港赛马会期号不同，开奖状态未能独立确认。<a href="2026351-reforecast.md">查看复核全文</a> · <a href="2026351-reforecast-evidence.json">来源记录</a> · <a href="archive/2026351-initial-release/README.md">初次发布快照</a></p>',
        '<p class="muted"><strong>发布暂停：</strong>复核日2026-10-13，350截图标示2026-12-16，时序尚未澄清；351开奖状态也未能独立确认。保留原记录，不把未来日期当作当前已验证结果。<a href="2026351-reforecast.md">复核全文</a> · <a href="2026351-reforecast-evidence.json">来源</a> · <a href="archive/2026351-initial-release/README.md">初次快照</a></p>',
    ]
    extra = '<p class="muted"><strong>用户授权发布（保留时序提示）：</strong>350截图标示2026-12-16，晚于复核日2026-10-13；时间戳未独立核验。351开奖状态仍未能独立确认。<a href="2026351-reforecast.md">复核全文</a> · <a href="2026351-reforecast-evidence.json">来源</a> · <a href="archive/2026351-initial-release/README.md">初次快照</a></p>'
    replaced_extra = False
    for old_extra in old_extras:
        if old_extra in text:
            text = text.replace(old_extra, extra, 1)
            replaced_extra = True
            break
    if not replaced_extra and extra not in text:
        text = insert_once(text, '<ul><li><a href="2026351-index.html">351说明页</a>', extra + '\n', "observation index review links")
    idx.write_text(text, encoding="utf-8")

    # Root README current summary; preserve all older period material below.
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8")
    for old_title in ['## 当前351条件候选（v5.0人工审阅；非官方观察）', '## 当前351候选复核版（v5.0人工审阅；非官方观察）', '## 351复核草稿（发布暂停；v5.0候选不变）']:
        text = text.replace(old_title, '## 351复核版（用户授权发布；时序提示未核实）', 1)
    old_line = '- [351说明页](observations/2026351-index.html) · [失败复盘与全12肖分析](observations/2026351-analysis.md) · [候选JSON](observations/2026351-candidate.json) · [PREV与十二肖裁决](observations/2026351-manual-decisions.json) · [预注册](pre-registration/2026351.json) · [SHA-256](observations/2026351.sha256)。'
    review_line = '- **二次复核：**保留原v5.0候选；外部预测权重为0，开奖状态未能独立确认。见[复核全文](observations/2026351-reforecast.md)、[来源记录](observations/2026351-reforecast-evidence.json)、[复核决定](pre-registration/2026351-reforecast.json)及[初次351快照](observations/archive/2026351-initial-release/README.md)。'
    time_line = '- **时序提示：**350截图标示2026-12-16，晚于复核日2026-10-13；用户授权按此版本上线，但日期与开奖结果仍未独立核实。'
    lines = text.splitlines()
    assert lines.count(old_line) == 1, "root README candidate link line missing or duplicated"
    position = lines.index(old_line)
    while position + 1 < len(lines) and lines[position + 1].startswith(('- **二次复核：**', '- **发布暂停：**', '- **时序提示：**')):
        del lines[position + 1]
    lines[position + 1:position + 1] = [review_line, time_line]
    readme.write_text('\n'.join(lines) + '\n', encoding="utf-8")

    # Observation archive README current summary.
    obsread = OBS / "README.md"
    text = obsread.read_text(encoding="utf-8")
    obs_lines = text.splitlines()
    for i, line in enumerate(obs_lines):
        if line.startswith(('## 351 v5.0人工候选', '## 351 v5.0候选复核版', '## 351 v5.0候选复核草稿')):
            obs_lines[i] = '## 351 v5.0候选复核版（用户授权发布；时序提示）'
            break
    text = '\n'.join(obs_lines) + '\n'
    marker = '- [说明页](2026351-index.html) · [失败复盘/全12肖分析](2026351-analysis.md) · [人工决定](2026351-manual-decisions.json) · [候选JSON](2026351-candidate.json) · [预注册](../pre-registration/2026351.json) · [SHA](2026351.sha256)。'
    review_line = '- [二次来源复核](2026351-reforecast.md) · [证据记录](2026351-reforecast-evidence.json) · [复核决定](../pre-registration/2026351-reforecast.json) · [初次发布快照](archive/2026351-initial-release/README.md)。外部预测权重为0；开奖状态未独立确认。'
    time_line = '- **时序提示：**复核日2026-10-13，350截图标示2026-12-16；用户授权带提示上线，但日期与开奖结果未独立核实。'
    lines = text.splitlines()
    assert lines.count(marker) == 1, "observation README candidate marker missing or duplicated"
    position = lines.index(marker)
    while position + 1 < len(lines) and lines[position + 1].startswith(('- [二次来源复核]', '- **发布暂停：**', '- **时序提示：**')):
        del lines[position + 1]
    lines[position + 1:position + 1] = [review_line, time_line]
    obsread.write_text('\n'.join(lines) + '\n', encoding="utf-8")

    # Keep the initial pre-registration untouched; replace the review bullets deterministically.
    preread = PRE / "README.md"
    text = preread.read_text(encoding="utf-8")
    marker = '- [候选记录](2026351.json) · [完整分析及350失败复盘](../observations/2026351-analysis.md) · [十二肖决定](../observations/2026351-manual-decisions.json) · [来源](../observations/2026351-source-note.json)。'
    review_line = '- [发布后的来源复核记录](2026351-reforecast.json) · [复核全文](../observations/2026351-reforecast.md) · [来源证据与限制](../observations/2026351-reforecast-evidence.json)。原始2026351预注册不覆盖。'
    gate_line = '- 用户授权带时序/来源提示上线；350截图日期2026-12-16晚于复核日2026-10-13，日期与开奖状态仍未独立核实。'
    lines = text.splitlines()
    assert lines.count(marker) == 1, "pre-registration README marker missing or duplicated"
    position = lines.index(marker)
    while position + 1 < len(lines) and lines[position + 1].startswith(('- [发布后的来源复核记录]', '- 当前发布门禁', '- 用户授权带时序/来源提示上线')):
        del lines[position + 1]
    lines[position + 1:position + 1] = [review_line, gate_line]
    preread.write_text('\n'.join(lines) + '\n', encoding="utf-8")


def main():
    original_index = freeze_initial_release()
    evidence_path = OBS / "2026351-reforecast-evidence.json"
    evidence = readj(evidence_path)
    original_candidate = readj(SNAPSHOT / "observations/2026351-candidate.json")
    live_candidate = readj(OBS / "2026351-candidate.json")
    assert original_candidate["selection"] == live_candidate["selection"], "candidate changed; review needs explicit new decision"
    assert original_candidate["selection"]["universe_zodiacs"] == ["馬", "龍", "狗", "鷄", "牛", "鼠"]
    assert original_candidate["selection"]["top_zodiac"] == "馬"
    assert sha(SNAPSHOT / "observations/2026351.sha256") == ORIGINAL_MANIFEST_SHA256
    frozen_prereg = SNAPSHOT / "pre-registration/2026351.json"
    live_prereg = PRE / "2026351.json"
    assert live_prereg.is_file() and live_prereg.read_bytes() == frozen_prereg.read_bytes(), "original 351 pre-registration changed"
    assert evidence["release_gate"]["publication_allowed"] is True
    assert evidence["release_gate"]["status"] == "APPROVED_FOR_DEPLOYMENT_WITH_TEMPORAL_CAVEAT"
    assert evidence["release_gate"]["authorization_basis"]
    prereforecast = make_prereforecast(original_candidate, evidence)
    prereforecast_path = PRE / "2026351-reforecast.json"
    writej(prereforecast_path, prereforecast)
    report = make_report(original_candidate, evidence, prereforecast)
    (OBS / "2026351-reforecast.md").write_text(report, encoding="utf-8")
    update_surfaces(original_candidate, evidence, prereforecast, report)
    print(json.dumps({
        "status": "PASS_2026351_REFORECAST_EVIDENCE_REVIEW",
        "publication_status": evidence["release_gate"]["status"],
        "publication_allowed": evidence["release_gate"]["publication_allowed"],
        "review_context_date": evidence["review_context_date"],
        "initial_release_snapshot_entries": original_index["entry_count"],
        "initial_release_commit": ORIGINAL_COMMIT,
        "initial_manifest_sha256": ORIGINAL_MANIFEST_SHA256,
        "target_period": 2026351,
        "draw_status": evidence["project_target"]["status_of_2026351_draw"],
        "selection_unchanged": True,
        "selection": prereforecast["candidate"],
        "report": "observations/2026351-reforecast.md",
        "source_evidence": "observations/2026351-reforecast-evidence.json",
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
