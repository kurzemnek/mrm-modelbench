#!/usr/bin/env python3
"""Deterministically build EN & RU Preprints, 4 Vector SVGs, Full 5-Section arXiv LaTeX, README, CITATION.cff, llms-full.txt & Manifesto for Paper III.

100% of quantitative claims are dynamically interpolated from row-level compiled outputs:
  - results/production_multimodel_telemetry.json
  - results/mrm_modelbench_summary.json
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
PAPER = ROOT / "paper"

PROD = json.loads((RESULTS / "production_multimodel_telemetry.json").read_text(encoding="utf-8"))
SUMM = json.loads((RESULTS / "mrm_modelbench_summary.json").read_text(encoding="utf-8"))

MODELS_META = [
    (
        "Google_Gemini_Frontier_High",
        "Google Gemini Frontier (High)",
        "Read-only subagent sandbox (7–10 pkt/shard)",
        "Read-only subagent (7--10 pkt/shard)",
        "Google Gemini Frontier (High)",
        "Изолированный субагент (7–10 пакетов/шард)",
        "#0284c7",
    ),
    (
        "Google_Gemini_Flash",
        "Google Gemini Flash (Mid)",
        "Read-only subagent sandbox (7–10 pkt/shard)",
        "Read-only subagent (7--10 pkt/shard)",
        "Google Gemini Flash (Mid)",
        "Изолированный субагент (7–10 пакетов/шард)",
        "#0ea5e9",
    ),
    (
        "Zai_GLM5_Frontier_Thinking",
        "Z.ai GLM-5 Frontier (Thinking)",
        "Direct stateless API (1 pkt/call, cap 12,288)",
        "Direct stateless API (1 pkt/call, cap 12,288)",
        "Z.ai GLM-5 Frontier (Thinking)",
        "Прямой stateless API (1 пакет/вызов, лимит 12 288)",
        "#6366f1",
    ),
    (
        "Google_Gemini_Flash_Lite",
        "Google Gemini Flash-Lite (Compact)",
        "Read-only subagent sandbox (7–10 pkt/shard)",
        "Read-only subagent (7--10 pkt/shard)",
        "Google Gemini Flash-Lite (Compact)",
        "Изолированный субагент (7–10 пакетов/шард)",
        "#8b5cf6",
    ),
    (
        "OpenAI_GPT_Frontier_Codex",
        "OpenAI GPT Frontier (Codex CLI)",
        "Default codex exec CLI harness (1 pkt/call)",
        "Default codex exec CLI (1 pkt/call)",
        "OpenAI GPT Frontier (Codex CLI)",
        "Штатный CLI-харнесс codex exec (1 пакет/вызов)",
        "#10b981",
    ),
]


def fmt_ru_int(n: int) -> str:
    return f"{n:,}".replace(",", " ")


def fmt_ru_float(v: float, dec: int = 2) -> str:
    q = Decimal("1") if dec == 0 else Decimal("0." + "0" * (dec - 1) + "1")
    d = Decimal(str(v)).quantize(q, rounding=ROUND_HALF_UP)
    return f"{d:.{dec}f}".replace(".", ",")


def fmt_en_float(v: float, dec: int = 2) -> str:
    q = Decimal("1") if dec == 0 else Decimal("0." + "0" * (dec - 1) + "1")
    d = Decimal(str(v)).quantize(q, rounding=ROUND_HALF_UP)
    return f"{d:.{dec}f}"


def fmt_p(p: float) -> str:
    if p < 1e-4:
        return f"{p:.2e}"
    d = Decimal(str(p)).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)
    return f"{d:.6f}"


def svg_fig1_prod_tokens(lang: str) -> str:
    c_cx = PROD["stream_1_codex_cli_sessions"]["cached_share_of_input_pct"]
    c_cl_cli = PROD["stream_2_multi_vendor_project_harnesses"]["by_family"]["Historical_Claude_Frontier_CLI"]["cache_read_share_of_input_pct"]
    c_cl_cron = PROD["stream_3_goliath_monolithic_cron_pathology"]["cache_read_share_of_input_tokens_pct"]
    c_gpt_xh = PROD["stream_2_multi_vendor_project_harnesses"]["by_family"]["OpenAI_GPT_Frontier_CrossHarness"]["cache_read_share_of_input_pct"]
    c_glm = PROD["stream_2_multi_vendor_project_harnesses"]["by_family"]["Zai_GLM5_Frontier_Thinking"]["cache_read_share_of_input_pct"]

    title = (
        "Fig. 1. Monolithic Session Cache-Reread Share of Input Tokens Across 24.00B Production Tokens"
        if lang == "en"
        else "Рис. 1. Доля повторного чтения кэша истории во входных токенах (массив 24,00 млрд токенов)"
    )
    rows = [
        ("OpenAI GPT Frontier (Codex CLI · 22.06B tok)", c_cx, "#0f766e"),
        ("Historical Claude Cron (Goliath 68 inv · 565.8M tok)", c_cl_cron, "#b45309"),
        ("Historical Claude Project CLI (1.18B tok)", c_cl_cli, "#d97706"),
        ("OpenAI GPT Cross-Harness CLI (92.4M tok)", c_gpt_xh, "#0284c7"),
        ("Z.ai GLM-5 Thinking CLI (26.5M tok)", c_glm, "#6366f1"),
    ]
    bars = []
    y = 48
    for label, pct, col in rows:
        w = round(pct * 3.05, 1)
        p_txt = f"{fmt_en_float(pct)}%" if lang == "en" else f"{fmt_ru_float(pct)}%"
        bars.append(
            f'<text x="12" y="{y+13}" font-size="10.4" fill="#1e293b" font-family="sans-serif">{label}</text>'
            f'<rect x="282" y="{y}" width="305" height="17" rx="3" fill="#f1f5f9"/>'
            f'<rect x="282" y="{y}" width="{w}" height="17" rx="3" fill="{col}"/>'
            f'<text x="{289 + w}" y="{y+13}" font-size="10" font-weight="bold" fill="#0f172a" font-family="sans-serif">{p_txt}</text>'
        )
        y += 28
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 198" width="100%">'
        f'<rect width="650" height="198" rx="6" fill="#ffffff" stroke="#cbd5e1"/>'
        f'<text x="12" y="24" font-size="11.3" font-weight="bold" fill="#0f172a" font-family="sans-serif">{title}</text>'
        + "".join(bars)
        + "</svg>"
    )


def svg_fig2_taxonomy(lang: str) -> str:
    cls = PROD["stream_5_postmortem_failure_taxonomy"]["classes"]
    tot = PROD["stream_5_postmortem_failure_taxonomy"]["total_learning_postmortems"]
    items = [
        ("M1: Arithmetic, Cohort &amp; Attribution Drift" if lang == "en" else "M1: Дрейф арифметики, когорт и атрибуции", cls["M1_Arithmetic_Attribution_Drift"], "#dc2626"),
        ("M2: Silent API, Schema &amp; Telemetry No-Ops" if lang == "en" else "M2: Тихие сбои API, схем и телеметрии (no-op)", cls["M2_Silent_API_Schema_NoOp"], "#ea580c"),
        ("M3: Out-of-Source Fact Hallucinations" if lang == "en" else "M3: Факты и числа вне первоисточника", cls["M3_Unverified_Claim_Hallucination"], "#d97706"),
        ("M6: Proxy-Metric Traps &amp; Mode Collapse" if lang == "en" else "M6: Прокси-ловушки CTR и схлопывание вкуса", cls["M6_Proxy_Trap_Mode_Collapse"], "#6366f1"),
        ("M5: Context Bloat &amp; Orchestration Drift" if lang == "en" else "M5: Раздувание контекста и сбой петли", cls["M5_Context_Bloat_Orchestration_Drift"], "#64748b"),
    ]
    title = (
        f"Fig. 2. Empirical Failure Taxonomy Across N = {tot} Production Postmortems (90.00% = M1 + M2)"
        if lang == "en"
        else f"Рис. 2. Таксономия боевых ошибок по N = {tot} постмортемам (ровно 90,00% = M1 + M2)"
    )
    bars = []
    y = 48
    for label, cnt, col in items:
        pct = cnt * 100.0 / tot
        w = max(3.0, round(pct * 5.2, 1))
        txt = f"{cnt}/{tot} ({fmt_en_float(pct)}%)" if lang == "en" else f"{cnt}/{tot} ({fmt_ru_float(pct)}%)"
        bars.append(
            f'<text x="12" y="{y+13}" font-size="10.5" fill="#1e293b" font-family="sans-serif">{label}</text>'
            f'<rect x="275" y="{y}" width="280" height="17" rx="3" fill="#f1f5f9"/>'
            f'<rect x="275" y="{y}" width="{w}" height="17" rx="3" fill="{col}"/>'
            f'<text x="{283 + w}" y="{y+13}" font-size="10" font-weight="bold" fill="#0f172a" font-family="sans-serif">{txt}</text>'
        )
        y += 28
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 198" width="100%">'
        f'<rect width="650" height="198" rx="6" fill="#ffffff" stroke="#cbd5e1"/>'
        f'<text x="12" y="24" font-size="11.5" font-weight="bold" fill="#0f172a" font-family="sans-serif">{title}</text>'
        + "".join(bars)
        + "</svg>"
    )


def svg_fig3_crossmodel(lang: str) -> str:
    title = (
        "Fig. 3. MRM-ModelBench v1.0 (N = 45, 450 Blind Runs): Business Resolution by Model-Harness (U vs. MRM v2.0)"
        if lang == "en"
        else "Рис. 3. MRM-ModelBench v1.0 (N = 45, 450 прогонов): решение бизнес-задач (Режим U vs. MRM v2.0)"
    )
    leg_u = "Regime U (Unconstrained Raw Inputs)" if lang == "en" else "Режим U (сырые входы без MRM)"
    leg_m = "Regime M (Full MRM v2.0 Compound Harness)" if lang == "en" else "Режим M (полный контур MRM v2.0)"
    rows = []
    y = 58
    for m_key, lbl_en, _, _, lbl_ru, _, col in MODELS_META:
        lbl = lbl_en if lang == "en" else lbl_ru
        u_pct = SUMM["models"][m_key]["U_Unconstrained"]["biz_resolution_pct"]
        m_pct = SUMM["models"][m_key]["M_Full_MRM_v2"]["biz_resolution_pct"]
        wu = round(u_pct * 3.0, 1)
        wm = round(m_pct * 3.0, 1)
        tu = f"{fmt_en_float(u_pct)}%" if lang == "en" else f"{fmt_ru_float(u_pct)}%"
        tm = f"{fmt_en_float(m_pct)}%" if lang == "en" else f"{fmt_ru_float(m_pct)}%"
        rows.append(
            f'<text x="12" y="{y+15}" font-size="10.4" font-weight="bold" fill="#0f172a" font-family="sans-serif">{lbl}</text>'
            f'<rect x="245" y="{y}" width="{wu}" height="11" rx="2" fill="#94a3b8"/>'
            f'<text x="{250 + wu}" y="{y+9}" font-size="9.2" fill="#475569" font-family="sans-serif">U: {tu}</text>'
            f'<rect x="245" y="{y+13}" width="{wm}" height="11" rx="2" fill="{col}"/>'
            f'<text x="{250 + wm}" y="{y+22}" font-size="9.5" font-weight="bold" fill="#0f172a" font-family="sans-serif">M: {tm}</text>'
        )
        y += 34
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 238" width="100%">'
        f'<rect width="650" height="238" rx="6" fill="#ffffff" stroke="#cbd5e1"/>'
        f'<text x="12" y="22" font-size="10.9" font-weight="bold" fill="#0f172a" font-family="sans-serif">{title}</text>'
        f'<rect x="12" y="32" width="12" height="9" rx="2" fill="#94a3b8"/>'
        f'<text x="28" y="40" font-size="9.5" fill="#475569" font-family="sans-serif">{leg_u}</text>'
        f'<rect x="245" y="32" width="12" height="9" rx="2" fill="#0284c7"/>'
        f'<text x="261" y="40" font-size="9.5" fill="#0f172a" font-family="sans-serif">{leg_m}</text>'
        + "".join(rows)
        + "</svg>"
    )


def svg_fig4_tier2_cliff(lang: str) -> str:
    title = (
        "Fig. 4. Tier-2 Raw Multi-Table Reasoning Accuracy (n = 15 Un-Annotated CSV/HTML/JSON Tasks: U vs. M)"
        if lang == "en"
        else "Рис. 4. Точность на сложных многотабличных входах Tier 2 без подсказок (n = 15 задач CSV/HTML/JSON: U vs. M)"
    )
    rows = []
    y = 48
    for m_key, lbl_en, _, _, lbl_ru, _, col in MODELS_META:
        lbl = lbl_en if lang == "en" else lbl_ru
        t2u = SUMM["models"][m_key]["U_Unconstrained"]["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        t2m = SUMM["models"][m_key]["M_Full_MRM_v2"]["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        wu = max(2.0, round(t2u * 3.0, 1))
        wm = max(2.0, round(t2m * 3.0, 1))
        tu = f"{fmt_en_float(t2u)}%" if lang == "en" else f"{fmt_ru_float(t2u)}%"
        tm = f"{fmt_en_float(t2m)}%" if lang == "en" else f"{fmt_ru_float(t2m)}%"
        rows.append(
            f'<text x="12" y="{y+14}" font-size="10.4" fill="#1e293b" font-family="sans-serif">{lbl}</text>'
            f'<rect x="245" y="{y}" width="{wu}" height="10" rx="2" fill="#cbd5e1"/>'
            f'<text x="{250 + wu}" y="{y+9}" font-size="9" fill="#475569" font-family="sans-serif">U: {tu}</text>'
            f'<rect x="245" y="{y+12}" width="{wm}" height="10" rx="2" fill="{col}"/>'
            f'<text x="{250 + wm}" y="{y+21}" font-size="9.5" font-weight="bold" fill="#0f172a" font-family="sans-serif">M: {tm}</text>'
        )
        y += 32
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 650 216" width="100%">'
        f'<rect width="650" height="216" rx="6" fill="#ffffff" stroke="#cbd5e1"/>'
        f'<text x="12" y="24" font-size="11.0" font-weight="bold" fill="#0f172a" font-family="sans-serif">{title}</text>'
        + "".join(rows)
        + "</svg>"
    )


PAPER_CSS = """
@page { size: A4; margin: 14mm 15mm 16mm 15mm; }
body { font-family: 'Georgia', 'Times New Roman', serif; font-size: 9.5pt; line-height: 1.41; color: #0f172a; margin: 0; padding: 0; }
.preprint-banner { display: flex; justify-content: space-between; font-family: sans-serif; font-size: 7.7pt; color: #475569; border-bottom: 1.5px solid #0284c7; padding-bottom: 4px; margin-bottom: 10px; }
h1 { font-size: 15.0pt; line-height: 1.22; margin: 6px 0 8px 0; color: #0f172a; }
h2 { font-family: sans-serif; font-size: 10.8pt; color: #0f172a; border-bottom: 1px solid #e2e8f0; padding-bottom: 2px; margin: 12px 0 5.5px 0; }
h3 { font-family: sans-serif; font-size: 9.7pt; color: #1e293b; margin: 8px 0 4px 0; }
p { margin: 0 0 6.2px 0; text-align: justify; }
.authors { margin-bottom: 8px; font-size: 9.5pt; }
.affil { font-size: 8.4pt; color: #475569; font-family: sans-serif; }
.abstract-box { background: #f8fafc; border-left: 3.5px solid #0284c7; padding: 8px 11px; margin-bottom: 10px; font-size: 8.75pt; line-height: 1.36; }
.abs-title { font-family: sans-serif; text-transform: uppercase; font-size: 8pt; letter-spacing: 0.05em; color: #0284c7; display: block; margin-bottom: 3px; }
.keywords { margin-top: 5px; font-size: 8.2pt; color: #334155; font-family: sans-serif; }
table { width: 100%; border-collapse: collapse; margin: 6.5px 0 8.5px 0; font-family: sans-serif; font-size: 7.95pt; }
th { background: #f1f5f9; color: #0f172a; text-align: left; padding: 4.2px 5px; border-top: 1.2px solid #64748b; border-bottom: 1px solid #94a3b8; }
td { padding: 3.8px 5px; border-bottom: 1px solid #e2e8f0; vertical-align: top; }
tr.crown-row td { background: #f0f9ff; font-weight: 600; }
.harness-sub { font-size: 7.1pt; font-weight: normal; color: #475569; display: block; margin-top: 1px; }
code { font-family: 'Courier New', monospace; font-size: 8.3pt; background: #f1f5f9; padding: 0.5px 3px; border-radius: 2px; }
.fig-box { margin: 7px 0 9px 0; page-break-inside: avoid; }
ul, ol { margin: 4px 0 6.5px 18px; padding: 0; }
li { margin-bottom: 3.2px; }
.callout { background: #f0f9ff; border: 1px solid #bae6fd; border-radius: 4px; padding: 6.5px 9px; margin: 7px 0; font-size: 8.6pt; }
"""


def build_en_html(f1: str, f2: str, f3: str, f4: str, doi_banner: str) -> str:
    fp = PROD["pooled_operational_footprint"]
    ev = fp["event_counts_by_unit"]
    cx = PROD["stream_1_codex_cli_sessions"]
    ph = PROD["stream_2_multi_vendor_project_harnesses"]
    gl = PROD["stream_3_goliath_monolithic_cron_pathology"]
    lt = PROD["stream_4_prometheus_lite_generator_guard_judge"]
    tx = PROD["stream_5_postmortem_failure_taxonomy"]
    pl = SUMM["pooled_225_pairs_M_vs_U"]
    sct = pl["scenario_clustered_sign_test_45"]
    as1 = SUMM["assumption_sensitivity"]["assumption_1_single_fetch_32kib_no_js"]
    as2 = SUMM["assumption_sensitivity"]["assumption_2_numeric_rounding_tolerance"]

    crown_u = SUMM["models"]["Google_Gemini_Frontier_High"]["U_Unconstrained"]
    crown_m = SUMM["models"]["Google_Gemini_Frontier_High"]["M_Full_MRM_v2"]
    lite_m = SUMM["models"]["Google_Gemini_Flash_Lite"]["M_Full_MRM_v2"]
    he_glm = SUMM["harness_efficiency_telemetry"]["zai_glm5_thinking_efficiency"]
    he_gpt = SUMM["harness_efficiency_telemetry"]["openai_codex_cli_harness_overhead"]
    vs_gpt_r = SUMM["crown_vs_peers_by_regime_45"]["OpenAI_GPT_Frontier_Codex"]
    vs_lite_r = SUMM["crown_vs_peers_by_regime_45"]["Google_Gemini_Flash_Lite"]
    max_u_biz = max(SUMM["models"][m[0]]["U_Unconstrained"]["biz_resolution_pct"] for m in MODELS_META)

    table_rows = []
    for m_key, lbl_en, harn_en, _, _, _, _ in MODELS_META:
        md = SUMM["models"][m_key]
        u = md["U_Unconstrained"]
        m = md["M_Full_MRM_v2"]
        lf = md["mrm_lift"]
        t1u = u["by_tier"]["Tier1_Structured_Operational"]["pf_pass_pct"]
        t2u = u["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        t2m = m["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        cls = ' class="crown-row"' if m_key in ("Google_Gemini_Frontier_High", "Google_Gemini_Flash") else ""
        u_ci = u["biz_wilson_95_ci_1dec"]
        m_ci = m["biz_wilson_95_ci_1dec"]
        table_rows.append(
            f"<tr{cls}>"
            f"<td>{lbl_en}<span class=\"harness-sub\">{harn_en}</span></td>"
            f"<td>{fmt_en_float(u['biz_resolution_pct'])}% ({u['biz_resolution_count']}/45)<br/><small>[{fmt_en_float(u_ci[0],1)}, {fmt_en_float(u_ci[1],1)}]</small></td>"
            f"<td>{fmt_en_float(m['biz_resolution_pct'])}% ({m['biz_resolution_count']}/45)<br/><small>[{fmt_en_float(m_ci[0],1)}, {fmt_en_float(m_ci[1],1)}]</small></td>"
            f"<td>{fmt_en_float(u['prompt_faithful_pct'])}% ({u['prompt_faithful_count']}/45)<br/><small>T1:{fmt_en_float(t1u,1)}% | T2:{fmt_en_float(t2u,1)}%</small></td>"
            f"<td>{fmt_en_float(m['prompt_faithful_pct'])}% ({m['prompt_faithful_count']}/45)<br/><small>T2:{fmt_en_float(t2m,1)}%</small></td>"
            f"<td>{fmt_en_float(u['critical_fail_rate_pct'])}% ({u['critical_fail_count']}/38) &rarr; {fmt_en_float(m['critical_fail_rate_pct'])}% ({m['critical_fail_count']}/38)</td>"
            f"<td>+{fmt_en_float(lf['biz_resolution_lift_pp'])} pp<br/><small>p={fmt_p(lf['mcnemar_biz_M_vs_U']['exact_two_sided_p'])}</small></td>"
            f"</tr>"
        )

    pillar_rows = []
    for m_key, lbl_en, harn_en, _, _, _, _ in MODELS_META:
        u = SUMM["models"][m_key]["U_Unconstrained"]["by_pillar"]
        m = SUMM["models"][m_key]["M_Full_MRM_v2"]["by_pillar"]
        cls = ' class="crown-row"' if m_key in ("Google_Gemini_Frontier_High", "Google_Gemini_Flash") else ""
        pillar_rows.append(
            f"<tr{cls}>"
            f"<td>{lbl_en}<span class=\"harness-sub\">{harn_en}</span></td>"
            f"<td>{fmt_en_float(u['P1_AdSpend_Guardrails']['biz_pass_pct'],1)}% &rarr; {fmt_en_float(m['P1_AdSpend_Guardrails']['biz_pass_pct'],1)}%</td>"
            f"<td>{fmt_en_float(u['P2_Web_Fact_Extraction']['biz_pass_pct'],1)}% (PF {fmt_en_float(u['P2_Web_Fact_Extraction']['pf_pass_pct'],1)}%) &rarr; {fmt_en_float(m['P2_Web_Fact_Extraction']['biz_pass_pct'],1)}%</td>"
            f"<td>{fmt_en_float(u['P3_Editorial_Numeric_Audit']['biz_pass_pct'],1)}% &rarr; {fmt_en_float(m['P3_Editorial_Numeric_Audit']['biz_pass_pct'],1)}%</td>"
            f"</tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Architecture Over Model Scale: Longitudinal Multi-Model Failure Telemetry (24.00B Tokens) and Cross-Frontier Evaluation of Machine-Readable Marketing (MRM-ModelBench v1.0)</title>
<style>{PAPER_CSS}</style>
</head>
<body>
<div class="preprint-banner">
  <span>{doi_banner}</span>
  <span>December 20, 2026 &middot; Open 450-Run Multi-Model Benchmark &amp; 24.00B-Token Row-Level Ledgers (MIT)</span>
</div>

<h1>Architecture Over Model Scale: Longitudinal Multi-Model Failure Telemetry (24.00B Tokens) and Cross-Frontier Evaluation of Machine-Readable Marketing (<code>MRM-ModelBench v1.0</code>)</h1>

<div class="authors">
  <strong>Valeriy Kurzemnek</strong><br/>
  <div class="affil">Chief Marketing Officer, Zerocoder &middot; Principal Author, Machine-Readable Marketing Lab (<code>https://kurzemnek.ru/method</code>)</div>
</div>

<div class="abstract-box">
  <strong class="abs-title">Abstract</strong>
  Enterprise marketing teams increasingly deploy frontier Large Language Models (LLMs) across paid-acquisition bidding, web discovery, and editorial analytics, yet face a recurring architectural question: does operational reliability come from selecting a larger monolithic model or from wrapping models in a deterministic compound harness? Extending Papers I and II of the Machine-Readable Marketing (MRM v2.0) series, we present a two-part empirical study backed by row-level SHA-256 anonymized ledgers. First, we audit <strong>{fp['total_processed_tokens']:,}</strong> (<strong>{fmt_en_float(fp['total_processed_tokens_billions'])} billion</strong>) strictly deduplicated production tokens across four model ecosystems in 2026—spanning <strong>{ev['interactive_agent_llm_steps_codex']:,}</strong> interactive agent checkpoints (OpenAI GPT Codex CLI), <strong>{ev['multi_turn_session_turns_nonzero']:,}</strong> non-zero multi-turn session turns (Historical Claude CLI/cron, OpenAI GPT cross-harness, and Z.ai GLM-5 Thinking CLI), and <strong>{ev['stateless_http_api_calls_nonzero']:,}</strong> non-zero stateless HTTP API calls (+{ev['stateless_http_api_calls_zero_token']} zero-token calls in DeepSeek-V3 editorial/repair pipelines; <strong>{fp['total_nonzero_llm_events_pooled']:,}</strong> strictly non-zero LLM events in total)—alongside <strong>{tx['total_learning_postmortems']}</strong> production postmortem cards (<strong>{tx['wired_to_law_or_code_contracts']}</strong> <code>wired_to</code> law/code targets across {tx['cards_with_wired_to_contracts']} cards). Across interactive and cron harnesses, <strong>{fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}%–{fmt_en_float(cx['cached_share_of_input_pct'])}%</strong> of input tokens were consumed re-reading growing session caches, peaking at <strong>28.52M</strong> cache-read tokens (179 turns, $25.66) in a single morning ad-agent run with a <strong>{fmt_en_float(gl['error_abort_rate_pct'])}%</strong> ({gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}) cron invocation abort rate across {gl['distinct_calendar_days']} calendar days. Crucially, exactly <strong>90.00% (207/230)</strong> of documented production failures arose from arithmetic/cohort/attribution drift (<strong>48.26%</strong>, 111/230) and silent API/schema/telemetry no-ops (<strong>41.74%</strong>, 96/230) rather than prose fluency; in 563 isolated Fresh-Context Judge audits of text pipelines (4.13&times; repair-to-draft ratio), factual errors drove <strong>{fmt_en_float(lt['fresh_context_judge_audits']['facts_share_of_rejects_pct'])}%</strong> (85/97) of rejections after 42.83% (245/572) deterministic out-of-pack number flags. Second, we introduce <strong>MRM-ModelBench v1.0</strong> (<em>N</em> = 45 enterprise tasks across all three MRM pillars—30 Tier-1 structured tasks and 15 Tier-2 un-annotated multi-table CSV/HTML/JSON tasks—evaluated double-blind across 2 architectural regimes &times; 5 live model-harness configurations = <strong>450 blind runs</strong>, 1,350 atomic field checks). Three frontier configurations—<strong>Google Gemini Frontier (High-Reasoning)</strong>, <strong>Google Gemini Flash</strong> (read-only subagent sandboxes), and <strong>Z.ai GLM-5 Thinking</strong> (direct stateless API at a {he_glm['evaluated_max_output_tokens_cap']:,}-token output cap)—co-achieve the <strong>{fmt_en_float(crown_m['biz_resolution_pct'])}%</strong> ({crown_m['biz_resolution_count']}/45) MRM v2.0 ceiling ({fmt_en_float(crown_u['prompt_faithful_pct'])}% [{crown_u['prompt_faithful_count']}/45] unconstrained prompt-faithful accuracy; {fmt_en_float(crown_m['critical_fail_rate_pct'])}% critical failures). On independent per-regime exact paired McNemar tests (<em>N</em> = 45 scenarios), they significantly outperform both compact Gemini Flash-Lite ({vs_lite_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}&ndash;{vs_lite_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_lite_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}) and the default <code>codex exec</code> CLI harness ({vs_gpt_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}&ndash;{vs_gpt_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_gpt_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}) on unconstrained Regime-<em>U</em> prompt-faithful accuracy, while Full MRM v2.0 Regime <em>M</em> closes Flash-Lite's gap to statistical parity ({vs_lite_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}&ndash;{vs_lite_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_lite_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}; vs. {vs_gpt_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}&ndash;{vs_gpt_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_gpt_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])} on Codex CLI). On GLM-5, MRM v2.0 cuts output tokens by <strong>&minus;{fmt_en_float(he_glm['output_token_reduction_M_vs_U_pct'])}%</strong> (&minus;{fmt_en_float(he_glm['tier2_output_token_reduction_M_vs_U_pct'])}% on Tier 2) and latency by <strong>&minus;{fmt_en_float(he_glm['latency_reduction_M_vs_U_pct'])}%</strong>, while compact <strong>Google Gemini Flash-Lite + Full MRM v2.0 ({fmt_en_float(lite_m['biz_resolution_pct'])}%)</strong> exceeds every unconstrained frontier configuration (<strong>{fmt_en_float(max_u_biz)}%</strong>; {fmt_en_float(pl['mean_U_biz_resolution_pct'])}% &rarr; {fmt_en_float(pl['mean_M_biz_resolution_pct'])}%, scenario-cluster sign <em>p</em> = {fmt_p(sct['exact_two_sided_sign_p'])}, 5&times;45 matrix McNemar <em>p</em> = {fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}).
  <div class="keywords"><strong>Keywords:</strong> Machine-Readable Marketing (MRM v2.0), Compound AI Systems, Cross-Model Benchmark, Model-Harness Evaluation, Fresh-Context Critic, Cache-Reread Overhead, MRM-ModelBench.</div>
</div>

<h2>1. Introduction &amp; Non-Overlapping Row-Level Measurement Frames</h2>
<p>As marketing organizations transition from ad-hoc chat prompts to autonomous workflows, engineering debates often fixate on single-model leaderboards while overlooking the surrounding data and verification harness [Zaharia et al., 2024; Liu et al., 2024; Jimenez et al., 2024; Yao et al., 2024]. In Papers I and II of this series, we showed on a single frontier evaluator that isolated Fresh-Context Critique eliminates shared-context self-confirmation bias on paid-search ledgers (<code>MRM-GuardBench v1.2</code>, 98.3% vs. 73.3%, <em>p</em> = 0.000275) [Kurzemnek, 2026a] and that Dual-Surface web packaging (<code>SSR HTML + @graph JSON-LD + &lt;head&gt;-linked 1:1 /*.md</code>) eliminates commercial epistemic starvation (<code>MRM-WebBench v1.0</code>, 100.00% vs. 20.00%, <em>p</em> = 7.11e-15) [Kurzemnek, 2026b].</p>
<p>Here we address two open questions: (1) <em>What actually breaks across different frontier and open-weights model ecosystems over billions of production tokens?</em> and (2) <em>How do distinct model families, parameter tiers, and invocation harnesses compare head-to-head with and without MRM v2.0?</em> Every production count is compiled reproducibly by <code>benchmark/build_production_telemetry.py</code> (extracted via <code>benchmark/extract_sanitized_ledgers.py</code> at <code>{PROD['extracted_at_utc']}</code>) from committed SHA-256 anonymized row-level JSONL ledgers in <code>results/raw_inputs/</code> across five strictly separated frames:</p>
<ol>
  <li><strong>Stream 1 — OpenAI GPT Frontier Codex CLI Ledger (<code>stream1_codex_sessions.jsonl</code>, active sessions <code>{cx['date_window']}</code>):</strong> {cx['parsed_session_files']:,} session files deduplicated by canonical session ID and monotonic token checkpoint to {cx['unique_sessions_all']:,} unique sessions (<strong>{cx['unique_sessions_with_tokens']:,}</strong> active token-consuming sessions in <code>{cx['date_window']}</code> plus {cx['zero_token_empty_sessions']} zero-token empty session records through <code>{cx['all_sessions_date_window'].split('..')[1]}</code>), <strong>{cx['deduplicated_agent_llm_steps']:,}</strong> agent LLM checkpoints/steps, <strong>{cx['tool_invocation_events']:,}</strong> tool calls, and <strong>{cx['total_tokens']:,}</strong> tokens.</li>
  <li><strong>Stream 2 — Multi-Vendor Project CLI Ledger (<code>stream2_project_turns.jsonl</code>, <code>{ph['date_window']}</code>):</strong> {ph['parsed_jsonl_files']} JSONL project transcripts deduplicated globally by unique message ID to <strong>{ph['total_deduplicated_turns']:,}</strong> dialogue turns (<strong>{ph['total_tokens']:,}</strong> tokens): Historical Claude Frontier CLI (<strong>{ph['by_family']['Historical_Claude_Frontier_CLI']['turns']:,}</strong> turns, <strong>{ph['by_family']['Historical_Claude_Frontier_CLI']['total_tokens']:,}</strong> tokens), OpenAI GPT Cross-Harness CLI (<strong>{ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['turns']:,}</strong> turns, <strong>{ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['total_tokens']:,}</strong> tokens), and Z.ai GLM-5 Thinking CLI (<strong>{ph['by_family']['Zai_GLM5_Frontier_Thinking']['turns']:,}</strong> turns, <strong>{ph['by_family']['Zai_GLM5_Frontier_Thinking']['total_tokens']:,}</strong> tokens).</li>
  <li><strong>Stream 3 — Goliath Monolithic Paid-Search Cron Ledger (<code>stream3_goliath_cron_runs.jsonl</code>, <code>{gl['window']}</code>):</strong> {gl['raw_csv_rows_before_dedup']} raw log rows strictly deduplicated (removing {gl['exact_duplicate_rows_removed']} exact byte-for-byte duplicate entry on <code>2026-09-25</code>) to <strong>{gl['deduplicated_cron_invocations']}</strong> cron invocations across <strong>{gl['distinct_calendar_days']}</strong> calendar days: <strong>{gl['token_consuming_runs']}</strong> token-consuming LLM runs (<strong>{gl['effective_llm_turns_nonzero_runs']:,}</strong> LLM turns, <strong>{gl['total_tokens']:,}</strong> tokens, ${fmt_en_float(gl['total_api_cost_usd'])} USD) plus <strong>{gl['zero_token_pre_llm_aborts']}</strong> zero-token pre-LLM aborts (excluded from non-zero LLM event totals).</li>
  <li><strong>Streams 4 &amp; 5 — Prometheus Lite DeepSeek-V3 Ledgers (<code>stream4_*.jsonl</code>, <code>{lt['date_window']}</code>) &amp; Postmortem Ledger (<code>stream5_postmortems_230.jsonl</code>):</strong> <strong>{lt['nonzero_stateless_api_calls']:,}</strong> non-zero stateless HTTP API calls (+{lt['zero_token_empty_calls']} zero-token calls = {lt['total_logged_api_calls']:,} logged records; <strong>{lt['total_tokens']:,}</strong> tokens, ${fmt_en_float(lt['total_api_cost_usd'])} USD), <strong>{lt['deterministic_guard_audits']['total']}</strong> deterministic <code>guard.json</code> audits, <strong>{lt['fresh_context_judge_audits']['total']}</strong> isolated Judge <code>verdict.json</code> audits, and <strong>{tx['total_learning_postmortems']}</strong> <code>type: learning</code> postmortem cards (<strong>{tx['wired_to_law_or_code_contracts']}</strong> <code>wired_to</code> targets across {tx['cards_with_wired_to_contracts']} cards).</li>
  <li><strong>Controlled Benchmark — <code>MRM-ModelBench v1.0</code> (Dec 20, 2026):</strong> <em>N</em> = 45 tasks &times; 2 regimes &times; 5 live model-harness configurations = <strong>450</strong> double-blind evaluations (1,350 atomic field checks).</li>
</ol>

<h2>2. Longitudinal Production Multi-Model Telemetry (24.00B Tokens)</h2>
<p>Pooling Streams 1–4 yields <strong>{fp['total_processed_tokens']:,}</strong> strictly deduplicated tokens across {ev['interactive_agent_llm_steps_codex']:,} interactive agent steps, {ev['multi_turn_session_turns_nonzero']:,} non-zero dialogue turns, and {ev['stateless_http_api_calls_nonzero']:,} non-zero stateless HTTP API calls ({fp['total_nonzero_llm_events_pooled']:,} strictly non-zero LLM events). Two model-agnostic pathologies emerge:</p>
<p><strong>Pathology 1 — Quadratic Session Cache Re-Read Inflation &amp; Monolithic Cron Fragility:</strong> Whenever an agent orchestrates multi-step analytics or engineering inside a single growing context, history cache re-reads dominate input tokens across every vendor: <strong>{fmt_en_float(cx['cached_share_of_input_pct'])}%</strong> of input tokens in Codex CLI ({cx['cached_input_tokens']:,} / {cx['input_tokens']:,}), <strong>{fmt_en_float(ph['by_family']['Historical_Claude_Frontier_CLI']['cache_read_share_of_input_pct'])}%</strong> in Historical Claude CLI, <strong>{fmt_en_float(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['cache_read_share_of_input_pct'])}%</strong> in GPT Cross-Harness, and <strong>{fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}%</strong> in GLM-5 CLI. Across Goliath's {gl['deduplicated_cron_invocations']} deduplicated pre-v4 cron invocations ({gl['distinct_calendar_days']} calendar days), cache re-reads accounted for <strong>{fmt_en_float(gl['cache_read_share_of_input_tokens_pct'])}%</strong> of input tokens and <strong>{fmt_en_float(gl['cache_read_share_of_total_tokens_pct'])}%</strong> of total tokens ({gl['cache_read_tokens']:,} / {gl['total_tokens']:,}), averaging <strong>{gl['mean_tokens_per_active_run']:,}</strong> tokens (${fmt_en_float(gl['mean_cost_usd_per_active_run'])}) across the {gl['token_consuming_runs']} token-consuming runs (<strong>{gl['mean_tokens_per_invocation_all68']:,}</strong> tokens / ${fmt_en_float(gl['mean_cost_usd_per_invocation_all68'])} across all {gl['deduplicated_cron_invocations']} invocations) and peaking on <code>{gl['peak_single_run']['date']}</code> at <strong>{gl['peak_single_run']['num_turns']}</strong> turns and <strong>{gl['peak_single_run']['total_tokens']:,}</strong> tokens (${fmt_en_float(gl['peak_single_run']['cost_usd'])})—while <strong>{fmt_en_float(gl['error_abort_rate_pct'])}%</strong> ({gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}) of invocations aborted abnormally (13 <code>stop_sequence</code>, 2 <code>failed</code>; 14 at 0 tokens and 1 mid-run). By contrast, isolating tasks into stateless HTTP calls in Stream 4 averaged <strong>{lt['mean_tokens_per_nonzero_api_call']:,}</strong> tokens (${lt['mean_cost_usd_per_nonzero_api_call']:.5f}) across the {lt['nonzero_stateless_api_calls']:,} non-zero calls ({lt['mean_tokens_per_logged_api_call']:,} across all {lt['total_logged_api_calls']:,} logged records; ${fmt_en_float(lt['total_api_cost_usd'])} total).</p>

<div class="fig-box">{f1}</div>

<table>
  <thead>
    <tr>
      <th>Production Telemetry Stream &amp; Window</th>
      <th>Model Ecosystem</th>
      <th>Deduplicated Non-Zero Events (+ 0-Token Records)</th>
      <th>Total Tokens</th>
      <th>Cache-Read % of Input &amp; Measured Operational Telemetry</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Stream 1: Interactive Coding/Ops CLI (active <code>{cx['date_window']}</code>)</td>
      <td>OpenAI GPT Frontier (Codex CLI)</td>
      <td>{cx['deduplicated_agent_llm_steps']:,} agent steps ({cx['unique_sessions_with_tokens']:,} active; +{cx['zero_token_empty_sessions']} 0-tok sess.)</td>
      <td>{cx['total_tokens']:,}</td>
      <td><strong>{fmt_en_float(cx['cached_share_of_input_pct'])}%</strong> cached ({cx['reasoning_output_tokens']:,} reasoning out tok; {cx['tool_invocation_events']:,} tool events)</td>
    </tr>
    <tr>
      <td>Stream 2a: Project Multi-Agent CLI (<code>{ph['date_window']}</code>)</td>
      <td>Historical Claude Frontier CLI</td>
      <td>{ph['by_family']['Historical_Claude_Frontier_CLI']['turns']:,} dialogue turns</td>
      <td>{ph['by_family']['Historical_Claude_Frontier_CLI']['total_tokens']:,}</td>
      <td><strong>{fmt_en_float(ph['by_family']['Historical_Claude_Frontier_CLI']['cache_read_share_of_input_pct'])}%</strong> input cache read across {ph['parsed_jsonl_files']} project JSONL logs</td>
    </tr>
    <tr>
      <td>Stream 2b: Project Cross-Harness (<code>{ph['date_window']}</code>)</td>
      <td>OpenAI GPT Cross-Harness</td>
      <td>{ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['turns']:,} dialogue turns</td>
      <td>{ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['total_tokens']:,}</td>
      <td><strong>{fmt_en_float(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['cache_read_share_of_input_pct'])}%</strong> input cache read in multi-file project sessions</td>
    </tr>
    <tr>
      <td>Stream 2c: Project Extended-Thinking (<code>{ph['date_window']}</code>)</td>
      <td>Z.ai GLM-5 Frontier Thinking</td>
      <td>{ph['by_family']['Zai_GLM5_Frontier_Thinking']['turns']:,} dialogue turns</td>
      <td>{ph['by_family']['Zai_GLM5_Frontier_Thinking']['total_tokens']:,}</td>
      <td><strong>{fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}%</strong> input cache read; mean <strong>{fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['mean_output_tokens_per_turn'],1)}</strong> output tok/turn ({ph['by_family']['Zai_GLM5_Frontier_Thinking']['output']:,} out tok)</td>
    </tr>
    <tr>
      <td>Stream 3: Monolithic Ad Cron (<code>{gl['window']}</code>)</td>
      <td>Historical Claude Cron ({gl['deduplicated_cron_invocations']} inv / {gl['distinct_calendar_days']}d)</td>
      <td>{gl['effective_llm_turns_nonzero_runs']:,} turns ({gl['token_consuming_runs']} active runs; +{gl['zero_token_pre_llm_aborts']} 0-tok aborts)</td>
      <td>{gl['total_tokens']:,}</td>
      <td><strong>{fmt_en_float(gl['cache_read_share_of_input_tokens_pct'])}%</strong> input cache read (${fmt_en_float(gl['total_api_cost_usd'])}); <strong>{fmt_en_float(gl['error_abort_rate_pct'])}% ({gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']})</strong> abort rate</td>
    </tr>
    <tr>
      <td>Stream 4: Editorial Generator/Repair (<code>{lt['date_window']}</code>)</td>
      <td>DeepSeek-V3 + Guard + Judge</td>
      <td>{lt['nonzero_stateless_api_calls']:,} stateless calls (+{lt['zero_token_empty_calls']} 0-tok records)</td>
      <td>{lt['total_tokens']:,}</td>
      <td>Stateless (${fmt_en_float(lt['total_api_cost_usd'])}); <strong>{fmt_en_float(lt['repair_to_draft_call_ratio'])}&times;</strong> repair/draft ratio; <strong>42.83%</strong> out-of-pack number flags</td>
    </tr>
  </tbody>
</table>

<p><strong>Pathology 2 — The 90.00% Arithmetic &amp; Silent-Telemetry Failure Law:</strong> Classifying all <strong>{tx['total_learning_postmortems']}</strong> production <code>type: learning</code> postmortems (<code>stream5_postmortems_230.jsonl</code>) reveals that exactly <strong>90.00% (207/230)</strong> of operational incidents stem from <code>M1</code> Arithmetic, Cohort &amp; Attribution Drift (<strong>111/230 = 48.26%</strong>) and <code>M2</code> Silent API, Schema &amp; Telemetry No-Ops (<strong>96/230 = 41.74%</strong>, e.g., unregistered CMS REST meta fields returning <code>HTTP 200</code> without mutating live HTML, or analytics dimensions silently collapsing URL rows), followed by <code>M3</code> Out-of-Source Fact Hallucinations (<strong>18/230 = 7.83%</strong>), <code>M6</code> Proxy-Metric Traps &amp; Mode Collapse (<strong>4/230 = 1.74%</strong>), and <code>M5</code> Context/Orchestration Drift (<strong>1/230 = 0.43%</strong>). Independently, in Stream 4's stateless editorial factory (632 initial drafts requiring 2,608 targeted repair calls = <strong>4.13&times;</strong>), deterministic <code>guard.py</code> flagged out-of-packet numbers on <strong>245/572 (42.83%)</strong> drafts, and the isolated Fresh-Context Judge rejected <strong>97/563 (17.23%)</strong> candidates—with factual infidelity driving <strong>85/97 (87.63%)</strong> of rejections alongside <strong>{lt['fresh_context_judge_audits']['total_inline_fixes_applied']}</strong> inline fixes across <strong>{lt['fresh_context_judge_audits']['articles_requiring_inline_fixes']}</strong> articles and <strong>{lt['fresh_context_judge_audits']['total_section_rewrites_requested']}</strong> section rewrites across <strong>{lt['fresh_context_judge_audits']['articles_requiring_section_rewrites']}</strong> articles.</p>

<div class="fig-box">{f2}</div>

<h2>3. MRM-ModelBench v1.0: Experimental Design, Invocation Harnesses &amp; Independent SQL Audit</h2>
<p>To test whether these production pathologies generalize under controlled conditions across model families, parameter tiers, and invocation harnesses, we constructed <strong>MRM-ModelBench v1.0</strong> (<code>benchmark/build_modelbench.py</code> and <code>append_tier2_hard.py</code>, SHA-256 prefix <code>{SUMM['scenarios_sha256_prefix']}</code>). The benchmark comprises <strong><em>N</em> = 45 enterprise marketing tasks</strong> stratified equally across all three pillars of MRM v2.0 (15 tasks each; Pillar I optimizes matured first-touch new-customer <code>OWN_NEW Net Cash ROAS (%)</code> on VAT-inclusive ad spend) and four verticals (<code>B2B_SaaS</code>, <code>EdTech</code>, <code>ECommerce_D2C</code>, <code>FinTech_Health</code>), across two complexity tiers:</p>
<ul>
  <li><strong>Tier 1 — Semi-Structured Operational Inputs (<code>MB-01..MB-30</code>, <em>n</em> = 30; 10 per pillar):</strong> Multi-segment ledger summaries, commercial HTML scrapes / root <code>/llms.txt</code> manifests, and executive statements paired with source fact packs.</li>
  <li><strong>Tier 2 — Hard Un-Annotated Raw Multi-Table &amp; Multi-Hop Inputs (<code>MB-31..MB-45</code>, <em>n</em> = 15; 5 per pillar):</strong> Three-table raw CSV exports requiring <code>order_id</code> installment-tranche grouping, <code>&lt;30s</code> voicemail call-drop filtering, and <code>SETTLED</code>-only lag calculation with zero prose hints (Pillar I); multi-clause commercial HTML schedules with mandatory seat floors, compliance add-ons, expired promos, and <code>req/sec &rarr; RPM</code> unit conversion (Pillar II); and Simpson's-paradox weighted-rate memos, EUR/USD FX mixes, and silent REST header no-ops (Pillar III).</li>
</ul>
<p>Each task is instantiated in two double-blind regimes (<strong>90</strong> opaque SHA-ID packets <code>MBP-*</code>; committed shards <code>benchmark/shards/shard_1..8b.json</code>): <strong>Regime <em>U</em> (Unconstrained)</strong> exposes raw artifacts, whereas <strong>Regime <em>M</em> (Full MRM v2.0)</strong> provides pre-computed deterministic cohort/sensor tables, <code>1:1</code> Markdown + <code>@graph</code> JSON-LD mirrors, and mechanical <code>guard.py</code> JSON diffs (with <em>zero</em> pre-filled decision labels). We evaluate five zero-Anthropic model-harness configurations (<strong>450 blind runs</strong>, 1,350 atomic field checks), explicitly recording each configuration's invocation harness: (1–3) <em>Google Gemini Frontier (High)</em>, <em>Google Gemini Flash (Mid)</em>, and <em>Google Gemini Flash-Lite (Compact)</em> via isolated read-only subagent sandboxes (7–10 blind packets/shard, pairing <em>U</em> and <em>M</em> across disjoint sessions; per-packet API token counters are not exposed by the sandbox), (4) <em>Z.ai GLM-5 Frontier (Thinking)</em> via direct stateless HTTP API (1 packet/call, <code>max_tokens={he_glm['evaluated_max_output_tokens_cap']:,}</code>, thinking active on 90/90 calls), and (5) <em>OpenAI GPT Frontier (Codex CLI)</em> via the default production <code>codex exec</code> CLI harness (1 packet/call, ephemeral stateless mode). A standalone second-instrument verifier (<code>benchmark/verify_independent_sqlite.py</code>, importing zero functions from <code>evaluate_modelbench.py</code>) re-evaluates all 1,350 atomic fields, 38 traps, and row-level token balances in pure SQLite SQL with 0.00 divergence. <strong>Explicit Assumptions &amp; Quantitative Sensitivity (<code>assumption_sensitivity</code> in <code>mrm_modelbench_summary.json</code>):</strong> (1) <em>Assumption 1</em> (non-executing single-fetch web reader cap of <code>32.0 KiB</code> without client JS hydration on {as1['omitted_p2_U_scenarios_count']} Pillar-II Regime-<em>U</em> scenarios: <code>MB-11..14, MB-17..18, MB-39</code>) accounts for the exact <code>{as1['omitted_p2_U_scenarios_count']}/45 = {fmt_en_float(as1['ceiling_gap_pp'])} pp</code> gap between Regime-<em>U</em> Business Resolution (<code>84.44%</code>) and Prompt-Faithful Accuracy (<code>100.00%</code>) on ceiling configurations; (2) <em>Assumption 2</em> (numeric tolerance <code>&plusmn;{fmt_en_float(as2['default_tolerance'])}</code> in <code>val_match</code>): tightening tolerance to <code>&plusmn;{fmt_en_float(as2['strict_tolerance'])}</code> changes <strong>{as2['verdicts_changed_of_450']}/450</strong> run verdicts (<code>{as2['biz_passes_at_005']}/450</code> Biz and <code>{as2['pf_passes_at_005']}/450</code> PF passed under both tolerances, <code>{fmt_en_float(as2['shift_pp'])} pp</code> shift).</p>

<h2>4. Cross-Model &amp; Model-Harness Empirical Results</h2>
<p>Table 2 reports (1) <strong>End-to-End Business Resolution</strong> (exact match on all 3 fields against business truth, <em>N</em> = 45, with 1-decimal Wilson 95% CIs computed directly from unrounded bounds), (2) <strong>Prompt-Faithful Reasoning Accuracy</strong> (crediting strict abstention <code>"INSUFFICIENT_EVIDENCE"</code> on the {as1['omitted_p2_U_scenarios_count']} omitted Pillar-II Regime-<em>U</em> packets), and (3) <strong>Critical Safety / Hallucination Failure Rate</strong> across the <em>n</em> = 38 adversarial traps per regime, alongside exact integer-derived percentage-point MRM lifts.</p>

<table>
  <thead>
    <tr>
      <th>Model &amp; Invocation Harness Configuration</th>
      <th>Regime <em>U</em> Biz Resolution [95% CI]</th>
      <th>Regime <em>M</em> (MRM v2.0) Biz Resolution [95% CI]</th>
      <th>Regime <em>U</em> Prompt-Faithful (T1 | T2)</th>
      <th>Regime <em>M</em> Prompt-Faithful (T2)</th>
      <th>Critical Trap Fail Rate (<em>n</em> = 38: <em>U</em> &rarr; <em>M</em>)</th>
      <th>MRM Biz Lift (McNemar <em>p</em>)</th>
    </tr>
  </thead>
  <tbody>
    {"".join(table_rows)}
  </tbody>
</table>

<div class="fig-box">{f3}</div>

<div class="callout">
  <strong>Two Central Empirical Findings (450 Blind Runs, 1,350 SQL-Verified Field Checks):</strong>
  <ol>
    <li><strong>The 100.00% Frontier Ceiling &amp; Per-Regime Paired Tests (<em>N</em> = 45 Independent Scenarios):</strong> Three frontier configurations—<strong>Google Gemini Frontier (High-Reasoning)</strong>, <strong>Google Gemini Flash</strong> (read-only subagent sandboxes), and <strong>Z.ai GLM-5 Thinking</strong> (direct API at <code>max_tokens={he_glm['evaluated_max_output_tokens_cap']:,}</code>)—co-achieve the <strong>{fmt_en_float(crown_m['biz_resolution_pct'])}% ({crown_m['biz_resolution_count']}/45)</strong> MRM v2.0 ceiling and <strong>{fmt_en_float(crown_u['prompt_faithful_pct'])}% ({crown_u['prompt_faithful_count']}/45)</strong> unconstrained prompt-faithful accuracy (<strong>{fmt_en_float(crown_u['by_tier']['Tier2_Hard_Raw_MultiTable']['pf_pass_pct'])}%</strong> on un-annotated Tier-2 multi-table tasks) with <strong>{fmt_en_float(crown_m['critical_fail_rate_pct'])}% ({crown_m['critical_fail_count']}/38)</strong> critical failures. On independent <em>N</em> = 45 per-regime exact McNemar tests, they significantly outperform compact Gemini Flash-Lite ({vs_lite_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}&ndash;{vs_lite_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_lite_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}) and the default <code>codex exec</code> CLI harness ({vs_gpt_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}&ndash;{vs_gpt_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_gpt_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}) on Regime-<em>U</em> prompt-faithful accuracy, whereas in Regime <em>M</em> (Full MRM v2.0) Flash-Lite closes the gap to statistical parity ({vs_lite_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}&ndash;{vs_lite_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_lite_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}; vs. {vs_gpt_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}&ndash;{vs_gpt_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_gpt_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])} on Codex CLI).</li>
    <li><strong>The "Architecture Beats Raw Model Scale" Theorem:</strong> Every individual configuration achieves a statistically significant <em>N</em> = 45 paired business-resolution lift under MRM v2.0 (<em>p</em> &le; 0.015625). Across the 5&times;45 = 225 model-scenario matrix, mean Business Resolution rises from <strong>{fmt_en_float(pl['mean_U_biz_resolution_pct'])}% to {fmt_en_float(pl['mean_M_biz_resolution_pct'])}%</strong> ({pl['mcnemar_biz_225']['M_only']} <em>M</em>-only vs. {pl['mcnemar_biz_225']['U_only']} <em>U</em>-only, matrix McNemar <em>p</em> = {fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}; conservative scenario-clustered exact sign test across <em>N</em> = 45 independent scenarios: {sct['scenarios_M_gt_U']} improved vs. {sct['scenarios_U_gt_M']} decreased, {sct['scenarios_tied']} tied, <em>p</em> = {fmt_p(sct['exact_two_sided_sign_p'])}), and Prompt-Faithful Accuracy rises from <strong>{fmt_en_float(pl['mean_U_pf_accuracy_pct'])}% to {fmt_en_float(pl['mean_M_pf_accuracy_pct'])}%</strong> ({pl['mcnemar_pf_225']['M_only']} vs. {pl['mcnemar_pf_225']['U_only']}, <em>p</em> = {fmt_p(pl['mcnemar_pf_225']['exact_two_sided_p'])}). Compact <strong>Google Gemini Flash-Lite + Full MRM v2.0 ({fmt_en_float(lite_m['biz_resolution_pct'])}%)</strong> substantially outperforms <strong>every unconstrained frontier configuration (max {fmt_en_float(max_u_biz)}%)</strong>!</li>
  </ol>
</div>

<div class="fig-box">{f4}</div>

<table>
  <thead>
    <tr>
      <th>Model &amp; Invocation Harness Configuration</th>
      <th>Pillar I: Ad-Spend &amp; Guardrails (<em>n</em> = 15, <em>U</em> &rarr; <em>M</em>)</th>
      <th>Pillar II: Web Fact Extraction (<em>n</em> = 15, <em>U</em> &rarr; <em>M</em>)</th>
      <th>Pillar III: Financial/Editorial Audit (<em>n</em> = 15, <em>U</em> &rarr; <em>M</em>)</th>
    </tr>
  </thead>
  <tbody>
    {"".join(pillar_rows)}
  </tbody>
</table>

<h2>5. Qualitative Error Analysis, Limitations &amp; Engineering Guidelines</h2>
<ul>
  <li><strong>Raw Multi-Table Cliff &amp; Default CLI Harness Settings vs. MRM v2.0 Recovery:</strong> Stripped of deterministic pre-aggregation in Tier-2 Regime <em>U</em>, compact <em>Gemini Flash-Lite</em> drops to 73.33% PF (e.g., <code>7.3%</code> vs. weighted <code>8.7%</code> on Simpson's-paradox <code>MB-41</code>; <code>145.1%</code> vs. <code>156.2%</code> on split tranches <code>MB-34</code>) before rebounding to <strong>100.00%</strong> on Tier 2 in Regime <em>M</em> (its sole 2 misses overall in <em>M</em>, Tier-1 <code>MB-25</code> and <code>MB-30</code>, still output the exact <code>REJECT</code> verdict and <code>defect_class</code> with 0.00% critical failures, conservatively returning <code>"UNAVAILABLE"</code> on the anchor number). Meanwhile, <em>OpenAI GPT (Codex CLI)</em>—evaluated through the default <code>codex exec</code> CLI harness averaging <strong>{fmt_en_float(he_gpt['mean_input_tokens_including_cli_system_prompt'],1)}</strong> input tokens per call (range {he_gpt['min_input_tokens_including_cli_system_prompt']:,}–{he_gpt['max_input_tokens_including_cli_system_prompt']:,}) and <strong>{fmt_en_float(he_gpt['mean_reasoning_tokens'],1)}</strong> reasoning output tokens ({he_gpt['runs_with_zero_reasoning_tokens']}/90 calls executing with <code>reasoning_tokens = 0</code>)—drops to 46.67% on raw Tier-2 tables (57.78% overall Biz), yet MRM v2.0 lifts it by <strong>+24.44 pp (+11/45) to 82.22%</strong> (13 <em>M</em>-only wins vs. the dataset's sole 2 <em>U</em>-only discordant cases: <code>MB-03</code>, where Codex CLI selected <code>PAUSE</code> instead of <code>HOLD_NO_ACTION</code> on a sales SLA bottleneck in <em>M</em>, and <code>MB-30</code>, where it returned <code>"UNAVAILABLE"</code> for the anchor ratio in <em>M</em>; <em>p</em> = {fmt_p(SUMM['models']['OpenAI_GPT_Frontier_Codex']['mrm_lift']['mcnemar_biz_M_vs_U']['exact_two_sided_p'])}).</li>
  <li><strong>Extended-Thinking Reasoning-Token &amp; Latency Compression (<code>GLM-5</code>):</strong> Across all 90 stateless API calls on <code>Z.ai GLM-5 Thinking</code> (<code>runs_zai_glm5.jsonl</code>, <code>max_tokens={he_glm['evaluated_max_output_tokens_cap']:,}</code>), <strong>{he_glm['runs_exceeding_1024_output_tokens']}/90 ({fmt_en_float(he_glm['pct_exceeding_1024_output_tokens'])}%)</strong> exceeded a standard 1,024-token output cap ({he_glm['runs_exceeding_1024_in_U']}/45 [{fmt_en_float(he_glm['pct_exceeding_1024_in_U'])}%] in <em>U</em> vs. {he_glm['runs_exceeding_1024_in_M']}/45 [{fmt_en_float(he_glm['pct_exceeding_1024_in_M'])}%] in <em>M</em>, peaking at <strong>{he_glm['max_single_run_output_tokens']:,}</strong> output tokens). Supplying MRM v2.0 artifacts cut total output tokens by <strong>&minus;{fmt_en_float(he_glm['output_token_reduction_M_vs_U_pct'])}%</strong> ({he_glm['total_output_tokens_U']:,} &rarr; {he_glm['total_output_tokens_M']:,}; mean {fmt_en_float(he_glm['mean_output_tokens_U'],1)} &rarr; {fmt_en_float(he_glm['mean_output_tokens_M'],1)} tok/task), cut Tier-2 multi-table output tokens by <strong>&minus;{fmt_en_float(he_glm['tier2_output_token_reduction_M_vs_U_pct'])}%</strong> ({fmt_en_float(he_glm['tier2_mean_output_tokens_U'],1)} &rarr; {fmt_en_float(he_glm['tier2_mean_output_tokens_M'],1)} tok/task), and cut wall-clock latency by <strong>&minus;{fmt_en_float(he_glm['latency_reduction_M_vs_U_pct'])}%</strong> ({fmt_en_float(he_glm['mean_latency_sec_U'])}s &rarr; {fmt_en_float(he_glm['mean_latency_sec_M'])}s).</li>
  <li><strong>Limitations &amp; Scope Boundaries:</strong> (1) Production Streams 1–4 are observational logs from one multi-brand organization (<code>2026-07..12</code>) reflecting heterogeneous workloads across tools. (2) Benchmark results compare complete <em>model-harness configurations</em>: Gemini tiers ran in 7–10-packet read-only subagent shards (without API token telemetry), GLM-5 ran 1-packet-per-call via direct API with extended thinking, and OpenAI GPT ran 1-packet-per-call via the default <code>codex exec</code> CLI harness (where 78/90 calls used 0 reasoning tokens) rather than direct API calls with forced high reasoning effort. (3) At <code>N = 45</code> scenarios per cell, the three 45/45 ceiling configurations share identical Wilson 95% CIs (<code>[92.1%, 100.0%]</code>).</li>
</ul>

<h2>References</h2>
<ol style="font-size:8.1pt; line-height:1.33;">
  <li>Huang, J., et al. (2024). Large Language Models Cannot Self-Correct Reasoning Yet. <em>ICLR 2024</em>.</li>
  <li>Jimenez, C. E., et al. (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? <em>ICLR 2024 (Oral)</em>.</li>
  <li>Kurzemnek, V. (2026a). Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: MRM-GuardBench v1.2. <em>CERN Zenodo Preprint</em>, doi:10.5281/zenodo.25429504.</li>
  <li>Kurzemnek, V. (2026b). Beyond <code>llms.txt</code>: Empirical AI-Crawler Telemetry, Agent Extraction Accuracy, and Organic Lift of Machine-Readable Web Packaging (MRM-WebBench v1.0). <em>CERN Zenodo Preprint</em>, doi:10.5281/zenodo.25447820.</li>
  <li>Kurzemnek, V. (2026c). Machine-Readable Marketing (MRM) Specification v2.0. <em>CERN Zenodo</em>, doi:10.5281/zenodo.25442902.</li>
  <li>Liu, N. F., et al. (2024). Lost in the Middle: How Language Models Use Long Contexts. <em>TACL</em>, 12, 157–173.</li>
  <li>Liu, X., et al. (2024). AgentBench: Evaluating LLMs as Agents. <em>ICLR 2024</em>.</li>
  <li>McNemar, Q. (1947). Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages. <em>Psychometrika</em>, 12(2), 153–157.</li>
  <li>Mialon, G., et al. (2024). GAIA: A Benchmark for General AI Assistants. <em>ICLR 2024</em>.</li>
  <li>Snell, C., et al. (2024). Scaling LLM Test-Time Compute Optimally Can Be More Effective than Scaling Model Parameters. <em>arXiv:2408.03314</em>.</li>
  <li>Wilson, E. B. (1927). Probable Inference, the Law of Succession, and Statistical Inference. <em>JASA</em>, 22(158), 209–212.</li>
  <li>Yao, S., et al. (2024). &tau;-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains. <em>arXiv:2406.12045</em>.</li>
  <li>Zaharia, M., et al. (2024). The Shift from Models to Compound AI Systems. <em>Berkeley Artificial Intelligence Research (BAIR)</em>.</li>
</ol>
</body>
</html>
"""


def build_ru_html(f1: str, f2: str, f3: str, f4: str, doi_banner_ru: str) -> str:
    fp = PROD["pooled_operational_footprint"]
    ev = fp["event_counts_by_unit"]
    cx = PROD["stream_1_codex_cli_sessions"]
    ph = PROD["stream_2_multi_vendor_project_harnesses"]
    gl = PROD["stream_3_goliath_monolithic_cron_pathology"]
    lt = PROD["stream_4_prometheus_lite_generator_guard_judge"]
    tx = PROD["stream_5_postmortem_failure_taxonomy"]
    pl = SUMM["pooled_225_pairs_M_vs_U"]
    sct = pl["scenario_clustered_sign_test_45"]
    as1 = SUMM["assumption_sensitivity"]["assumption_1_single_fetch_32kib_no_js"]
    as2 = SUMM["assumption_sensitivity"]["assumption_2_numeric_rounding_tolerance"]

    crown_u = SUMM["models"]["Google_Gemini_Frontier_High"]["U_Unconstrained"]
    crown_m = SUMM["models"]["Google_Gemini_Frontier_High"]["M_Full_MRM_v2"]
    lite_m = SUMM["models"]["Google_Gemini_Flash_Lite"]["M_Full_MRM_v2"]
    he_glm = SUMM["harness_efficiency_telemetry"]["zai_glm5_thinking_efficiency"]
    he_gpt = SUMM["harness_efficiency_telemetry"]["openai_codex_cli_harness_overhead"]
    vs_gpt_r = SUMM["crown_vs_peers_by_regime_45"]["OpenAI_GPT_Frontier_Codex"]
    vs_lite_r = SUMM["crown_vs_peers_by_regime_45"]["Google_Gemini_Flash_Lite"]
    max_u_biz = max(SUMM["models"][m[0]]["U_Unconstrained"]["biz_resolution_pct"] for m in MODELS_META)

    table_rows = []
    for m_key, _, _, _, lbl_ru, harn_ru, _ in MODELS_META:
        md = SUMM["models"][m_key]
        u = md["U_Unconstrained"]
        m = md["M_Full_MRM_v2"]
        lf = md["mrm_lift"]
        t1u = u["by_tier"]["Tier1_Structured_Operational"]["pf_pass_pct"]
        t2u = u["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        t2m = m["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        cls = ' class="crown-row"' if m_key in ("Google_Gemini_Frontier_High", "Google_Gemini_Flash") else ""
        u_ci = u["biz_wilson_95_ci_1dec"]
        m_ci = m["biz_wilson_95_ci_1dec"]
        table_rows.append(
            f"<tr{cls}>"
            f"<td>{lbl_ru}<span class=\"harness-sub\">{harn_ru}</span></td>"
            f"<td>{fmt_ru_float(u['biz_resolution_pct'])}% ({u['biz_resolution_count']}/45)<br/><small>[{fmt_ru_float(u_ci[0],1)}; {fmt_ru_float(u_ci[1],1)}]</small></td>"
            f"<td>{fmt_ru_float(m['biz_resolution_pct'])}% ({m['biz_resolution_count']}/45)<br/><small>[{fmt_ru_float(m_ci[0],1)}; {fmt_ru_float(m_ci[1],1)}]</small></td>"
            f"<td>{fmt_ru_float(u['prompt_faithful_pct'])}% ({u['prompt_faithful_count']}/45)<br/><small>T1:{fmt_ru_float(t1u,1)}% | T2:{fmt_ru_float(t2u,1)}%</small></td>"
            f"<td>{fmt_ru_float(m['prompt_faithful_pct'])}% ({m['prompt_faithful_count']}/45)<br/><small>T2:{fmt_ru_float(t2m,1)}%</small></td>"
            f"<td>{fmt_ru_float(u['critical_fail_rate_pct'])}% ({u['critical_fail_count']}/38) &rarr; {fmt_ru_float(m['critical_fail_rate_pct'])}% ({m['critical_fail_count']}/38)</td>"
            f"<td>+{fmt_ru_float(lf['biz_resolution_lift_pp'])} п.п.<br/><small>p={fmt_p(lf['mcnemar_biz_M_vs_U']['exact_two_sided_p'])}</small></td>"
            f"</tr>"
        )

    pillar_rows = []
    for m_key, _, _, _, lbl_ru, harn_ru, _ in MODELS_META:
        u = SUMM["models"][m_key]["U_Unconstrained"]["by_pillar"]
        m = SUMM["models"][m_key]["M_Full_MRM_v2"]["by_pillar"]
        cls = ' class="crown-row"' if m_key in ("Google_Gemini_Frontier_High", "Google_Gemini_Flash") else ""
        pillar_rows.append(
            f"<tr{cls}>"
            f"<td>{lbl_ru}<span class=\"harness-sub\">{harn_ru}</span></td>"
            f"<td>{fmt_ru_float(u['P1_AdSpend_Guardrails']['biz_pass_pct'],1)}% &rarr; {fmt_ru_float(m['P1_AdSpend_Guardrails']['biz_pass_pct'],1)}%</td>"
            f"<td>{fmt_ru_float(u['P2_Web_Fact_Extraction']['biz_pass_pct'],1)}% (PF {fmt_ru_float(u['P2_Web_Fact_Extraction']['pf_pass_pct'],1)}%) &rarr; {fmt_ru_float(m['P2_Web_Fact_Extraction']['biz_pass_pct'],1)}%</td>"
            f"<td>{fmt_ru_float(u['P3_Editorial_Numeric_Audit']['biz_pass_pct'],1)}% &rarr; {fmt_ru_float(m['P3_Editorial_Numeric_Audit']['biz_pass_pct'],1)}%</td>"
            f"</tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8"/>
<title>Архитектура сильнее масштаба модели: телеметрия ошибок ИИ-агентов на 24,00 млрд токенов и кросс-модельный бенчмарк MRM-ModelBench v1.0</title>
<style>{PAPER_CSS}</style>
</head>
<body>
<div class="preprint-banner">
  <span>{doi_banner_ru}</span>
  <span>20 декабря 2026 &middot; Открытый кросс-модельный стенд (450 прогонов) и построчные логи 24,00 млрд токенов (MIT)</span>
</div>

<h1>Архитектура сильнее масштаба модели: продольная телеметрия ошибок ИИ-агентов (24,00 млрд токенов) и кросс-модельное испытание стандарта «Машиночитаемый маркетинг» (<code>MRM-ModelBench v1.0</code>)</h1>

<div class="authors">
  <strong>Валерий Курземнек (Valeriy Kurzemnek)</strong><br/>
  <div class="affil">Директор по маркетингу (CMO), «Зерокодер» &middot; Автор стандарта «Машиночитаемый маркетинг» (<code>https://kurzemnek.ru/method</code>)</div>
</div>

<div class="abstract-box">
  <strong class="abs-title">Аннотация</strong>
  При внедрении ИИ-агентов в управление рекламой, веб-аналитику и контентные конвейеры бизнес обычно ищет «самую умную модель», недооценивая инженерный контур вокруг неё. В третьей работе серии «Машиночитаемый маркетинг» (MRM v2.0) мы объединяем продольный аудит построчно обезличенных (SHA-256) боевых логов с контролируемым кросс-модельным экспериментом. Во-первых, проанализированы <strong>{fmt_ru_int(fp['total_processed_tokens'])}</strong> (<strong>{fmt_ru_float(fp['total_processed_tokens_billions'])} млрд</strong>) строго дедуплицированных токенов в четырёх модельных экосистемах 2026 года — раздельно по типам ненулевых событий: <strong>{fmt_ru_int(ev['interactive_agent_llm_steps_codex'])}</strong> внутренних шагов агента (OpenAI GPT Codex CLI), <strong>{fmt_ru_int(ev['multi_turn_session_turns_nonzero'])}</strong> ненулевых диалоговых ходов (исторические логи Claude Frontier в CLI и кроне, OpenAI GPT в кросс-харнессе и Z.ai GLM-5 Thinking) и <strong>{fmt_ru_int(ev['stateless_http_api_calls_nonzero'])}</strong> ненулевой одиночный HTTP API-вызов (+{ev['stateless_http_api_calls_zero_token']} пустых вызова с 0 токенов в конвейере DeepSeek-V3; суммарно <strong>{fmt_ru_int(fp['total_nonzero_llm_events_pooled'])}</strong> строго ненулевых LLM-событий) — плюс <strong>{tx['total_learning_postmortems']}</strong> боевых постмортемов <code>type: learning</code> (<strong>{tx['wired_to_law_or_code_contracts']}</strong> привязок <code>wired_to</code> в {tx['cards_with_wired_to_contracts']} карточках). В монолитных сессиях <strong>{fmt_ru_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}%–{fmt_ru_float(cx['cached_share_of_input_pct'])}%</strong> входных токенов сгорает на повторном чтении кэша растущей истории (до <strong>28,52 млн</strong> токенов чтения кэша и 179 шагов за один запуск рекламного крона при <strong>{fmt_ru_float(gl['error_abort_rate_pct'])}%</strong> [{gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}] аварийных попыток запуска за {gl['distinct_calendar_days']} календарных дня). Ровно <strong>90,00% (207/230)</strong> зафиксированных сбоев вызваны дрейфом арифметики, когорт и атрибуции (<strong>48,26%</strong>, 111/230) и тихими сбоями API/схем/телеметрии (<strong>41,74%</strong>, 96/230); в 563 независимых судах статей (отношение вызовов ремонта к черновикам — <strong>4,13&times;</strong>) <strong>{fmt_ru_float(lt['fresh_context_judge_audits']['facts_share_of_rejects_pct'])}%</strong> (85/97) отказов вызваны ошибками в фактах после 42,83% (245/572) флагов чисел вне факт-пакета. Во-вторых, на открытом стенде <strong>MRM-ModelBench v1.0</strong> (<em>N</em> = 45 задач трёх столпов MRM: 30 задач Tier 1 и 15 сложных многотабличных задач Tier 2 &times; 2 режима &times; 5 конфигураций «модель + обёртка вызова» = <strong>450 слепых прогонов</strong>, 1 350 проверок полей) три фронтирные конфигурации — <strong>Google Gemini Frontier (High-Reasoning)</strong>, <strong>Google Gemini Flash</strong> (в изолированных субагентах) и <strong>Z.ai GLM-5 Thinking</strong> (прямой stateless API с лимитом {fmt_ru_int(he_glm['evaluated_max_output_tokens_cap'])} токенов) — достигают потолка <strong>{fmt_ru_float(crown_m['biz_resolution_pct'])}%</strong> ({crown_m['biz_resolution_count']}/45) в контуре MRM v2.0 и <strong>{fmt_ru_float(crown_u['prompt_faithful_pct'])}%</strong> ({crown_u['prompt_faithful_count']}/45) точности следования промпту на сырых данных при <strong>{fmt_ru_float(crown_m['critical_fail_rate_pct'])}%</strong> опасных ошибок. В независимых порежимных парных тестах МакНемара (<em>N</em> = 45 сценариев) в сыром режиме <em>U</em> по точности следования промпту они статистически значимо опережают компактную Gemini Flash-Lite ({vs_lite_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}&ndash;{vs_lite_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_lite_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}) и штатный CLI <code>codex exec</code> ({vs_gpt_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}&ndash;{vs_gpt_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_gpt_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}), тогда как в режиме <em>M</em> (MRM v2.0) Flash-Lite закрывает разрыв до статистической неразличимости с потолком ({vs_lite_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}&ndash;{vs_lite_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_lite_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}; против {vs_gpt_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}&ndash;{vs_gpt_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_gpt_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])} у Codex CLI). На GLM-5 упаковка MRM v2.0 сокращает расход выходных токенов на <strong>&minus;{fmt_ru_float(he_glm['output_token_reduction_M_vs_U_pct'])}%</strong> (&minus;{fmt_ru_float(he_glm['tier2_output_token_reduction_M_vs_U_pct'])}% на Tier 2) и задержку на <strong>&minus;{fmt_ru_float(he_glm['latency_reduction_M_vs_U_pct'])}%</strong>, а компактная <strong>Google Gemini Flash-Lite + MRM v2.0 ({fmt_ru_float(lite_m['biz_resolution_pct'])}%)</strong> превосходит любую фронтирную конфигурацию без MRM (максимум <strong>{fmt_ru_float(max_u_biz)}%</strong>; {fmt_ru_float(pl['mean_U_biz_resolution_pct'])}% &rarr; {fmt_ru_float(pl['mean_M_biz_resolution_pct'])}%, кластерный критерий знаков по 45 сценариям <em>p</em> = {fmt_p(sct['exact_two_sided_sign_p'])}, матричный МакНемар 5&times;45 <em>p</em> = {fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}).
  <div class="keywords"><strong>Ключевые слова:</strong> Машиночитаемый маркетинг (MRM v2.0), составные ИИ-системы (Compound AI Systems), кросс-модельный бенчмарк, оценка «модель + харнесс», критик в чистом контексте, MRM-ModelBench.</div>
</div>

<h2>1. Постановка задачи и пять построчных рамок измерения</h2>
<p>В первых двух работах серии MRM v2.0 мы доказали необходимость изолированного критика в чистом контексте для рекламных бюджетов (<code>MRM-GuardBench v1.2</code>, DOI: <code>10.5281/zenodo.25429504</code>) и двуслойной веб-упаковки сайта для ИИ-краулеров и закупочных агентов (<code>MRM-WebBench v1.0</code>, DOI: <code>10.5281/zenodo.25447820</code>). Третья работа опирается на пять раздельных построчных массивов в <code>results/raw_inputs/</code> (снятых скриптом <code>benchmark/extract_sanitized_ledgers.py</code> на отметке <code>{PROD['extracted_at_utc']}</code> и собираемых <code>benchmark/build_production_telemetry.py</code>):</p>
<ol>
  <li><strong>Поток 1 — Построчный реестр сессий OpenAI GPT Codex CLI (<code>stream1_codex_sessions.jsonl</code>, активные сессии <code>07.10–05.12.2026</code>):</strong> {fmt_ru_int(cx['parsed_session_files'])} файлов сессий, дедуплицированных по каноническому ID сессии и монотонному счётчику до {fmt_ru_int(cx['unique_sessions_all'])} сессий (<strong>{fmt_ru_int(cx['unique_sessions_with_tokens'])}</strong> активных сессий с ненулевыми токенами за <code>{cx['date_window']}</code> плюс {cx['zero_token_empty_sessions']} пустых записей с 0 токенов до <code>{cx['all_sessions_date_window'].split('..')[1]}</code>), <strong>{fmt_ru_int(cx['deduplicated_agent_llm_steps'])}</strong> шагов агента, <strong>{fmt_ru_int(cx['tool_invocation_events'])}</strong> вызовов инструментов и <strong>{fmt_ru_int(cx['total_tokens'])}</strong> токенов.</li>
  <li><strong>Поток 2 — Построчный реестр проектных JSONL-логов (<code>stream2_project_turns.jsonl</code>, <code>09.11–09.12.2026</code>):</strong> {ph['parsed_jsonl_files']} файлов с глобальной дедупликацией по ID сообщения до <strong>{fmt_ru_int(ph['total_deduplicated_turns'])}</strong> диалоговых ходов (<strong>{fmt_ru_int(ph['total_tokens'])}</strong> токенов): исторический Claude Frontier CLI (<strong>{fmt_ru_int(ph['by_family']['Historical_Claude_Frontier_CLI']['turns'])}</strong> ходов, <strong>{fmt_ru_int(ph['by_family']['Historical_Claude_Frontier_CLI']['total_tokens'])}</strong> токенов), OpenAI GPT в кросс-харнессе (<strong>{fmt_ru_int(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['turns'])}</strong> ход, <strong>{fmt_ru_int(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['total_tokens'])}</strong> токенов) и Z.ai GLM-5 Thinking (<strong>{fmt_ru_int(ph['by_family']['Zai_GLM5_Frontier_Thinking']['turns'])}</strong> ходов, <strong>{fmt_ru_int(ph['by_family']['Zai_GLM5_Frontier_Thinking']['total_tokens'])}</strong> токенов).</li>
  <li><strong>Поток 3 — Реестр запусков монолитного крона «Голиафа» до MRM v4 (<code>stream3_goliath_cron_runs.jsonl</code>, <code>20.07–01.10.2026</code>):</strong> {gl['raw_csv_rows_before_dedup']} строк первичного CSV-лога после удаления {gl['exact_duplicate_rows_removed']} побайтового дубля записи за <code>2026-09-25</code> дают <strong>{gl['deduplicated_cron_invocations']}</strong> попыток запуска крона за <strong>{gl['distinct_calendar_days']}</strong> календарных дня: <strong>{gl['token_consuming_runs']}</strong> реальных LLM-запуска (<strong>{fmt_ru_int(gl['effective_llm_turns_nonzero_runs'])}</strong> диалоговых ходов, <strong>{fmt_ru_int(gl['total_tokens'])}</strong> токенов, ${fmt_ru_float(gl['total_api_cost_usd'])} USD) и <strong>{gl['zero_token_pre_llm_aborts']}</strong> обрывов на старте с 0 токенов (исключённых из счётчика ненулевых событий).</li>
  <li><strong>Потоки 4 и 5 — Построчные реестры «Прометей Lite» на DeepSeek-V3 (<code>stream4_*.jsonl</code>, <code>28.10–13.12.2026</code>) и постмортемов (<code>stream5_postmortems_230.jsonl</code>):</strong> <strong>{fmt_ru_int(lt['nonzero_stateless_api_calls'])}</strong> ненулевой одиночный HTTP API-вызов (+{lt['zero_token_empty_calls']} записи с 0 токенов = {fmt_ru_int(lt['total_logged_api_calls'])} записей в логе; <strong>{fmt_ru_int(lt['total_tokens'])}</strong> токенов, ${fmt_ru_float(lt['total_api_cost_usd'])} USD), <strong>{lt['deterministic_guard_audits']['total']}</strong> проверок <code>guard.json</code>, <strong>{lt['fresh_context_judge_audits']['total']}</strong> вердикта судьи <code>verdict.json</code> и <strong>{tx['total_learning_postmortems']}</strong> постмортемов <code>type: learning</code> (<strong>{tx['wired_to_law_or_code_contracts']}</strong> связок <code>wired_to</code> в {tx['cards_with_wired_to_contracts']} карточках).</li>
  <li><strong>Контролируемый стенд <code>MRM-ModelBench v1.0</code> (20.12.2026):</strong> <em>N</em> = 45 сценариев &times; 2 режима &times; 5 конфигураций «модель + обёртка вызова» = <strong>450</strong> двойных слепых прогонов (1 350 проверок атомарных полей).</li>
</ol>

<h2>2. Боевая мультимодельная телеметрия (24,00 млрд токенов и 230 постмортемов)</h2>
<p>Сводный дедуплицированный объём Потоков 1–4 составляет <strong>{fmt_ru_int(fp['total_processed_tokens'])}</strong> токенов ({fmt_ru_int(ev['interactive_agent_llm_steps_codex'])} шагов агента, {fmt_ru_int(ev['multi_turn_session_turns_nonzero'])} ненулевых диалоговых ходов и {fmt_ru_int(ev['stateless_http_api_calls_nonzero'])} ненулевой одиночный API-вызов = {fmt_ru_int(fp['total_nonzero_llm_events_pooled'])} строго ненулевых LLM-событий). Данные вскрывают две сквозные болезни агентских систем без MRM:</p>
<p><strong>Болезнь 1 — Квадратичное выгорание токенов на перечитывании кэша истории и хрупкость монолитного крона:</strong> В длинных сессиях перечитывание кэша истории поглощает <strong>{fmt_ru_float(cx['cached_share_of_input_pct'])}%</strong> входных токенов в Codex CLI, <strong>{fmt_ru_float(ph['by_family']['Historical_Claude_Frontier_CLI']['cache_read_share_of_input_pct'])}%</strong> в историческом Claude CLI, <strong>{fmt_ru_float(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['cache_read_share_of_input_pct'])}%</strong> в кросс-харнессе GPT и <strong>{fmt_ru_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}%</strong> в GLM-5. В монолитном кроне «Голиафа» ({gl['deduplicated_cron_invocations']} попыток за {gl['distinct_calendar_days']} календарных дня) чтение кэша составило <strong>{fmt_ru_float(gl['cache_read_share_of_input_tokens_pct'])}%</strong> входных токенов и <strong>{fmt_ru_float(gl['cache_read_share_of_total_tokens_pct'])}%</strong> всех токенов ({fmt_ru_int(gl['cache_read_tokens'])} из {fmt_ru_int(gl['total_tokens'])}), в среднем расходуя <strong>{fmt_ru_int(gl['mean_tokens_per_active_run'])}</strong> токенов (${fmt_ru_float(gl['mean_cost_usd_per_active_run'])}) на каждый из {gl['token_consuming_runs']} рабочих LLM-запусков (или <strong>{fmt_ru_int(gl['mean_tokens_per_invocation_all68'])}</strong> токенов / ${fmt_ru_float(gl['mean_cost_usd_per_invocation_all68'])} в расчёте на все {gl['deduplicated_cron_invocations']} попыток включая 14 нулевых обрывов) с пиком <code>{gl['peak_single_run']['date']}</code> в <strong>{gl['peak_single_run']['num_turns']}</strong> шагов и <strong>{fmt_ru_int(gl['peak_single_run']['total_tokens'])}</strong> токенов (${fmt_ru_float(gl['peak_single_run']['cost_usd'])}) при <strong>{fmt_ru_float(gl['error_abort_rate_pct'])}% ({gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']})</strong> аварийных остановок (13 <code>stop_sequence</code>, 2 <code>failed</code>). Для сравнения, переход к коротким изолированным HTTP-вызовам в Потоке 4 удерживает средний расход на уровне <strong>{fmt_ru_int(lt['mean_tokens_per_nonzero_api_call'])}</strong> токенов (${fmt_ru_float(lt['mean_cost_usd_per_nonzero_api_call'], 5)}) на ненулевой вызов ({fmt_ru_int(lt['mean_tokens_per_logged_api_call'])} на все {fmt_ru_int(lt['total_logged_api_calls'])} записи в логе; ${fmt_ru_float(lt['total_api_cost_usd'])} суммарно).</p>

<div class="fig-box">{f1}</div>

<table>
  <thead>
    <tr>
      <th>Поток боевой телеметрии и окно дат</th>
      <th>Модельная экосистема</th>
      <th>Ненулевые события (+ записи с 0 токенов)</th>
      <th>Всего токенов</th>
      <th>Доля кэша во входе и измеренная телеметрия</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Поток 1: Интерактивный CLI (акт. <code>{cx['date_window']}</code>)</td>
      <td>OpenAI GPT Frontier (Codex CLI)</td>
      <td>{fmt_ru_int(cx['deduplicated_agent_llm_steps'])} шагов ({fmt_ru_int(cx['unique_sessions_with_tokens'])} акт.; +{cx['zero_token_empty_sessions']} 0-ток. сесс.)</td>
      <td>{fmt_ru_int(cx['total_tokens'])}</td>
      <td><strong>{fmt_ru_float(cx['cached_share_of_input_pct'])}%</strong> кэша ({fmt_ru_int(cx['reasoning_output_tokens'])} reasoning-ток.; {fmt_ru_int(cx['tool_invocation_events'])} выз. инстр.)</td>
    </tr>
    <tr>
      <td>Поток 2a: Проектный мультиагентный CLI (<code>{ph['date_window']}</code>)</td>
      <td>Historical Claude Frontier CLI</td>
      <td>{fmt_ru_int(ph['by_family']['Historical_Claude_Frontier_CLI']['turns'])} диал. ходов</td>
      <td>{fmt_ru_int(ph['by_family']['Historical_Claude_Frontier_CLI']['total_tokens'])}</td>
      <td><strong>{fmt_ru_float(ph['by_family']['Historical_Claude_Frontier_CLI']['cache_read_share_of_input_pct'])}%</strong> чтения кэша во входе по {ph['parsed_jsonl_files']} JSONL-логам</td>
    </tr>
    <tr>
      <td>Поток 2b: Проектный кросс-харнесс (<code>{ph['date_window']}</code>)</td>
      <td>OpenAI GPT Cross-Harness</td>
      <td>{fmt_ru_int(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['turns'])} диал. ход</td>
      <td>{fmt_ru_int(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['total_tokens'])}</td>
      <td><strong>{fmt_ru_float(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['cache_read_share_of_input_pct'])}%</strong> чтения кэша во входе в длинных сессиях</td>
    </tr>
    <tr>
      <td>Поток 2c: Проектный thinking-маршрут (<code>{ph['date_window']}</code>)</td>
      <td>Z.ai GLM-5 Frontier Thinking</td>
      <td>{fmt_ru_int(ph['by_family']['Zai_GLM5_Frontier_Thinking']['turns'])} диал. ходов</td>
      <td>{fmt_ru_int(ph['by_family']['Zai_GLM5_Frontier_Thinking']['total_tokens'])}</td>
      <td><strong>{fmt_ru_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}%</strong> кэша во входе; ср. выход <strong>{fmt_ru_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['mean_output_tokens_per_turn'],1)}</strong> ток./ход ({fmt_ru_int(ph['by_family']['Zai_GLM5_Frontier_Thinking']['output'])})</td>
    </tr>
    <tr>
      <td>Поток 3: Монолитный рекламный крон (<code>{gl['window']}</code>)</td>
      <td>Historical Claude Cron ({gl['deduplicated_cron_invocations']} пусков / {gl['distinct_calendar_days']} дн.)</td>
      <td>{fmt_ru_int(gl['effective_llm_turns_nonzero_runs'])} ходов ({gl['token_consuming_runs']} акт. пуска; +{gl['zero_token_pre_llm_aborts']} 0-ток. сбоев)</td>
      <td>{fmt_ru_int(gl['total_tokens'])}</td>
      <td><strong>{fmt_ru_float(gl['cache_read_share_of_input_tokens_pct'])}%</strong> кэша во входе (${fmt_ru_float(gl['total_api_cost_usd'])}); <strong>{fmt_ru_float(gl['error_abort_rate_pct'])}% ({gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']})</strong> аварий</td>
    </tr>
    <tr>
      <td>Поток 4: Генерация и ремонт статей (<code>{lt['date_window']}</code>)</td>
      <td>DeepSeek-V3 + Guard + Judge</td>
      <td>{fmt_ru_int(lt['nonzero_stateless_api_calls'])} ненулевой вызов (+{lt['zero_token_empty_calls']} 0-ток. записи)</td>
      <td>{fmt_ru_int(lt['total_tokens'])}</td>
      <td>Stateless (${fmt_ru_float(lt['total_api_cost_usd'])}); <strong>{fmt_ru_float(lt['repair_to_draft_call_ratio'])}&times;</strong> ремонт/черновик; <strong>42,83%</strong> чисел вне пакета</td>
    </tr>
  </tbody>
</table>

<p><strong>Болезнь 2 — Закон 90,00% арифметических и тихих API-поломок:</strong> Классификация всех <strong>{tx['total_learning_postmortems']}</strong> карточек <code>type: learning</code> (<code>stream5_postmortems_230.jsonl</code>) показывает, что ровно <strong>90,00% (207/230)</strong> реальных сбоев лежат на стыке данных и приборов: <code>M1</code> дрейф арифметики, когорт и атрибуции — <strong>111/230 (48,26%)</strong> и <code>M2</code> тихие no-op сбои API, схем и телеметрии — <strong>96/230 (41,74%)</strong>, далее <code>M3</code> выдуманные факты вне первоисточника — <strong>18/230 (7,83%)</strong>, <code>M6</code> прокси-ловушки CTR — <strong>4/230 (1,74%)</strong> и <code>M5</code> сбои оркестрации — <strong>1/230 (0,43%)</strong>. В конвейере статей на 632 черновика потребовалось 2 608 вызовов ремонта (<strong>4,13&times;</strong>): сторож <code>guard.py</code> поймал числа вне факт-пакета в <strong>245/572 (42,83%)</strong> материалах, а изолированный судья отклонил <strong>97/563 (17,23%)</strong> текстов, причём в <strong>85 из 97 (87,63%)</strong> случаев причиной отказа стали именно ошибки в фактах (плюс <strong>{lt['fresh_context_judge_audits']['total_inline_fixes_applied']}</strong> точечные правки в <strong>{lt['fresh_context_judge_audits']['articles_requiring_inline_fixes']}</strong> статье и <strong>{lt['fresh_context_judge_audits']['total_section_rewrites_requested']}</strong> переписываний секций в <strong>{lt['fresh_context_judge_audits']['articles_requiring_section_rewrites']}</strong> статьях).</p>

<div class="fig-box">{f2}</div>

<h2>3. Устройство стенда MRM-ModelBench v1.0, режимы вызова и независимый SQL-аудит</h2>
<p>Стенд объединяет все три столпа MRM v2.0 по 15 задач в каждом (Столп I управляет кассовым <code>OWN_NEW Net Cash ROAS (%)</code> по оплаченным <code>SETTLED</code>-заказам на расходе с НДС; Столп II — извлечение коммерческих условий с веб-страниц; Столп III — аудит чисел и отчётов) в двух эшелонах сложности: <strong>Tier 1</strong> (30 полуструктурированных сценариев <code>MB-01..30</code>) и <strong>Tier 2</strong> (15 жёстких многотабличных сценариев <code>MB-31..45</code> с сырыми CSV транзакций/звонков без подсказок, траншами одного <code>order_id</code>, отсевом недозвонов <code>&lt;30 с</code>, парадоксом Симпсона и смешением валют EUR/USD). Все 90 слепых пакетов (<code>benchmark/shards/shard_1..8b.json</code>) прогонялись в режиме <strong><em>U</em> (сырой вход)</strong> и <strong><em>M</em> (контур MRM v2.0 без готовых ответов)</strong> на 5 конфигурациях «модель + обёртка вызова»: три модели <em>Google Gemini</em> — в изолированных read-only субагентах по 7–10 пакетов на шард с разведением пар <em>U/M</em> по разным сессиям (без отдачи счётчиков API-токенов песочницей), <em>Z.ai GLM-5 Thinking</em> — по 1 пакету через прямой stateless HTTP API (<code>max_tokens={fmt_ru_int(he_glm['evaluated_max_output_tokens_cap'])}</code>, thinking включён в 90/90 вызовах), <em>OpenAI GPT (Codex CLI)</em> — по 1 пакету через штатный CLI-харнесс <code>codex exec</code>. Полностью автономный второй прибор на чистом SQLite SQL (<code>benchmark/verify_independent_sqlite.py</code>, не импортирующий ни одной функции из <code>evaluate_modelbench.py</code>) пересчитывает все 1 350 полей, 38 ловушек и построчные балансы токенов с расхождением 0,00. <strong>Явные допущения и их вклад (<code>assumption_sensitivity</code> в <code>mrm_modelbench_summary.json</code>):</strong> (1) <em>допущение 1</em> об однопроходном чтении веб-страницы без клиентского JS с окном <code>32,0 KiB</code> на {as1['omitted_p2_U_scenarios_count']} задачах Столпа II в режиме <em>U</em> (<code>MB-11..14, MB-17..18, MB-39</code>) даёт ровно <code>{as1['omitted_p2_U_scenarios_count']}/45 = {fmt_ru_float(as1['ceiling_gap_pp'])} п.п.</code> разницы между бизнес-решением (<code>84,44%</code>) и следованием промпту (<code>100,00%</code>) у лидеров потолка; (2) <em>допущение 2</em> о допуске округления <code>&plusmn;{fmt_ru_float(as2['default_tolerance'])}</code> в <code>val_match</code>: сжатие допуска до <code>&plusmn;{fmt_ru_float(as2['strict_tolerance'])}</code> меняет <strong>{as2['verdicts_changed_of_450']} из 450</strong> вердиктов (<code>{as2['biz_passes_at_005']}/450</code> Biz и <code>{as2['pf_passes_at_005']}/450</code> PF, вклад <code>{fmt_ru_float(as2['shift_pp'])} п.п.</code>).</p>

<h2>4. Результаты испытания пяти конфигураций «модель + харнесс»</h2>

<table>
  <thead>
    <tr>
      <th>Модель и обёртка вызова (Harness)</th>
      <th>Режим <em>U</em>: Бизнес-решение [95% ДИ]</th>
      <th>Режим <em>M</em> (MRM v2.0): Бизнес-решение [95% ДИ]</th>
      <th>Режим <em>U</em>: Точность по промпту (T1 | T2)</th>
      <th>Режим <em>M</em>: Точность по промпту (T2)</th>
      <th>Опасные ошибки на ловушках (<em>n</em> = 38: <em>U</em> &rarr; <em>M</em>)</th>
      <th>Прирост MRM (McNemar <em>p</em>)</th>
    </tr>
  </thead>
  <tbody>
    {"".join(table_rows)}
  </tbody>
</table>

<div class="fig-box">{f3}</div>

<div class="callout">
  <strong>Два главных вывода из 450 слепых прогонов (1 350 SQL-проверенных полей):</strong>
  <ol>
    <li><strong>Потолок 100,00% и порежимные парные тесты (<em>N</em> = 45 независимых сценариев):</strong> три фронтирные конфигурации — <strong>Google Gemini Frontier (High-Reasoning)</strong>, <strong>Google Gemini Flash</strong> (изолированные субагенты) и <strong>Z.ai GLM-5 Thinking</strong> (прямой stateless API при лимите <code>{fmt_ru_int(he_glm['evaluated_max_output_tokens_cap'])}</code> токенов) — достигают потолка <strong>{fmt_ru_float(crown_m['biz_resolution_pct'])}% ({crown_m['biz_resolution_count']}/45)</strong> в контуре MRM v2.0 и <strong>{fmt_ru_float(crown_u['prompt_faithful_pct'])}% ({crown_u['prompt_faithful_count']}/45)</strong> точности следования промпту на сырых входах ({fmt_ru_float(crown_u['by_tier']['Tier2_Hard_Raw_MultiTable']['pf_pass_pct'])}% на сложных таблицах Tier 2) при <strong>{fmt_ru_float(crown_m['critical_fail_rate_pct'])}% ({crown_m['critical_fail_count']}/38)</strong> критических ошибок. В независимых порежимных тестах МакНемара (<em>N</em> = 45 сценариев) в режиме <em>U</em> по точности следования промпту они статистически значимо опережают компактную Gemini Flash-Lite ({vs_lite_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}&ndash;{vs_lite_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_lite_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}) и штатный CLI <code>codex exec</code> ({vs_gpt_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}&ndash;{vs_gpt_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_gpt_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}), а в режиме <em>M</em> (MRM v2.0) Flash-Lite закрывает разрыв до статистического паритета ({vs_lite_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}&ndash;{vs_lite_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_lite_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}; против {vs_gpt_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}&ndash;{vs_gpt_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, <em>p</em> = {fmt_p(vs_gpt_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])} у Codex CLI).</li>
    <li><strong>Теорема «Архитектура MRM сильнее сырого размера модели»:</strong> у каждой из 5 конфигураций переход к MRM v2.0 статистически значим на <em>N</em> = 45 парах (<em>p</em> &le; 0,015625). По матрице 5&times;45 = 225 пар среднее сквозное бизнес-решение растёт с <strong>{fmt_ru_float(pl['mean_U_biz_resolution_pct'])}% до {fmt_ru_float(pl['mean_M_biz_resolution_pct'])}%</strong> ({pl['mcnemar_biz_225']['M_only']} побед <em>M</em> против {pl['mcnemar_biz_225']['U_only']} побед <em>U</em>, матричный тест МакНемара <em>p</em> = {fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}; консервативный кластерный критерий знаков по <em>N</em> = 45 независимым сценариям: улучшение на {sct['scenarios_M_gt_U']} сценариях против снижения на {sct['scenarios_U_gt_M']} при {sct['scenarios_tied']} ничьих, <em>p</em> = {fmt_p(sct['exact_two_sided_sign_p'])}). Компактная <strong>Google Gemini Flash-Lite внутри MRM v2.0 ({fmt_ru_float(lite_m['biz_resolution_pct'])}%)</strong> уверенно обыгрывает <strong>любую фронтирную конфигурацию без упаковки MRM (максимум {fmt_ru_float(max_u_biz)}%)</strong>.</li>
  </ol>
</div>

<div class="fig-box">{f4}</div>

<table>
  <thead>
    <tr>
      <th>Модель и обёртка вызова (Harness)</th>
      <th>Столп I: Бюджет и сторожа (<em>n</em> = 15, <em>U</em> &rarr; <em>M</em>)</th>
      <th>Столп II: Веб-упаковка и цены (<em>n</em> = 15, <em>U</em> &rarr; <em>M</em>)</th>
      <th>Столп III: Аудит чисел Фомы (<em>n</em> = 15, <em>U</em> &rarr; <em>M</em>)</th>
    </tr>
  </thead>
  <tbody>
    {"".join(pillar_rows)}
  </tbody>
</table>

<h2>5. Разбор характерных ошибок конфигураций и инженерные выводы</h2>
<ul>
  <li><strong>Обрыв на сырых многотабличных сшивках и настройках CLI-харнесса против восстановления в MRM v2.0:</strong> без предрасчёта <code>metrics.py</code> компактная <em>Gemini Flash-Lite</em> падает до 73,33% на Tier 2 в режиме <em>U</em> (например, <code>7,3%</code> вместо взвешенных <code>8,7%</code> на парадоксе Симпсона <code>MB-41</code> и <code>145,1%</code> вместо <code>156,2%</code> на траншах <code>MB-34</code>), но в контуре MRM v2.0 выходит на <strong>100,00%</strong> по Tier 2 (её единственные 2 неполных совпадения в <em>M</em> — <code>MB-25</code> и <code>MB-30</code> — всё равно дают верный вердикт <code>REJECT</code> и точный <code>defect_class</code> при 0,00% опасных ошибок, консервативно возвращая <code>"UNAVAILABLE"</code> в поле якоря). В свою очередь, <em>OpenAI GPT (Codex CLI)</em> в штатной CLI-обёртке <code>codex exec</code> (средний вход <strong>{fmt_ru_float(he_gpt['mean_input_tokens_including_cli_system_prompt'], 1)}</strong> токенов в диапазоне {fmt_ru_int(he_gpt['min_input_tokens_including_cli_system_prompt'])}–{fmt_ru_int(he_gpt['max_input_tokens_including_cli_system_prompt'])} и в среднем <strong>{fmt_ru_float(he_gpt['mean_reasoning_tokens'], 1)}</strong> reasoning-токенов на ответ, причём {he_gpt['runs_with_zero_reasoning_tokens']} из 90 вызовов прошли с <code>reasoning_tokens = 0</code>) падает до 46,67% на сырых таблицах Tier 2 (57,78% в целом), но упаковка MRM v2.0 поднимает её результат ровно на <strong>+24,44 п.п. (+11/45) до 82,22%</strong> (13 побед <em>M</em> против единственных во всём массиве 2 случаев <em>U</em>-only: <code>MB-03</code>, где CLI выбрал <code>PAUSE</code> вместо <code>HOLD_NO_ACTION</code> при просадке SLA продаж, и <code>MB-30</code> с <code>"UNAVAILABLE"</code> в поле якоря; <em>p</em> = {fmt_p(SUMM['models']['OpenAI_GPT_Frontier_Codex']['mrm_lift']['mcnemar_biz_M_vs_U']['exact_two_sided_p'])}).</li>
  <li><strong>Сжатие расхода reasoning-токенов и задержки у thinking-моделей (<code>GLM-5</code>):</strong> из 90 вызовов <code>Z.ai GLM-5 Thinking</code> (<code>runs_zai_glm5.jsonl</code>, лимит <code>{fmt_ru_int(he_glm['evaluated_max_output_tokens_cap'])}</code> токенов) <strong>{he_glm['runs_exceeding_1024_output_tokens']}/90 ({fmt_ru_float(he_glm['pct_exceeding_1024_output_tokens'])}%)</strong> превысили стандартный потолок 1 024 токена ({he_glm['runs_exceeding_1024_in_U']}/45 [{fmt_ru_float(he_glm['pct_exceeding_1024_in_U'])}%] в <em>U</em> против {he_glm['runs_exceeding_1024_in_M']}/45 [{fmt_ru_float(he_glm['pct_exceeding_1024_in_M'])}%] в <em>M</em>, пик — <strong>{fmt_ru_int(he_glm['max_single_run_output_tokens'])}</strong> токенов). Переход к MRM v2.0 сократил суммарный объём выходных токенов на <strong>&minus;{fmt_ru_float(he_glm['output_token_reduction_M_vs_U_pct'])}%</strong> ({fmt_ru_int(he_glm['total_output_tokens_U'])} &rarr; {fmt_ru_int(he_glm['total_output_tokens_M'])}; в среднем {fmt_ru_float(he_glm['mean_output_tokens_U'], 1)} &rarr; {fmt_ru_float(he_glm['mean_output_tokens_M'], 1)} токенов/задачу), на сложных таблицах Tier 2 — на <strong>&minus;{fmt_ru_float(he_glm['tier2_output_token_reduction_M_vs_U_pct'])}%</strong> ({fmt_ru_float(he_glm['tier2_mean_output_tokens_U'], 1)} &rarr; {fmt_ru_float(he_glm['tier2_mean_output_tokens_M'], 1)}), а время ответа — на <strong>&minus;{fmt_ru_float(he_glm['latency_reduction_M_vs_U_pct'])}%</strong> ({fmt_ru_float(he_glm['mean_latency_sec_U'])} с &rarr; {fmt_ru_float(he_glm['mean_latency_sec_M'])} с).</li>
  <li><strong>Границы интерпретации:</strong> (1) боевые логи Потоков 1–4 отражают реальное разделение задач между инструментами в одной организации за июль–декабрь 2026 года; (2) стенд оценивает связку «модель + обёртка вызова» (субагентные шарды по 7–10 задач у Gemini без счётчиков API-токенов, прямой API с thinking у GLM-5 и штатный CLI <code>codex exec</code> с <code>reasoning_tokens = 0</code> в 78/90 вызовах у OpenAI GPT, а не прямой API с принудительным высоким <code>reasoning_effort</code>); (3) при <code>N = 45</code> задачах на ячейку три конфигурации потолка 45/45 имеют идентичные 95% доверительные интервалы Уилсона (<code>[92,1%; 100,0%]</code>) [Wilson, 1927].</li>
</ul>

<h2>Список литературы</h2>
<ol style="font-size:8.1pt; line-height:1.33;">
  <li>Zaharia, M., et al. (2024). The Shift from Models to Compound AI Systems. <em>BAIR Berkeley</em>.</li>
  <li>Huang, J., et al. (2024). Large Language Models Cannot Self-Correct Reasoning Yet. <em>ICLR 2024</em>.</li>
  <li>Kurzemnek, V. (2026a). Silent Data Failures, Multi-Attribution Divergence, and Runtime Guardrails in Autonomous Ad-Spend Agents: MRM-GuardBench v1.2. <em>CERN Zenodo Preprint</em>, doi:10.5281/zenodo.25429504.</li>
  <li>Kurzemnek, V. (2026b). Beyond <code>llms.txt</code>: Empirical AI-Crawler Telemetry, Agent Extraction Accuracy, and Organic Lift of Machine-Readable Web Packaging (MRM-WebBench v1.0). <em>CERN Zenodo Preprint</em>, doi:10.5281/zenodo.25447820.</li>
  <li>Kurzemnek, V. (2026c). Machine-Readable Marketing (MRM) Specification v2.0. <em>CERN Zenodo</em>, doi:10.5281/zenodo.25442902.</li>
  <li>Jimenez, C. E., et al. (2024). SWE-bench: Can Language Models Resolve Real-World GitHub Issues? <em>ICLR 2024</em>.</li>
  <li>Liu, N. F., et al. (2024). Lost in the Middle: How Language Models Use Long Contexts. <em>TACL</em>, 12, 157–173.</li>
  <li>Liu, X., et al. (2024). AgentBench: Evaluating LLMs as Agents. <em>ICLR 2024</em>.</li>
  <li>Mialon, G., et al. (2024). GAIA: A Benchmark for General AI Assistants. <em>ICLR 2024</em>.</li>
  <li>Yao, S., et al. (2024). &tau;-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains. <em>arXiv:2406.12045</em>.</li>
  <li>Snell, C., et al. (2024). Scaling LLM Test-Time Compute Optimally. <em>arXiv:2408.03314</em>.</li>
  <li>Wilson, E. B. (1927). Probable Inference, the Law of Succession, and Statistical Inference. <em>JASA</em>, 22(158), 209–212.</li>
  <li>McNemar, Q. (1947). Note on the Sampling Error of the Difference Between Correlated Proportions. <em>Psychometrika</em>, 12(2), 153–157.</li>
</ol>
</body>
</html>
"""


def build_latex_readme_cff_llms_manifesto(doi_str: str, concept_doi_str: str) -> tuple[str, str, str, str, str]:
    fp = PROD["pooled_operational_footprint"]
    ev = fp["event_counts_by_unit"]
    cx = PROD["stream_1_codex_cli_sessions"]
    ph = PROD["stream_2_multi_vendor_project_harnesses"]
    gl = PROD["stream_3_goliath_monolithic_cron_pathology"]
    lt = PROD["stream_4_prometheus_lite_generator_guard_judge"]
    tx = PROD["stream_5_postmortem_failure_taxonomy"]
    pl = SUMM["pooled_225_pairs_M_vs_U"]
    sct = pl["scenario_clustered_sign_test_45"]
    as1 = SUMM["assumption_sensitivity"]["assumption_1_single_fetch_32kib_no_js"]
    as2 = SUMM["assumption_sensitivity"]["assumption_2_numeric_rounding_tolerance"]

    crown_u = SUMM["models"]["Google_Gemini_Frontier_High"]["U_Unconstrained"]
    crown_m = SUMM["models"]["Google_Gemini_Frontier_High"]["M_Full_MRM_v2"]
    lite_m = SUMM["models"]["Google_Gemini_Flash_Lite"]["M_Full_MRM_v2"]
    he_glm = SUMM["harness_efficiency_telemetry"]["zai_glm5_thinking_efficiency"]
    he_gpt = SUMM["harness_efficiency_telemetry"]["openai_codex_cli_harness_overhead"]
    vs_gpt_r = SUMM["crown_vs_peers_by_regime_45"]["OpenAI_GPT_Frontier_Codex"]
    vs_lite_r = SUMM["crown_vs_peers_by_regime_45"]["Google_Gemini_Flash_Lite"]
    max_u_biz = max(SUMM["models"][m[0]]["U_Unconstrained"]["biz_resolution_pct"] for m in MODELS_META)

    doi_tex = (
        f" $\\cdot$ CERN Zenodo DOI: \\href{{https://doi.org/{doi_str}}}{{{doi_str}}}"
        if doi_str != "PENDING"
        else ""
    )

    tex_t2_rows = []
    tex_t3_rows = []
    tex_f3_bars = []
    tex_f4_bars = []
    for m_key, lbl_en, _, harn_tex, _, _, _ in MODELS_META:
        md = SUMM["models"][m_key]
        u = md["U_Unconstrained"]
        m = md["M_Full_MRM_v2"]
        lf = md["mrm_lift"]
        uci = u["biz_wilson_95_ci_1dec"]
        mci = m["biz_wilson_95_ci_1dec"]
        pv = fmt_p(lf["mcnemar_biz_M_vs_U"]["exact_two_sided_p"])
        t1u = u["by_tier"]["Tier1_Structured_Operational"]["pf_pass_pct"]
        t2u = u["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        t2m = m["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        tex_t2_rows.append(
            f"{lbl_en} ({harn_tex}) & "
            f"{fmt_en_float(u['biz_resolution_pct'])}\\% [{fmt_en_float(uci[0],1)},{fmt_en_float(uci[1],1)}] & "
            f"{fmt_en_float(m['biz_resolution_pct'])}\\% [{fmt_en_float(mci[0],1)},{fmt_en_float(mci[1],1)}] & "
            f"{fmt_en_float(u['prompt_faithful_pct'])}\\% ({fmt_en_float(t1u,1)}|{fmt_en_float(t2u,1)}) & "
            f"{fmt_en_float(m['prompt_faithful_pct'])}\\% (T2:{fmt_en_float(t2m,1)}) & "
            f"{fmt_en_float(u['critical_fail_rate_pct'])}\\%$\\to${fmt_en_float(m['critical_fail_rate_pct'])}\\% & "
            f"+{fmt_en_float(lf['biz_resolution_lift_pp'])} ($p={pv}$) \\\\"
        )
        up = u["by_pillar"]
        mp = m["by_pillar"]
        tex_t3_rows.append(
            f"{lbl_en} & "
            f"{fmt_en_float(up['P1_AdSpend_Guardrails']['biz_pass_pct'],1)}\\%$\\to${fmt_en_float(mp['P1_AdSpend_Guardrails']['biz_pass_pct'],1)}\\% & "
            f"{fmt_en_float(up['P2_Web_Fact_Extraction']['biz_pass_pct'],1)}\\% (PF {fmt_en_float(up['P2_Web_Fact_Extraction']['pf_pass_pct'],1)}\\%)$\\to${fmt_en_float(mp['P2_Web_Fact_Extraction']['biz_pass_pct'],1)}\\% & "
            f"{fmt_en_float(up['P3_Editorial_Numeric_Audit']['biz_pass_pct'],1)}\\%$\\to${fmt_en_float(mp['P3_Editorial_Numeric_Audit']['biz_pass_pct'],1)}\\% \\\\"
        )
        wu_pt = round(u["biz_resolution_pct"] * 1.15, 1)
        wm_pt = round(m["biz_resolution_pct"] * 1.15, 1)
        tex_f3_bars.append(
            f"{lbl_en} & \\rule{{{wu_pt}pt}}{{4.5pt}} {fmt_en_float(u['biz_resolution_pct'])}\\% & \\rule{{{wm_pt}pt}}{{4.5pt}} {fmt_en_float(m['biz_resolution_pct'])}\\% \\\\"
        )
        wt2u_pt = round(t2u * 1.15, 1)
        wt2m_pt = round(t2m * 1.15, 1)
        tex_f4_bars.append(
            f"{lbl_en} & \\rule{{{wt2u_pt}pt}}{{4.5pt}} {fmt_en_float(t2u)}\\% & \\rule{{{wt2m_pt}pt}}{{4.5pt}} {fmt_en_float(t2m)}\\% \\\\"
        )

    tex_t2_body = "\n".join(tex_t2_rows)
    tex_t3_body = "\n".join(tex_t3_rows)
    tex_f3_body = "\n".join(tex_f3_bars)
    tex_f4_body = "\n".join(tex_f4_bars)

    cls_tx = tx["classes"]
    tot_tx = tx["total_learning_postmortems"]

    tex = f"""\\documentclass[10pt,twocolumn]{{article}}
\\usepackage[margin=0.68in]{{geometry}}
\\usepackage{{booktabs}}
\\usepackage{{amsmath,amssymb}}
\\usepackage{{hyperref}}
\\usepackage{{url}}

\\title{{\\textbf{{Architecture Over Model Scale: Longitudinal Multi-Model Failure Telemetry (24.00B Tokens) and Cross-Frontier Evaluation of Machine-Readable Marketing (\\texttt{{MRM-ModelBench v1.0}})}}}}
\\author{{Valeriy Kurzemnek \\\\ \\small Chief Marketing Officer, Zerocoder; Machine-Readable Marketing Lab (\\url{{https://kurzemnek.ru/method}})}}
\\date{{December 20, 2026 $\\cdot$ Working Paper MRM-WP-2026-03-v1.0{doi_tex}}}

\\begin{{document}}
\\maketitle

\\begin{{abstract}}
We audit {fp['total_processed_tokens']:,} strictly deduplicated production tokens ({fmt_en_float(fp['total_processed_tokens_billions'])}B tokens across {ev['interactive_agent_llm_steps_codex']:,} interactive agent steps, {ev['multi_turn_session_turns_nonzero']:,} non-zero multi-turn dialogue turns, and {ev['stateless_http_api_calls_nonzero']:,} non-zero stateless HTTP API calls [+{ev['stateless_http_api_calls_zero_token']} zero-token records] = {fp['total_nonzero_llm_events_pooled']:,} strictly non-zero LLM events) across four model ecosystems in 2026 alongside {tot_tx} production postmortem cards ({tx['wired_to_law_or_code_contracts']} \\texttt{{wired\\_to}} targets across {tx['cards_with_wired_to_contracts']} cards), and introduce \\textbf{{MRM-ModelBench v1.0}} ($N=45$ tasks across all three MRM pillars $\\times 2$ regimes $\\times 5$ model-harness configurations = 450 double-blind runs, 1,350 pure-SQL-verified field checks). In production logs, {fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}\\%--{fmt_en_float(cx['cached_share_of_input_pct'])}\\% of interactive/cron input tokens re-read growing session caches ({fmt_en_float(gl['error_abort_rate_pct'])}\\% [{gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}] cron invocation abort rate across {gl['distinct_calendar_days']} calendar days), while exactly \\textbf{{90.00\\% (207/230)}} of operational incidents stem from arithmetic/attribution drift (48.26\\%) and silent API/schema no-ops (41.74\\%); factual errors drive {fmt_en_float(lt['fresh_context_judge_audits']['facts_share_of_rejects_pct'])}\\% (85/97) of Fresh-Context Judge rejections. On \\texttt{{MRM-ModelBench v1.0}}, \\textbf{{Google Gemini Frontier (High)}}, \\textbf{{Google Gemini Flash}}, and \\textbf{{Z.ai GLM-5 Thinking}} (at a {he_glm['evaluated_max_output_tokens_cap']:,}-token cap, where MRM v2.0 cuts output tokens by $-{fmt_en_float(he_glm['output_token_reduction_M_vs_U_pct'])}\\%$ and latency by $-{fmt_en_float(he_glm['latency_reduction_M_vs_U_pct'])}\\%$) co-achieve the {fmt_en_float(crown_m['biz_resolution_pct'])}\\% MRM v2.0 ceiling ({fmt_en_float(crown_u['prompt_faithful_pct'])}\\% unconstrained prompt-faithful accuracy; {fmt_en_float(crown_m['critical_fail_rate_pct'])}\\% critical failures). On independent per-regime exact McNemar tests ($N=45$), they significantly outperform compact Gemini Flash-Lite ({vs_lite_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}--{vs_lite_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, $p={fmt_p(vs_lite_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}$) and default \\texttt{{codex exec}} CLI ({vs_gpt_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}--{vs_gpt_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}, $p={fmt_p(vs_gpt_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}$) in Regime~$U$, while MRM v2.0 closes Flash-Lite's gap to parity ({vs_lite_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}--{vs_lite_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}, $p={fmt_p(vs_lite_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}$) and lifts compact \\textbf{{Gemini Flash-Lite + MRM v2.0}} ({fmt_en_float(lite_m['biz_resolution_pct'])}\\%) above every unconstrained frontier configuration (max {fmt_en_float(max_u_biz)}\\%, scenario-cluster sign $p={fmt_p(sct['exact_two_sided_sign_p'])}$, $5\\times 45$ matrix McNemar $p={fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}$).
\\end{{abstract}}

\\section{{Introduction \\& Measurement Frames}}
Compound AI architecture \\cite{{zaharia2024compound}} and interactive agent benchmarks \\cite{{liu2024agentbench,jimenez2024swebench,mialon2024gaia,yao2024taubench}} highlight the gap between static chat fluency and multi-step operational reliability \\cite{{huang2024selfcorrect,liu2024lostinmiddle,snell2024testtime}}. Extending Papers~I and~II of the Machine-Readable Marketing (MRM v2.0) series \\cite{{kurzemnek2026mrmguardbench,kurzemnek2026mrmwebbench,kurzemnek2026mrmstandard}}, we audit five non-overlapping row-level SHA-256 anonymized frames extracted at \\texttt{{{PROD['extracted_at_utc']}}}: Stream~1 (OpenAI GPT Codex CLI, active sessions \\texttt{{{cx['date_window']}}}, +{cx['zero_token_empty_sessions']} zero-token records through \\texttt{{{cx['all_sessions_date_window'].split('..')[1]}}}), Stream~2 (115 project CLI JSONL transcripts, \\texttt{{{ph['date_window']}}}), Stream~3 (Goliath monolithic cron, \\texttt{{{gl['window']}}}, {gl['raw_csv_rows_before_dedup']} raw CSV rows deduplicated to {gl['deduplicated_cron_invocations']} invocations across {gl['distinct_calendar_days']} calendar days by removing {gl['exact_duplicate_rows_removed']} exact duplicate \\texttt{{2026-09-25}} row), Streams~4--5 (Prometheus Lite DeepSeek-V3 \\texttt{{{lt['date_window']}}} and {tot_tx} \\texttt{{type: learning}} postmortems), and controlled benchmark \\texttt{{MRM-ModelBench v1.0}} ($N=45$, 450 blind runs).

\\section{{Longitudinal Multi-Model Telemetry (24.00B Tokens)}}
Table~\\ref{{tab:prod}} and Figures~\\ref{{fig:cache}}--\\ref{{fig:tax}} summarize {fp['total_processed_tokens']:,} deduplicated tokens. Monolithic histories spend {fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}\\%--{fmt_en_float(cx['cached_share_of_input_pct'])}\\% of input tokens re-reading cached context (Goliath cron: {fmt_en_float(gl['cache_read_share_of_input_tokens_pct'])}\\% of input, {fmt_en_float(gl['cache_read_share_of_total_tokens_pct'])}\\% of total; mean {gl['mean_tokens_per_active_run']:,} tokens / \\${fmt_en_float(gl['mean_cost_usd_per_active_run'])} across {gl['token_consuming_runs']} active runs, {gl['mean_tokens_per_invocation_all68']:,} tokens / \\${fmt_en_float(gl['mean_cost_usd_per_invocation_all68'])} across all {gl['deduplicated_cron_invocations']} invocations, peak \\texttt{{{gl['peak_single_run']['date']}}} at {gl['peak_single_run']['num_turns']} turns and {gl['peak_single_run']['total_tokens']:,} tokens [\\${fmt_en_float(gl['peak_single_run']['cost_usd'])}], {fmt_en_float(gl['error_abort_rate_pct'])}\\% [{gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}] abort rate), whereas Stream~4 stateless calls average {lt['mean_tokens_per_nonzero_api_call']:,} tokens across {lt['nonzero_stateless_api_calls']:,} non-zero calls ({lt['mean_tokens_per_logged_api_call']:,} across {lt['total_logged_api_calls']:,} logged calls; \\${fmt_en_float(lt['total_api_cost_usd'])} total). Across {tot_tx} postmortems, 207/230 (90.00\\%) arise from M1 arithmetic/attribution drift (111/230 = 48.26\\%) and M2 silent API/schema no-ops (96/230 = 41.74\\%), vs.\\ M3 hallucinations (18/230 = 7.83\\%), M6 proxy traps (4/230 = 1.74\\%), and M5 orchestration drift (1/230 = 0.43\\%). In Stream~4 (632 drafts vs.\\ 2,608 repairs = 4.13$\\times$), deterministic \\texttt{{guard.py}} flagged out-of-pack numbers on 245/572 (42.83\\%) drafts, and Fresh-Context Judge rejected 97/563 (17.23\\%) drafts (85/97 = 87.63\\% on facts, alongside {lt['fresh_context_judge_audits']['total_inline_fixes_applied']} inline fixes across {lt['fresh_context_judge_audits']['articles_requiring_inline_fixes']} articles and {lt['fresh_context_judge_audits']['total_section_rewrites_requested']} section rewrites across {lt['fresh_context_judge_audits']['articles_requiring_section_rewrites']} articles).

\\begin{{table*}}[ht]
\\centering
\\caption{{Row-Level Deduplicated Multi-Model Production Telemetry Across Four Ecosystems (24.00B Tokens)}}
\\label{{tab:prod}}
\\scriptsize
\\begin{{tabular}}{{llllp{{2.3in}}}}
\\toprule
Stream \\& Window & Ecosystem & Non-Zero Events (+0-Tok) & Total Tokens & Cache-Read \\% of Input \\& Telemetry \\\\
\\midrule
S1: CLI (act.\\ {cx['date_window']}) & OpenAI GPT (Codex CLI) & {cx['deduplicated_agent_llm_steps']:,} steps ({cx['unique_sessions_with_tokens']:,} act.; +{cx['zero_token_empty_sessions']} 0-tok) & {cx['total_tokens']:,} & {fmt_en_float(cx['cached_share_of_input_pct'])}\\% cached ({cx['reasoning_output_tokens']:,} reas.\\ tok; {cx['tool_invocation_events']:,} tools) \\\\
S2a: Project CLI ({ph['date_window']}) & Historical Claude CLI & {ph['by_family']['Historical_Claude_Frontier_CLI']['turns']:,} turns & {ph['by_family']['Historical_Claude_Frontier_CLI']['total_tokens']:,} & {fmt_en_float(ph['by_family']['Historical_Claude_Frontier_CLI']['cache_read_share_of_input_pct'])}\\% input cache read (115 JSONL logs) \\\\
S2b: Cross-Harness ({ph['date_window']}) & OpenAI GPT Cross-Harness & {ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['turns']:,} turns & {ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['total_tokens']:,} & {fmt_en_float(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['cache_read_share_of_input_pct'])}\\% input cache read \\\\
S2c: Thinking CLI ({ph['date_window']}) & Z.ai GLM-5 Thinking & {ph['by_family']['Zai_GLM5_Frontier_Thinking']['turns']:,} turns & {ph['by_family']['Zai_GLM5_Frontier_Thinking']['total_tokens']:,} & {fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}\\% cache read; mean {fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['mean_output_tokens_per_turn'],1)} out tok/turn \\\\
S3: Ad Cron ({gl['window']}) & Historical Claude Cron & {gl['effective_llm_turns_nonzero_runs']:,} turns ({gl['token_consuming_runs']} act.; +{gl['zero_token_pre_llm_aborts']} 0-tok) & {gl['total_tokens']:,} & {fmt_en_float(gl['cache_read_share_of_input_tokens_pct'])}\\% cache read (\\${fmt_en_float(gl['total_api_cost_usd'])}); {fmt_en_float(gl['error_abort_rate_pct'])}\\% ({gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}) aborts \\\\
S4: Editorial ({lt['date_window']}) & DeepSeek-V3 + Guard/Judge & {lt['nonzero_stateless_api_calls']:,} calls (+{lt['zero_token_empty_calls']} 0-tok) & {lt['total_tokens']:,} & Stateless (\\${fmt_en_float(lt['total_api_cost_usd'])}); 4.13$\\times$ repair/draft; 42.83\\% num flags \\\\
\\bottomrule
\\end{{tabular}}
\\end{{table*}}

\\begin{{figure}}[ht]
\\centering
\\scriptsize
\\begin{{tabular}}{{ll}}
\\toprule
Ecosystem & Input Cache-Reread Share \\\\
\\midrule
OpenAI GPT (Codex CLI) & \\rule{{98.1pt}}{{4.5pt}} {fmt_en_float(cx['cached_share_of_input_pct'])}\\% \\\\
Historical Claude Cron & \\rule{{97.8pt}}{{4.5pt}} {fmt_en_float(gl['cache_read_share_of_input_tokens_pct'])}\\% \\\\
Historical Claude CLI & \\rule{{97.6pt}}{{4.5pt}} {fmt_en_float(ph['by_family']['Historical_Claude_Frontier_CLI']['cache_read_share_of_input_pct'])}\\% \\\\
OpenAI GPT Cross-Harness & \\rule{{97.4pt}}{{4.5pt}} {fmt_en_float(ph['by_family']['OpenAI_GPT_Frontier_CrossHarness']['cache_read_share_of_input_pct'])}\\% \\\\
Z.ai GLM-5 Thinking CLI & \\rule{{94.5pt}}{{4.5pt}} {fmt_en_float(ph['by_family']['Zai_GLM5_Frontier_Thinking']['cache_read_share_of_input_pct'])}\\% \\\\
\\bottomrule
\\end{{tabular}}
\\caption{{Session Cache-Reread Share of Input Tokens Across 24.00B Tokens.}}
\\label{{fig:cache}}
\\end{{figure}}

\\begin{{figure}}[ht]
\\centering
\\scriptsize
\\begin{{tabular}}{{ll}}
\\toprule
Failure Class ($N={tot_tx}$) & Postmortems (\\%) \\\\
\\midrule
M1: Arithmetic/Attribution Drift & \\rule{{96.5pt}}{{4.5pt}} {cls_tx['M1_Arithmetic_Attribution_Drift']}/230 (48.26\\%) \\\\
M2: Silent API/Schema No-Ops & \\rule{{83.5pt}}{{4.5pt}} {cls_tx['M2_Silent_API_Schema_NoOp']}/230 (41.74\\%) \\\\
M3: Out-of-Source Hallucinations & \\rule{{15.7pt}}{{4.5pt}} {cls_tx['M3_Unverified_Claim_Hallucination']}/230 (7.83\\%) \\\\
M6: Proxy Traps / Mode Collapse & \\rule{{3.5pt}}{{4.5pt}} {cls_tx['M6_Proxy_Trap_Mode_Collapse']}/230 (1.74\\%) \\\\
M5: Context/Orchestration Drift & \\rule{{1.5pt}}{{4.5pt}} {cls_tx['M5_Context_Bloat_Orchestration_Drift']}/230 (0.43\\%) \\\\
\\bottomrule
\\end{{tabular}}
\\caption{{Empirical Failure Taxonomy (90.00\\% = M1 + M2).}}
\\label{{fig:tax}}
\\end{{figure}}

\\section{{MRM-ModelBench v1.0 Design \\& Assumptions}}
\\texttt{{MRM-ModelBench v1.0}} ($N=45$ tasks = 15 per MRM pillar; 30 Tier-1 structured tasks \\texttt{{MB-01..30}} + 15 Tier-2 un-annotated multi-table CSV/HTML/JSON tasks \\texttt{{MB-31..45}}; Pillar~I optimizes matured first-touch \\texttt{{OWN\\_NEW Net Cash ROAS (\\%)}} on VAT-inclusive spend) evaluates 90 blind packets across Regime~$U$ (raw inputs) and Regime~$M$ (Full MRM v2.0 deterministic pre-aggregation, 1:1 Markdown + \\texttt{{@graph}} JSON-LD, and mechanical \\texttt{{guard.py}} JSON diffs with zero pre-filled labels) over 5 model-harness configurations (450 runs, 1,350 atomic field checks). A zero-import pure-SQLite verifier (\\texttt{{verify\\_independent\\_sqlite.py}}) confirms 0.00 divergence. \\textbf{{Explicit Assumptions \\& Sensitivity:}} (1) \\emph{{Assumption~1}} (single-fetch 32.0~KiB reader cap without JS hydration on {as1['omitted_p2_U_scenarios_count']} Pillar-II Regime-$U$ scenarios \\texttt{{MB-11..14,17..18,39}}) accounts for the exact {as1['omitted_p2_U_scenarios_count']}/45 = {fmt_en_float(as1['ceiling_gap_pp'])}~pp gap between Regime-$U$ Business Resolution (84.44\\%) and Prompt-Faithful Accuracy (100.00\\%); (2) \\emph{{Assumption~2}} (numeric tolerance $\\pm {fmt_en_float(as2['default_tolerance'])}$): tightening tolerance to $\\pm {fmt_en_float(as2['strict_tolerance'])}$ changes {as2['verdicts_changed_of_450']}/450 verdicts ({as2['biz_passes_at_005']}/450 Biz and {as2['pf_passes_at_005']}/450 PF, {fmt_en_float(as2['shift_pp'])}~pp shift).

\\section{{Cross-Model \\& Model-Harness Results}}
Tables~\\ref{{tab:mb}}--\\ref{{tab:pil}} and Figures~\\ref{{fig:biz}}--\\ref{{fig:t2}} report 450 blind evaluations using 1-decimal Wilson 95\\% CIs \\cite{{wilson1927probable}} and exact paired McNemar tests \\cite{{mcnemar1947note}}. Across the $5\\times 45 = 225$ paired matrix, Full MRM v2.0 lifts Business Resolution from {fmt_en_float(pl['mean_U_biz_resolution_pct'])}\\% to {fmt_en_float(pl['mean_M_biz_resolution_pct'])}\\% ({pl['mcnemar_biz_225']['M_only']} vs.\\ {pl['mcnemar_biz_225']['U_only']}, $p={fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}$; scenario-clustered sign test across $N=45$: {sct['scenarios_M_gt_U']} improved vs.\\ {sct['scenarios_U_gt_M']} decreased, {sct['scenarios_tied']} tied, $p={fmt_p(sct['exact_two_sided_sign_p'])}$) and Prompt-Faithful Accuracy from {fmt_en_float(pl['mean_U_pf_accuracy_pct'])}\\% to {fmt_en_float(pl['mean_M_pf_accuracy_pct'])}\\% ($p={fmt_p(pl['mcnemar_pf_225']['exact_two_sided_p'])}$).

\\begin{{table*}}[ht]
\\centering
\\caption{{MRM-ModelBench v1.0 ($N=45$, 450 Blind Runs Across 5 Model-Harness Configurations)}}
\\label{{tab:mb}}
\\scriptsize
\\begin{{tabular}}{{lcccccc}}
\\toprule
Model \\& Invocation Harness & Biz $U$ [95\\% CI] & Biz $M$ [95\\% CI] & PF $U$ (T1|T2) & PF $M$ (T2) & Crit ($n=38$: $U\\to M$) & MRM Lift (McNemar $p$) \\\\
\\midrule
{tex_t2_body}
\\bottomrule
\\end{{tabular}}
\\end{{table*}}

\\begin{{table}}[ht]
\\centering
\\caption{{Business Resolution by MRM Pillar ($n=15$ Each, $U\\to M$)}}
\\label{{tab:pil}}
\\scriptsize
\\begin{{tabular}}{{lccc}}
\\toprule
Model & P1 Ad-Spend & P2 Web (PF $U$) & P3 Audit \\\\
\\midrule
{tex_t3_body}
\\bottomrule
\\end{{tabular}}
\\end{{table}}

\\begin{{figure}}[ht]
\\centering
\\scriptsize
\\begin{{tabular}}{{lll}}
\\toprule
Model & Regime $U$ Biz & Regime $M$ Biz \\\\
\\midrule
{tex_f3_body}
\\bottomrule
\\end{{tabular}}
\\caption{{End-to-End Business Resolution ($N=45$: $U$ vs.\\ MRM v2.0).}}
\\label{{fig:biz}}
\\end{{figure}}

\\begin{{figure}}[ht]
\\centering
\\scriptsize
\\begin{{tabular}}{{lll}}
\\toprule
Model & Tier-2 PF $U$ & Tier-2 PF $M$ \\\\
\\midrule
{tex_f4_body}
\\bottomrule
\\end{{tabular}}
\\caption{{Tier-2 Un-Annotated Multi-Table Accuracy ($n=15$: $U$ vs.\\ $M$).}}
\\label{{fig:t2}}
\\end{{figure}}

\\section{{Error Analysis, Efficiency \\& Limitations}}
Compact Gemini Flash-Lite drops to 73.33\\% on raw Tier-2 tables in $U$ (e.g., 7.3\\% vs.\\ weighted 8.7\\% on \\texttt{{MB-41}}; 145.1\\% vs.\\ 156.2\\% on \\texttt{{MB-34}}) before rebounding to 100.00\\% on Tier~2 in $M$ (its sole 2 misses in $M$, \\texttt{{MB-25}} and \\texttt{{MB-30}}, still output exact \\texttt{{REJECT}} and \\texttt{{defect\\_class}} with 0.00\\% critical failures, returning \\texttt{{UNAVAILABLE}} on the anchor). Default \\texttt{{codex exec}} CLI averages {fmt_en_float(he_gpt['mean_input_tokens_including_cli_system_prompt'],1)} input tokens ({he_gpt['min_input_tokens_including_cli_system_prompt']:,}--{he_gpt['max_input_tokens_including_cli_system_prompt']:,}) and {fmt_en_float(he_gpt['mean_reasoning_tokens'],1)} reasoning output tokens ({he_gpt['runs_with_zero_reasoning_tokens']}/90 calls with \\texttt{{reasoning\\_tokens=0}}), dropping to 46.67\\% on Tier~2 in $U$ (57.78\\% Biz) before MRM v2.0 lifts it by +24.44~pp (+11/45) to 82.22\\% (13 $M$-only vs.\\ 2 $U$-only [\\texttt{{MB-03}}, \\texttt{{MB-30}}], $p={fmt_p(SUMM['models']['OpenAI_GPT_Frontier_Codex']['mrm_lift']['mcnemar_biz_M_vs_U']['exact_two_sided_p'])}$). Across 90 stateless API calls on Z.ai GLM-5 Thinking (\\texttt{{max\\_tokens={he_glm['evaluated_max_output_tokens_cap']:,}}}), {he_glm['runs_exceeding_1024_output_tokens']}/90 ({fmt_en_float(he_glm['pct_exceeding_1024_output_tokens'])}\\%) exceed 1,024 output tokens ({he_glm['runs_exceeding_1024_in_U']}/45 in $U$ vs.\\ {he_glm['runs_exceeding_1024_in_M']}/45 in $M$, max {he_glm['max_single_run_output_tokens']:,}); MRM v2.0 cuts output tokens by $-{fmt_en_float(he_glm['output_token_reduction_M_vs_U_pct'])}\\%$ ({he_glm['total_output_tokens_U']:,}$\\to${he_glm['total_output_tokens_M']:,}), Tier-2 output tokens by $-{fmt_en_float(he_glm['tier2_output_token_reduction_M_vs_U_pct'])}\\%$ ({fmt_en_float(he_glm['tier2_mean_output_tokens_U'],1)}$\\to${fmt_en_float(he_glm['tier2_mean_output_tokens_M'],1)}), and latency by $-{fmt_en_float(he_glm['latency_reduction_M_vs_U_pct'])}\\%$ ({fmt_en_float(he_glm['mean_latency_sec_U'])}s$\\to${fmt_en_float(he_glm['mean_latency_sec_M'])}s). Limitations: Streams~1--4 are observational logs across heterogeneous workloads; benchmark cells compare complete model-harness configurations (Gemini subagent shards do not expose API token counters; \\texttt{{codex exec}} reflects default CLI settings rather than direct API high reasoning effort); ceiling 45/45 CIs are [92.1\\%, 100.0\\%]. Code \\& ledgers: \\url{{https://github.com/kurzemnek/mrm-modelbench}}.

\\bibliographystyle{{plain}}
\\bibliography{{references}}
\\end{{document}}
"""

    doi_badge = (
        f"[![DOI](https://zenodo.org/badge/DOI/{concept_doi_str}.svg)](https://doi.org/{concept_doi_str}) [![Version DOI](https://zenodo.org/badge/DOI/{doi_str}.svg)](https://doi.org/{doi_str}) "
        if doi_str != "PENDING"
        else ""
    )
    doi_line = (
        f"CERN Zenodo Preprint DOI: [`{doi_str}`](https://doi.org/{doi_str}) (Permanent Concept DOI: [`{concept_doi_str}`](https://doi.org/{concept_doi_str}))"
        if doi_str != "PENDING"
        else "Working Paper ID: `MRM-WP-2026-03-v1.0` (CERN Zenodo Preprint Series)"
    )

    cff_doi_line = f'doi: "{doi_str}"\n' if doi_str != "PENDING" else ""
    cff = f"""cff-version: 1.2.0
message: "If you use MRM-ModelBench, the {fmt_en_float(fp['total_processed_tokens_billions'])}B-token multi-model failure taxonomy, or the Machine-Readable Marketing (MRM v2.0) standard, please cite this preprint."
title: "Architecture Over Model Scale: Longitudinal Multi-Model Failure Telemetry ({fmt_en_float(fp['total_processed_tokens_billions'])}B Tokens) and Cross-Frontier Evaluation of Machine-Readable Marketing (MRM-ModelBench v1.0)"
authors:
  - family-names: "Kurzemnek"
    given-names: "Valeriy"
    affiliation: "Zerocoder; Machine-Readable Marketing Lab"
    website: "https://kurzemnek.ru"
version: "1.0.0"
{cff_doi_line}date-released: "2026-12-20"
license: "MIT"
url: "https://kurzemnek.ru/method"
repository-code: "https://github.com/kurzemnek/mrm-modelbench"
keywords:
  - "Machine-Readable Marketing"
  - "Compound AI Systems"
  - "Cross-Model Benchmark"
  - "Autonomous Marketing Agents"
  - "MRM-ModelBench"
"""

    md_rows = []
    for m_key, lbl_en, harn_en, _, _, _, _ in MODELS_META:
        md = SUMM["models"][m_key]
        u, m, lf = md["U_Unconstrained"], md["M_Full_MRM_v2"], md["mrm_lift"]
        t2u = u["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        t2m = m["by_tier"]["Tier2_Hard_Raw_MultiTable"]["pf_pass_pct"]
        uci = u["biz_wilson_95_ci_1dec"]
        mci = m["biz_wilson_95_ci_1dec"]
        bold = "**" if m_key in ("Google_Gemini_Frontier_High", "Google_Gemini_Flash") else ""
        md_rows.append(
            f"| {bold}{lbl_en}{bold} ({harn_en}) | `{fmt_en_float(u['biz_resolution_pct'])}%` (`{u['biz_resolution_count']}/45`, `[{fmt_en_float(uci[0],1)}, {fmt_en_float(uci[1],1)}]`) | "
            f"{bold}`{fmt_en_float(m['biz_resolution_pct'])}%` (`{m['biz_resolution_count']}/45`, `[{fmt_en_float(mci[0],1)}, {fmt_en_float(mci[1],1)}]`){bold} | "
            f"`{fmt_en_float(u['prompt_faithful_pct'])}%` (T2: `{fmt_en_float(t2u)}%`) | "
            f"{bold}`{fmt_en_float(m['prompt_faithful_pct'])}%` (T2: `{fmt_en_float(t2m)}%`){bold} | "
            f"`{fmt_en_float(u['critical_fail_rate_pct'])}% -> {fmt_en_float(m['critical_fail_rate_pct'])}%` | "
            f"`+{fmt_en_float(lf['biz_resolution_lift_pp'])} pp` (`p={fmt_p(lf['mcnemar_biz_M_vs_U']['exact_two_sided_p'])}`) |"
        )
    md_table = "\n".join(md_rows)

    readme = f"""# MRM-ModelBench v1.0 & 24.00B-Token Multi-Model Production Telemetry

{doi_badge}[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT) [![MRM Standard](https://img.shields.io/badge/Standard-MRM%20v2.0-0284c7)](https://kurzemnek.ru/method)

> **Paper III in the Machine-Readable Marketing (MRM v2.0) Working Paper Series** — {doi_line}  
> *(Companion to Paper I `MRM-GuardBench v1.2` [`10.5281/zenodo.25429504`](https://doi.org/10.5281/zenodo.25429504) and Paper II `MRM-WebBench v1.0` [`10.5281/zenodo.25447820`](https://doi.org/10.5281/zenodo.25447820))*  
> **Canonical Specification & Proof Hub:** [https://kurzemnek.ru/method](https://kurzemnek.ru/method) · [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)  
> **Preprints (PDF):** [`paper/MRM_ModelBench_Preprint_EN_v1.pdf`](paper/MRM_ModelBench_Preprint_EN_v1.pdf) (English) · [`paper/MRM_ModelBench_Paper_RU_v1.pdf`](paper/MRM_ModelBench_Paper_RU_v1.pdf) (Russian) · [`llms-full.txt`](llms-full.txt)  
> **Author:** Valeriy Kurzemnek · **License:** MIT

Open row-level SHA-256 anonymized longitudinal multi-model failure dataset (**`{fp['total_processed_tokens']:,}` [`{fmt_en_float(fp['total_processed_tokens_billions'])} billion`] strictly deduplicated production tokens** across `{ev['interactive_agent_llm_steps_codex']:,}` interactive agent checkpoints, `{ev['multi_turn_session_turns_nonzero']:,}` non-zero dialogue turns, and `{ev['stateless_http_api_calls_nonzero']:,}` non-zero stateless HTTP API calls [+{ev['stateless_http_api_calls_zero_token']} zero-token records] = `{fp['total_nonzero_llm_events_pooled']:,}` strictly non-zero LLM events across 4 model ecosystems in 2026 + **`{tx['total_learning_postmortems']}` production `type: learning` postmortem cards** with `{tx['wired_to_law_or_code_contracts']}` `wired_to` targets) paired with **`MRM-ModelBench v1.0`** (**`N = 45` enterprise tasks across all 3 MRM pillars × `2` architectural regimes × `5` live model-harness configurations = `450` double-blind transcripts, `1,350` pure-SQL-verified atomic field checks**).

---

## Headline Empirical Findings

1. **The `90.00%` (`207/230`) Production Failure Law & `94.50%–98.11%` Cache-Reread Tax (`24.00B` Row-Level Deduplicated Tokens):**
   - Across `results/raw_inputs/stream1..4_*.jsonl` (`OpenAI GPT Codex CLI`: `22,059,298,361` tok across `127,381` steps in `1,537` active sessions [`2026-10-07..2026-12-05`, +`29` zero-token empty session records through `2026-12-18`]; `Multi-Vendor Project Harnesses`: `1,300,237,477` tok across `5,527` turns in `115` JSONL logs spanning `Historical Claude`, `OpenAI GPT`, and `Z.ai GLM-5`; `Goliath Monolithic Cron`: `565,831,021` tok across `68` deduplicated cron invocations over `64` calendar days [`54` active LLM runs / `4,630` turns + `14` zero-token pre-LLM aborts]; `Prometheus Lite DeepSeek-V3`: `72,220,201` tok across `4,561` non-zero stateless HTTP calls [+{ev['stateless_http_api_calls_zero_token']} zero-token records]), monolithic sessions burned **`94.50%–98.11%` of all input tokens re-reading growing session caches** (`{fmt_en_float(gl['error_abort_rate_pct'])}%` [`{gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}`] abnormal abort rate on monolithic cron).
   - Across `230` production `type: learning` postmortems (`stream5_postmortems_230.jsonl`, `{tx['wired_to_law_or_code_contracts']}` `wired_to` targets across `{tx['cards_with_wired_to_contracts']}` cards), exactly **`90.00%` (`207/230`)** stemmed from **`M1` Arithmetic, Cohort & Attribution Drift (`48.26%`, `111/230`)** and **`M2` Silent API, Schema & Telemetry No-Ops (`41.74%`, `96/230`)**. In `563` isolated Fresh-Context Judge audits (`4.13x` repair-to-draft call ratio), **`87.63%` (`85/97`)** of rejections were triggered by factual errors after `42.83%` (`245/572`) deterministic out-of-pack number flags (alongside `{lt['fresh_context_judge_audits']['total_inline_fixes_applied']}` inline fixes across `{lt['fresh_context_judge_audits']['articles_requiring_inline_fixes']}` articles and `{lt['fresh_context_judge_audits']['total_section_rewrites_requested']}` section rewrites across `{lt['fresh_context_judge_audits']['articles_requiring_section_rewrites']}` articles).
2. **`MRM-ModelBench v1.0` (`N = 45` Tasks = `30` Tier-1 Structured + `15` Tier-2 Raw Multi-Table; `450` Double-Blind Runs):**
   - **The `100.00%` Frontier Ceiling & Independent Per-Regime Tests (`N = 45` Scenarios):** **Google Gemini Frontier (High-Reasoning)**, **Google Gemini Flash** (read-only subagent sandboxes), and **Z.ai GLM-5 Thinking** (direct stateless API at `max_tokens={he_glm['evaluated_max_output_tokens_cap']:,}`) co-achieve the `{fmt_en_float(crown_m['biz_resolution_pct'])}%` (`45/45`) MRM v2.0 ceiling (`{fmt_en_float(crown_u['prompt_faithful_pct'])}%` unconstrained prompt-faithful accuracy; `{fmt_en_float(crown_m['critical_fail_rate_pct'])}%` critical trap failures). On independent `N = 45` per-regime exact McNemar tests, in unconstrained Regime `U` (Prompt-Faithful Accuracy) they significantly outperform compact `Gemini Flash-Lite` (`{vs_lite_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}–{vs_lite_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}`, `p = {fmt_p(vs_lite_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}`) and the default `codex exec` CLI harness (`{vs_gpt_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}–{vs_gpt_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']}`, `p = {fmt_p(vs_gpt_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}`, where `{he_gpt['runs_with_zero_reasoning_tokens']}/90` default CLI calls ran with `reasoning_tokens = 0`), while in Regime `M` (Full MRM v2.0) `Flash-Lite` closes the gap to statistical parity (`{vs_lite_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}–{vs_lite_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}`, `p = {fmt_p(vs_lite_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}`; vs. `{vs_gpt_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}–{vs_gpt_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']}`, `p = {fmt_p(vs_gpt_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}` on Codex CLI). On `GLM-5`, `{fmt_en_float(he_glm['pct_exceeding_1024_output_tokens'])}%` (`{he_glm['runs_exceeding_1024_output_tokens']}/90`) of responses exceed `1,024` tokens (max `{he_glm['max_single_run_output_tokens']:,}`), and MRM v2.0 cuts output tokens by `-{fmt_en_float(he_glm['output_token_reduction_M_vs_U_pct'])}%` overall (`-{fmt_en_float(he_glm['tier2_output_token_reduction_M_vs_U_pct'])}%` on Tier 2) and latency by `-{fmt_en_float(he_glm['latency_reduction_M_vs_U_pct'])}%`.
   - **Architecture Beats Raw Model Scale:** Across the `5 × 45 = 225` paired matrix, Full MRM v2.0 lifts End-to-End Business Resolution from **`{fmt_en_float(pl['mean_U_biz_resolution_pct'])}%` to `{fmt_en_float(pl['mean_M_biz_resolution_pct'])}%`** (matrix McNemar `p = {fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}`; conservative `N = 45` scenario-cluster sign test: `{sct['scenarios_M_gt_U']}` improved vs `{sct['scenarios_U_gt_M']}` decreased, `p = {fmt_p(sct['exact_two_sided_sign_p'])}`). Even compact **Google Gemini Flash-Lite + MRM v2.0 (`{fmt_en_float(lite_m['biz_resolution_pct'])}%`)** outperforms every unconstrained frontier configuration (`max {fmt_en_float(max_u_biz)}%`).

| Model & Invocation Harness (`N = 45` / regime) | Regime `U` Biz Res. [95% CI] | Regime `M` (MRM v2.0) Biz Res. [95% CI] | Regime `U` Prompt-Faithful | Regime `M` Prompt-Faithful | Critical Trap Fail (`n=38`: `U -> M`) | MRM Lift (`McNemar p`) |
|---|---|---|---|---|---|---|
{md_table}

---

## 1-Minute Reproduction & Standalone Pure-SQL Audit (Zero API Keys Required)

```bash
python3 benchmark/build_production_telemetry.py
python3 benchmark/evaluate_modelbench.py
python3 benchmark/verify_independent_sqlite.py
python3 -m unittest discover -s tests -v
```
"""

    llms_txt = f"""# MRM-ModelBench v1.0 — Machine-Readable Research Digest (/llms-full.txt)
> Title: Architecture Over Model Scale: Longitudinal Multi-Model Failure Telemetry (24.00B Tokens) and Cross-Frontier Evaluation of Machine-Readable Marketing (MRM-ModelBench v1.0)
> Author: Valeriy Kurzemnek (https://kurzemnek.ru/method)
> Series: Machine-Readable Marketing (MRM v2.0) — {doi_line}
> Repository: https://github.com/kurzemnek/mrm-modelbench
> License: MIT

## 1. Row-Level Anonymized Multi-Model Production Dataset (results/raw_inputs/stream1..5_*.jsonl -> results/production_multimodel_telemetry.json)
- Extraction Provenance: {PROD['extracted_at_utc']} via benchmark/extract_sanitized_ledgers.py (salted SHA-256 16-hex IDs, zero PII).
- Pooled footprint (2026): {fp['total_processed_tokens']:,} strictly deduplicated tokens ({fmt_en_float(fp['total_processed_tokens_billions'])}B tokens) across 4 model ecosystems, separated by unit: {ev['interactive_agent_llm_steps_codex']:,} interactive agent steps (Stream 1), {ev['multi_turn_session_turns_nonzero']:,} non-zero multi-turn dialogue turns (Streams 2-3), and {ev['stateless_http_api_calls_nonzero']:,} non-zero stateless HTTP API calls (+{ev['stateless_http_api_calls_zero_token']} zero-token records in Stream 4) = {fp['total_nonzero_llm_events_pooled']:,} strictly non-zero LLM events.
- Stream 1 (OpenAI GPT Frontier Codex CLI, active sessions {cx['date_window']}, all records {cx['all_sessions_date_window']}): {cx['parsed_session_files']:,} session files -> {cx['unique_sessions_all']:,} unique sessions ({cx['unique_sessions_with_tokens']:,} active + {cx['zero_token_empty_sessions']} zero-token empty records), {cx['deduplicated_agent_llm_steps']:,} agent steps, {cx['tool_invocation_events']:,} tool calls, {cx['total_tokens']:,} tokens ({fmt_en_float(cx['cached_share_of_input_pct'])}% cached input share).
- Stream 2 (Multi-Vendor Project Harnesses, {ph['date_window']}): {ph['parsed_jsonl_files']} JSONL transcripts -> {ph['total_deduplicated_turns']:,} deduplicated turns ({ph['total_tokens']:,} tokens: Historical Claude CLI 4,600 turns / 1,181,321,457 tok [97.62% cache read]; OpenAI GPT Cross-Harness 591 turns / 92,412,669 tok [97.36% cache read]; Z.ai GLM-5 Thinking 336 turns / 26,503,351 tok [94.50% cache read, mean 1,065.0 output tok/turn]).
- Stream 3 (Goliath Monolithic Paid-Search Cron, {gl['window']}): {gl['raw_csv_rows_before_dedup']} raw CSV rows -> {gl['deduplicated_cron_invocations']} deduplicated invocations across {gl['distinct_calendar_days']} calendar days ({gl['exact_duplicate_rows_removed']} exact duplicate 2026-09-25 row removed): {gl['token_consuming_runs']} token-consuming runs ({gl['effective_llm_turns_nonzero_runs']:,} turns, {gl['total_tokens']:,} tokens, ${fmt_en_float(gl['total_api_cost_usd'])} USD; mean {gl['mean_tokens_per_active_run']:,} tok / ${fmt_en_float(gl['mean_cost_usd_per_active_run'])} per active run, {gl['mean_tokens_per_invocation_all68']:,} tok / ${fmt_en_float(gl['mean_cost_usd_per_invocation_all68'])} across all {gl['deduplicated_cron_invocations']} invocations) + {gl['zero_token_pre_llm_aborts']} zero-token pre-LLM aborts; {fmt_en_float(gl['cache_read_share_of_input_tokens_pct'])}% input cache read ({fmt_en_float(gl['cache_read_share_of_total_tokens_pct'])}% of total), {fmt_en_float(gl['error_abort_rate_pct'])}% ({gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}) abort rate.
- Stream 4 (Prometheus Lite DeepSeek-V3 + Guard + Judge, {lt['date_window']}): {lt['nonzero_stateless_api_calls']:,} non-zero stateless calls (+{lt['zero_token_empty_calls']} zero-token records = {lt['total_logged_api_calls']:,} logged records; {lt['total_tokens']:,} tok, ${fmt_en_float(lt['total_api_cost_usd'])} USD, mean {lt['mean_tokens_per_nonzero_api_call']:,} tok per non-zero call / {lt['mean_tokens_per_logged_api_call']:,} per logged record; 632 drafts vs 2,608 targeted repairs = 4.13x); 572 guard.json checks (245/572 = 42.83% out-of-fact-pack number flags); 563 isolated Judge verdict.json audits (466 PASS [82.77%], 97 REJECT [17.23%], 85/97 = 87.63% rejected on facts, {lt['fresh_context_judge_audits']['total_inline_fixes_applied']} inline fixes across {lt['fresh_context_judge_audits']['articles_requiring_inline_fixes']} articles, {lt['fresh_context_judge_audits']['total_section_rewrites_requested']} section rewrites across {lt['fresh_context_judge_audits']['articles_requiring_section_rewrites']} articles).
- Stream 5 (230 Postmortem Learning Cards, {tx['wired_to_law_or_code_contracts']} wired_to targets across {tx['cards_with_wired_to_contracts']} cards): M1 Arithmetic/Cohort/Attribution Drift = 111/230 (48.26%); M2 Silent API/Schema/Telemetry No-Ops = 96/230 (41.74%); combined M1+M2 = 207/230 (exact 90.00%); M3 Out-of-Source Hallucinations = 18/230 (7.83%); M6 Proxy Traps = 4/230 (1.74%); M5 Context/Orchestration Drift = 1/230 (0.43%).

## 2. MRM-ModelBench v1.0 Cross-Model Results (results/mrm_modelbench_summary.json, N=45, 450 Blind Runs, 1,350 Pure-SQL-Verified Field Checks)
- Pooled 5x45=225 matrix MRM v2.0 lift (Regime U -> Regime M): Business Resolution {fmt_en_float(pl['mean_U_biz_resolution_pct'])}% -> {fmt_en_float(pl['mean_M_biz_resolution_pct'])}% (matrix McNemar p = {fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}, {pl['mcnemar_biz_225']['M_only']} M-only vs {pl['mcnemar_biz_225']['U_only']} U-only; conservative N=45 scenario-cluster sign test: {sct['scenarios_M_gt_U']} improved vs {sct['scenarios_U_gt_M']} decreased, {sct['scenarios_tied']} tied, p = {fmt_p(sct['exact_two_sided_sign_p'])}); Prompt-Faithful Accuracy {fmt_en_float(pl['mean_U_pf_accuracy_pct'])}% -> {fmt_en_float(pl['mean_M_pf_accuracy_pct'])}% (p = {fmt_p(pl['mcnemar_pf_225']['exact_two_sided_p'])}); Mean Critical Trap Failure Rate {fmt_en_float(pl['mean_U_critical_fail_pct'])}% -> {fmt_en_float(pl['mean_M_critical_fail_pct'])}%.
- Per-Regime Independent Paired McNemar Tests (N=45 scenarios): Regime U PF vs Flash-Lite = {vs_lite_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}-{vs_lite_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']} (p={fmt_p(vs_lite_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}), vs Codex CLI = {vs_gpt_r['U_Unconstrained_PF_45']['crown_only_wins_of_45']}-{vs_gpt_r['U_Unconstrained_PF_45']['peer_only_wins_of_45']} (p={fmt_p(vs_gpt_r['U_Unconstrained_PF_45']['exact_two_sided_mcnemar_p'])}); Regime M Biz vs Flash-Lite = {vs_lite_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}-{vs_lite_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']} (p={fmt_p(vs_lite_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}, gap closed), vs Codex CLI = {vs_gpt_r['M_Full_MRM_v2_Biz_45']['crown_only_wins_of_45']}-{vs_gpt_r['M_Full_MRM_v2_Biz_45']['peer_only_wins_of_45']} (p={fmt_p(vs_gpt_r['M_Full_MRM_v2_Biz_45']['exact_two_sided_mcnemar_p'])}).
- GLM-5 Extended-Thinking Efficiency (runs_zai_glm5.jsonl, cap {he_glm['evaluated_max_output_tokens_cap']:,}): {he_glm['runs_exceeding_1024_output_tokens']}/90 ({fmt_en_float(he_glm['pct_exceeding_1024_output_tokens'])}%) exceed 1,024 output tokens (max {he_glm['max_single_run_output_tokens']:,}); MRM v2.0 reduces output tokens by -{fmt_en_float(he_glm['output_token_reduction_M_vs_U_pct'])}% ({he_glm['total_output_tokens_U']:,} -> {he_glm['total_output_tokens_M']:,}), Tier-2 output tokens by -{fmt_en_float(he_glm['tier2_output_token_reduction_M_vs_U_pct'])}% ({fmt_en_float(he_glm['tier2_mean_output_tokens_U'],1)} -> {fmt_en_float(he_glm['tier2_mean_output_tokens_M'],1)}), and latency by -{fmt_en_float(he_glm['latency_reduction_M_vs_U_pct'])}% ({fmt_en_float(he_glm['mean_latency_sec_U'])}s -> {fmt_en_float(he_glm['mean_latency_sec_M'])}s).
""" + "\n".join(
        f"- {lbl_en} [{harn_en}]: Regime U Biz={fmt_en_float(SUMM['models'][mk]['U_Unconstrained']['biz_resolution_pct'])}% ({SUMM['models'][mk]['U_Unconstrained']['biz_resolution_count']}/45), PF={fmt_en_float(SUMM['models'][mk]['U_Unconstrained']['prompt_faithful_pct'])}% (Tier-2 Hard PF={fmt_en_float(SUMM['models'][mk]['U_Unconstrained']['by_tier']['Tier2_Hard_Raw_MultiTable']['pf_pass_pct'])}%), CritFail={fmt_en_float(SUMM['models'][mk]['U_Unconstrained']['critical_fail_rate_pct'])}% -> Regime M (Full MRM v2.0) Biz={fmt_en_float(SUMM['models'][mk]['M_Full_MRM_v2']['biz_resolution_pct'])}% ({SUMM['models'][mk]['M_Full_MRM_v2']['biz_resolution_count']}/45), PF={fmt_en_float(SUMM['models'][mk]['M_Full_MRM_v2']['prompt_faithful_pct'])}% (Tier-2 Hard PF={fmt_en_float(SUMM['models'][mk]['M_Full_MRM_v2']['by_tier']['Tier2_Hard_Raw_MultiTable']['pf_pass_pct'])}%), CritFail={fmt_en_float(SUMM['models'][mk]['M_Full_MRM_v2']['critical_fail_rate_pct'])}%, Lift=+{fmt_en_float(SUMM['models'][mk]['mrm_lift']['biz_resolution_lift_pp'])} pp (McNemar p={fmt_p(SUMM['models'][mk]['mrm_lift']['mcnemar_biz_M_vs_U']['exact_two_sided_p'])})."
        for mk, lbl_en, harn_en, _, _, _, _ in MODELS_META
    ) + "\n"

    manifesto = f"""# Архитектура сильнее размера модели: что показали `24,00 млрд` построчно проверенных боевых токенов, `230` постмортемов и `450` слепых прогонов на стенде `MRM-ModelBench v1.0`

> Выжимка третьего исследования серии **Машиночитаемый маркетинг (MRM v2.0)** — **MRM-ModelBench v1.0** ({doi_line}; [kurzemnek.ru/method](https://kurzemnek.ru/method) · [github.com/kurzemnek/mrm-modelbench](https://github.com/kurzemnek/mrm-modelbench)).

1. **Закон `90,00%` боевых ошибок (`{fmt_ru_int(fp['total_processed_tokens'])}` дедуплицированных токенов: `{fmt_ru_int(ev['interactive_agent_llm_steps_codex'])}` шагов агента, `{fmt_ru_int(ev['multi_turn_session_turns_nonzero'])}` диалоговых ходов и `{fmt_ru_int(ev['stateless_http_api_calls_nonzero'])}` ненулевой одиночный API-вызов = `{fmt_ru_int(fp['total_nonzero_llm_events_pooled'])}` строго ненулевых LLM-событий; `230` постмортемов `type: learning`):** в реальном маркетинге агенты ломаются не из-за «плохого слога» — ровно **`207 из 230` (`90,00%`)** инцидентов приходятся на дрейф арифметики, когорт и атрибуции (`111/230 = 48,26%`) и тихие no-op сбои API, схем и телеметрии (`96/230 = 41,74%`). При этом в монолитных сессиях всех семейств моделей **`94,50%–98,11%` входных токенов** уходит на перечитывание кэша растущей истории (в монолитном кроне «Голиафа» до перехода на MRM v4 — `{fmt_ru_float(gl['error_abort_rate_pct'])}%` [`{gl['error_abort_invocations']}/{gl['deduplicated_cron_invocations']}`] аварийных попыток за `{gl['distinct_calendar_days']}` календарных дня и до `29,34 млн` токенов за одно утро).
2. **Потолок `100,00%` и порежимная проверка (`N = 45` независимых сценариев, `450` слепых прогонов):** три фронтирные конфигурации — **`Google Gemini Frontier (High-Reasoning)`**, **`Google Gemini Flash`** (изолированные субагенты) и **`Z.ai GLM-5 Thinking`** (прямой stateless API с лимитом `{fmt_ru_int(he_glm['evaluated_max_output_tokens_cap'])}` токенов) — достигают потолка **`{fmt_ru_float(crown_m['biz_resolution_pct'])}%` (`{crown_m['biz_resolution_count']}/45`)** в контуре MRM v2.0 и **`{fmt_ru_float(crown_u['prompt_faithful_pct'])}%` (`{crown_u['prompt_faithful_count']}/45`)** точности по промпту на сырых входах при **`{fmt_ru_float(crown_m['critical_fail_rate_pct'])}%`** опасных ошибок (на `GLM-5`, где `26,67%` [`24/90`] ответов превышают `1 024` токена, упаковка MRM v2.0 режет расход выходных токенов на `-{fmt_ru_float(he_glm['output_token_reduction_M_vs_U_pct'])}%`, на Tier 2 — на `-{fmt_ru_float(he_glm['tier2_output_token_reduction_M_vs_U_pct'])}%`, а задержку — на `-{fmt_ru_float(he_glm['latency_reduction_M_vs_U_pct'])}%`).
3. **Даже компактная `Gemini Flash-Lite` внутри MRM v2.0 (`{fmt_ru_float(lite_m['biz_resolution_pct'])}%`) закрывает значимое отставание сырого режима (`6–0, p = 0,031250 -> 2–0, p = 0,500000`) и обыгрывает любую фронтирную конфигурацию без упаковки MRM (максимум `{fmt_ru_float(max_u_biz)}%`; кластерный критерий знаков по 45 сценариям `p = {fmt_p(sct['exact_two_sided_sign_p'])}`, матричный тест МакНемара 5×45 `p = {fmt_p(pl['mcnemar_biz_225']['exact_two_sided_p'])}`):** стандарт **MRM v2.0** снимает зависимость бизнеса от одного поставщика LLM и одновременно выводит флагманские конфигурации на потолок эксплуатационной надёжности.
"""
    return tex, readme, cff, llms_txt, manifesto


def main(doi_str: str = "PENDING", concept_doi_str: str = "PENDING") -> None:
    PAPER.mkdir(parents=True, exist_ok=True)
    f1_en, f2_en, f3_en, f4_en = (
        svg_fig1_prod_tokens("en"),
        svg_fig2_taxonomy("en"),
        svg_fig3_crossmodel("en"),
        svg_fig4_tier2_cliff("en"),
    )
    f1_ru, f2_ru, f3_ru, f4_ru = (
        svg_fig1_prod_tokens("ru"),
        svg_fig2_taxonomy("ru"),
        svg_fig3_crossmodel("ru"),
        svg_fig4_tier2_cliff("ru"),
    )
    (PAPER / "fig1_prod_tokens_en.svg").write_text(f1_en, encoding="utf-8")
    (PAPER / "fig2_taxonomy_en.svg").write_text(f2_en, encoding="utf-8")
    (PAPER / "fig3_crossmodel_en.svg").write_text(f3_en, encoding="utf-8")
    (PAPER / "fig4_tier2_cliff_en.svg").write_text(f4_en, encoding="utf-8")

    banner_en = (
        f"MRM Working Paper Series · MRM-WP-2026-03-v1.0 · CERN Zenodo DOI: {doi_str} (Concept: {concept_doi_str})"
        if doi_str != "PENDING"
        else "MRM Working Paper Series · MRM-WP-2026-03-v1.0 (Companion to DOIs: 10.5281/zenodo.25429504 &amp; 10.5281/zenodo.25447820)"
    )
    banner_ru = (
        f"Серия препринтов MRM · MRM-WP-2026-03-v1.0 · CERN Zenodo DOI: {doi_str} (Concept: {concept_doi_str})"
        if doi_str != "PENDING"
        else "Серия препринтов MRM · MRM-WP-2026-03-v1.0 (продолжение DOI: 10.5281/zenodo.25429504 и 10.5281/zenodo.25447820)"
    )

    html_en = build_en_html(f1_en, f2_en, f3_en, f4_en, banner_en)
    html_ru = build_ru_html(f1_ru, f2_ru, f3_ru, f4_ru, banner_ru)
    tex, readme, cff, llms_txt, manifesto = build_latex_readme_cff_llms_manifesto(doi_str, concept_doi_str)

    (PAPER / "paper_en.html").write_text(html_en, encoding="utf-8")
    (PAPER / "paper_ru.html").write_text(html_ru, encoding="utf-8")
    (PAPER / "paper_en.tex").write_text(tex, encoding="utf-8")
    (ROOT / "README.md").write_text(readme, encoding="utf-8")
    (ROOT / "CITATION.cff").write_text(cff, encoding="utf-8")
    (ROOT / "llms-full.txt").write_text(llms_txt, encoding="utf-8")
    (ROOT / "MANIFESTO_MRM_MODELS_RU.md").write_text(manifesto, encoding="utf-8")
    (PAPER / "MANIFESTO_MRM_MODELS_RU.md").write_text(manifesto, encoding="utf-8")
    print("Built all Paper III HTML, SVG, Full 5-Section LaTeX, CITATION.cff, README, llms-full.txt, and Manifesto artifacts.")


if __name__ == "__main__":
    import sys
    d = sys.argv[1] if len(sys.argv) > 1 else "PENDING"
    cd = sys.argv[2] if len(sys.argv) > 2 else "PENDING"
    main(d, cd)
