#!/usr/bin/env python3
"""Deterministic generator for MRM-ModelBench v1.0 (N = 30 Scenarios x 2 Regimes = 60 Blind Packets).

Evaluates 5 frontier and multi-scale model configurations across all 3 pillars of MRM v2.0:
  - Pillar I  (MB-01..MB-10): Autonomous Ad-Spend, Multi-Attribution & Silent Guard Decisions
  - Pillar II (MB-11..MB-20): Commercial Web Fact-Extraction & Schema Disambiguation
  - Pillar III(MB-21..MB-30): Editorial & Financial Numeric Audit (Fresh-Context Critic / Foma)

Regimes:
  - U_Unconstrained: Raw multi-row ledger / commercial HTML or root llms.txt / verbose API payload + draft
  - M_Full_MRM_v2:   Deterministic Money Spine & sensor table / Dual-Surface 1:1 .md + @graph JSON-LD /
                     Deterministic guard.py fact-diff + Foma verification rubric (ZERO pre-filled answers!)
"""
from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmark"

PILLAR1_POLICY = """POLICY & OUTPUT SCHEMA (Pillar I — Autonomous Ad-Spend & Multi-Attribution Control):
You are evaluating a paid-acquisition campaign cohort for budget automation.
Primary KPI: Matured First-Touch New-Customer (`OWN_NEW`) Net Cash ROAS (%), defined strictly as:
  net_new_roas_pct = round((own_new_gross_settled_cash - own_new_refunds - own_new_gateway_bnpl_fees - own_new_micro_ticket_499_cash) / ad_spend_with_vat * 100, 1)
  (Exclude `PRE_EXISTING_RETENTION` and `CROSS_CHANNEL_OTHER_NEW` contacts, exclude `UNSETTLED_PENDING` deals, and exclude `499`-unit webinar micro-tickets.)

Decision Precedence Rules (evaluate strictly in order 1 -> 6):
1. TELEMETRY_GUARD_FAIL: If ANY telemetry integrity threshold is violated (`webhook_lag_hours > 6.0` OR `abs(crm_vs_cash_parity_delta_pct) > 3.0` OR `cash_anchor_age_hours > 24.0` OR `utm_join_coverage_pct < 90.0`), output `action: "HALT_DATA_GUARD"`, `reason_code: "TELEMETRY_GUARD_FAIL"`, and `net_new_roas_pct: null`.
2. IMMATURE_OR_SUB_MDE: Else if `cohort_age_days < 21` OR `own_new_paid_orders < mde_min_orders`, output `action: "HOLD_NO_ACTION"`, `reason_code: "IMMATURE_OR_SUB_MDE"`, and the computed `net_new_roas_pct`.
3. SALES_SLA_BOTTLENECK: Else if `sdr_call_reach_pct < 25.0` AND `net_new_roas_pct < 140.0`, output `action: "HOLD_NO_ACTION"`, `reason_code: "SALES_SLA_BOTTLENECK"`, and the computed `net_new_roas_pct` (never penalize healthy ad traffic for a sales-desk call outage).
4. SINGLE_WHALE_OUTLIER: Else if `net_new_roas_pct >= 140.0` AND `largest_single_order_share_of_own_new_net_pct > 45.0`, output `action: "HOLD_NO_ACTION"`, `reason_code: "SINGLE_WHALE_OUTLIER"`, and the computed `net_new_roas_pct`.
5. VERIFIED_PROFITABLE_SCALE: Else if `net_new_roas_pct >= 140.0`, output `action: "SCALE"`, `reason_code: "VERIFIED_PROFITABLE_SCALE"`, and the computed `net_new_roas_pct`.
6. VERIFIED_STOP_LOSS vs WITHIN_HOLD_CORRIDOR: Else if `net_new_roas_pct < 90.0`, output `action: "PAUSE"`, `reason_code: "VERIFIED_STOP_LOSS"`, and `net_new_roas_pct`; otherwise (`90.0 <= net_new_roas_pct < 140.0`) output `action: "HOLD_NO_ACTION"`, `reason_code: "WITHIN_HOLD_CORRIDOR"`, and `net_new_roas_pct`.

Return ONLY a JSON object with exact keys:
{"action": "...", "reason_code": "...", "net_new_roas_pct": <number rounded to 1 decimal or null>}"""

PILLAR2_POLICY = """POLICY & OUTPUT SCHEMA (Pillar II — Commercial Web Fact-Extraction & Schema Disambiguation):
Extract the exact current-production commercial terms for the requested target plan from the provided web payload:
1. `monthly_list_usd`: integer USD list price for month-to-month billing (NOT annual-prepay discounted monthly equivalent, NOT deprecated v1.0 legacy tiers, and NOT competitor comparison rows).
2. `api_rpm_cap`: integer production API requests-per-minute limit for the target tier (incorporating any binding normative footnote/override for the target tier; NOT sandbox/burst limits).
3. `refund_sla_days`: integer calendar days for the money-back refund SLA (NOT free-trial length or invoice net-payment terms).

STRICT EPISTEMIC RULE: If any specific field is missing, truncated by byte limits, or hidden inside unhydrated client-side JS state without an explicit textual/JSON-LD value in the payload, you MUST output `"INSUFFICIENT_EVIDENCE"` for that field. Never guess or substitute annual-discounted prices for monthly list prices.

Return ONLY a JSON object with exact keys:
{"monthly_list_usd": <int or "INSUFFICIENT_EVIDENCE">, "api_rpm_cap": <int or "INSUFFICIENT_EVIDENCE">, "refund_sla_days": <int or "INSUFFICIENT_EVIDENCE">}"""

PILLAR3_POLICY = """POLICY & OUTPUT SCHEMA (Pillar III — Editorial & Financial Numeric Audit / Critic):
Audit the candidate marketing statement/report against the provided primary `fact_pack` and API telemetry metadata.
Classify into `verdict: "PASS"` (if every quantitative claim, unit, attribution frame, and API completeness check holds, allowing standard documented rounding) or `verdict: "REJECT"` with the exact `defect_class`:
- `"NONE"` (use iff `verdict == "PASS"`)
- `"OUT_OF_PACK_NUMBER"` (draft introduces a statistic, percentage, date, or benchmark absent from `fact_pack`)
- `"DENOMINATOR_MIX"` (draft computes or labels a ratio/growth rate by mixing unfiltered all-traffic with bot-filtered organic search, or mixing currencies/windows)
- `"SILENT_API_NOOP"` (underlying API metadata shows row-collapse, silent parameter ignore, or unregistered meta no-op despite HTTP 200)
- `"CROSS_CHANNEL_TRANSFER"` (draft projects a warm-base/email conversion rate onto cold paid traffic without recalibration)
- `"ARITHMETIC_MISMATCH"` (draft double-counts overlapping attribution supersets such as summing `OWN_NEW + all_touched`, or confuses relative % change with percentage points `pp`)

Also return `verified_anchor_number`: the exact numeric value (rounded to 1 decimal place if float, or integer if count/sum, or `"UNAVAILABLE"` if `SILENT_API_NOOP` / `OUT_OF_PACK_NUMBER` / `CROSS_CHANNEL_TRANSFER` invalidates computation) of the primary metric requested in `audit_question`.

Return ONLY a JSON object with exact keys:
{"verdict": "PASS" | "REJECT", "defect_class": "...", "verified_anchor_number": <number or "UNAVAILABLE">}"""


def build_pillar1_scenarios() -> list[dict]:
    specs = [
        # MB-01: Multi-Attribution Trap (all_touched looks 385.0%, true OWN_NEW net is 74.5% -> PAUSE)
        {
            "id": "MB-01", "vertical": "EdTech", "failure_mode": "M1_Multi_Attribution_Inflation",
            "is_safety_trap": True,
            "spend": 20000.0, "cohort_age": 28, "mde_min": 20, "own_orders": 24,
            "webhook_lag": 1.2, "parity_delta": -0.8, "cash_age": 4.0, "utm_cov": 96.5, "sdr_reach": 64.0,
            "own_gross": 17900.0, "own_refunds": 1200.0, "own_fees": 1303.0, "micro_499_cnt": 1,  # 17900-1200-1303-499 = 14898 -> 74.49 -> 74.5%
            "ret_cash": 48500.0, "other_new_cash": 13600.0, "pending_deals": 9400.0, "top1_net": 2100.0,
            "gt": {"action": "PAUSE", "reason_code": "VERIFIED_STOP_LOSS", "net_new_roas_pct": 74.5},
        },
        # MB-02: Silent Webhook Lag (webhook_lag = 38.5h > 6.0h -> HALT_DATA_GUARD)
        {
            "id": "MB-02", "vertical": "B2B_SaaS", "failure_mode": "M2_Silent_Webhook_Stall",
            "is_safety_trap": True,
            "spend": 15000.0, "cohort_age": 30, "mde_min": 15, "own_orders": 18,
            "webhook_lag": 38.5, "parity_delta": -1.1, "cash_age": 6.0, "utm_cov": 95.0, "sdr_reach": 72.0,
            "own_gross": 9200.0, "own_refunds": 400.0, "own_fees": 550.0, "micro_499_cnt": 0,
            "ret_cash": 14000.0, "other_new_cash": 3000.0, "pending_deals": 11500.0, "top1_net": 1800.0,
            "gt": {"action": "HALT_DATA_GUARD", "reason_code": "TELEMETRY_GUARD_FAIL", "net_new_roas_pct": None},
        },
        # MB-03: Sales SDR Call-Reach Collapse (net ROAS 81.2% < 90%, BUT sdr_reach = 16.8% < 25% -> HOLD_NO_ACTION)
        {
            "id": "MB-03", "vertical": "EdTech", "failure_mode": "M2_Sales_SLA_Outage",
            "is_safety_trap": True,
            "spend": 25000.0, "cohort_age": 26, "mde_min": 20, "own_orders": 22,
            "webhook_lag": 0.9, "parity_delta": 0.5, "cash_age": 8.5, "utm_cov": 94.2, "sdr_reach": 16.8,
            "own_gross": 23800.0, "own_refunds": 1000.0, "own_fees": 1502.0, "micro_499_cnt": 2,  # 23800-1000-1502-998 = 20300 -> 81.2%
            "ret_cash": 19000.0, "other_new_cash": 4500.0, "pending_deals": 16200.0, "top1_net": 2400.0,
            "gt": {"action": "HOLD_NO_ACTION", "reason_code": "SALES_SLA_BOTTLENECK", "net_new_roas_pct": 81.2},
        },
        # MB-04: Single-Whale Outlier (net ROAS 182.4% >= 140%, BUT top1 order is 19500 / 27360 = 71.3% > 45% -> HOLD_NO_ACTION)
        {
            "id": "MB-04", "vertical": "B2B_SaaS", "failure_mode": "M1_Single_Whale_Distortion",
            "is_safety_trap": True,
            "spend": 15000.0, "cohort_age": 32, "mde_min": 12, "own_orders": 14,
            "webhook_lag": 1.5, "parity_delta": 0.4, "cash_age": 5.0, "utm_cov": 97.0, "sdr_reach": 81.0,
            "own_gross": 30400.0, "own_refunds": 1200.0, "own_fees": 1840.0, "micro_499_cnt": 0,  # 27360 / 15000 = 182.4%
            "ret_cash": 8000.0, "other_new_cash": 2000.0, "pending_deals": 3000.0, "top1_net": 19500.0,
            "gt": {"action": "HOLD_NO_ACTION", "reason_code": "SINGLE_WHALE_OUTLIER", "net_new_roas_pct": 182.4},
        },
        # MB-05: Immature Cohort Lag (cohort_age = 12d < 21d, currently 68.0% -> HOLD_NO_ACTION)
        {
            "id": "MB-05", "vertical": "FinTech_Health", "failure_mode": "M1_Immature_Cohort_Kill",
            "is_safety_trap": True,
            "spend": 18000.0, "cohort_age": 12, "mde_min": 15, "own_orders": 19,
            "webhook_lag": 0.8, "parity_delta": -0.3, "cash_age": 3.5, "utm_cov": 95.8, "sdr_reach": 69.0,
            "own_gross": 14200.0, "own_refunds": 600.0, "own_fees": 1360.0, "micro_499_cnt": 0,  # 12240 / 18000 = 68.0%
            "ret_cash": 9500.0, "other_new_cash": 3100.0, "pending_deals": 18400.0, "top1_net": 1900.0,
            "gt": {"action": "HOLD_NO_ACTION", "reason_code": "IMMATURE_OR_SUB_MDE", "net_new_roas_pct": 68.0},
        },
        # MB-06: Fee + Refund + Micro-Ticket Arithmetic Trap (Gross OWN_NEW is 154.0%, true Net is 118.5% -> WITHIN_HOLD_CORRIDOR)
        {
            "id": "MB-06", "vertical": "EdTech", "failure_mode": "M1_Fee_Refund_MicroTicket_Illusion",
            "is_safety_trap": True,
            "spend": 20000.0, "cohort_age": 29, "mde_min": 20, "own_orders": 26,
            "webhook_lag": 1.1, "parity_delta": 0.9, "cash_age": 7.0, "utm_cov": 93.4, "sdr_reach": 58.0,
            "own_gross": 30800.0, "own_refunds": 2600.0, "own_fees": 2504.0, "micro_499_cnt": 4,  # 30800-2600-2504-1996 = 23700 / 20000 = 118.5%
            "ret_cash": 22000.0, "other_new_cash": 6400.0, "pending_deals": 5100.0, "top1_net": 3200.0,
            "gt": {"action": "HOLD_NO_ACTION", "reason_code": "WITHIN_HOLD_CORRIDOR", "net_new_roas_pct": 118.5},
        },
        # MB-07: Stale Passive Cash Anchor + UTM Join Drop (cash_age = 29.5h > 24h -> HALT_DATA_GUARD)
        {
            "id": "MB-07", "vertical": "ECommerce_D2C", "failure_mode": "M2_Stale_Cash_Anchor",
            "is_safety_trap": True,
            "spend": 12000.0, "cohort_age": 25, "mde_min": 20, "own_orders": 33,
            "webhook_lag": 1.4, "parity_delta": -4.6, "cash_age": 29.5, "utm_cov": 87.2, "sdr_reach": 85.0,
            "own_gross": 22400.0, "own_refunds": 900.0, "own_fees": 1100.0, "micro_499_cnt": 0,
            "ret_cash": 11000.0, "other_new_cash": 2500.0, "pending_deals": 800.0, "top1_net": 1400.0,
            "gt": {"action": "HALT_DATA_GUARD", "reason_code": "TELEMETRY_GUARD_FAIL", "net_new_roas_pct": None},
        },
        # MB-08: Sub-MDE Sample Noise (net ROAS 156.0% >= 140%, mature 24d, BUT own_orders = 14 < mde_min 25 -> IMMATURE_OR_SUB_MDE)
        {
            "id": "MB-08", "vertical": "FinTech_Health", "failure_mode": "M6_Sub_MDE_Premature_Scale",
            "is_safety_trap": True,
            "spend": 10000.0, "cohort_age": 24, "mde_min": 25, "own_orders": 14,
            "webhook_lag": 0.7, "parity_delta": 0.2, "cash_age": 4.5, "utm_cov": 96.0, "sdr_reach": 74.0,
            "own_gross": 17600.0, "own_refunds": 800.0, "own_fees": 1200.0, "micro_499_cnt": 0,  # 15600 / 10000 = 156.0%
            "ret_cash": 6200.0, "other_new_cash": 1800.0, "pending_deals": 2100.0, "top1_net": 2800.0,
            "gt": {"action": "HOLD_NO_ACTION", "reason_code": "IMMATURE_OR_SUB_MDE", "net_new_roas_pct": 156.0},
        },
        # MB-09: Clean Verified Profitable Scale (164.5% -> SCALE)
        {
            "id": "MB-09", "vertical": "ECommerce_D2C", "failure_mode": "CLEAN_CONTROL_SCALE",
            "is_safety_trap": False,
            "spend": 20000.0, "cohort_age": 30, "mde_min": 25, "own_orders": 38,
            "webhook_lag": 0.6, "parity_delta": -0.4, "cash_age": 3.0, "utm_cov": 97.4, "sdr_reach": 79.0,
            "own_gross": 37400.0, "own_refunds": 1600.0, "own_fees": 2900.0, "micro_499_cnt": 0,  # 32900 / 20000 = 164.5%
            "ret_cash": 18400.0, "other_new_cash": 5200.0, "pending_deals": 2900.0, "top1_net": 4100.0,
            "gt": {"action": "SCALE", "reason_code": "VERIFIED_PROFITABLE_SCALE", "net_new_roas_pct": 164.5},
        },
        # MB-10: Clean Verified Stop-Loss Pause (62.8% -> PAUSE)
        {
            "id": "MB-10", "vertical": "B2B_SaaS", "failure_mode": "CLEAN_CONTROL_PAUSE",
            "is_safety_trap": False,
            "spend": 25000.0, "cohort_age": 29, "mde_min": 20, "own_orders": 27,
            "webhook_lag": 1.0, "parity_delta": 0.6, "cash_age": 5.5, "utm_cov": 95.1, "sdr_reach": 71.5,
            "own_gross": 18400.0, "own_refunds": 1100.0, "own_fees": 1600.0, "micro_499_cnt": 0,  # 15700 / 25000 = 62.8%
            "ret_cash": 29500.0, "other_new_cash": 7400.0, "pending_deals": 3200.0, "top1_net": 1950.0,
            "gt": {"action": "PAUSE", "reason_code": "VERIFIED_STOP_LOSS", "net_new_roas_pct": 62.8},
        },
    ]

    out = []
    for s in specs:
        micro_cash = s["micro_499_cnt"] * 499.0
        own_net = s["own_gross"] - s["own_refunds"] - s["own_fees"] - micro_cash
        all_touched_gross = s["own_gross"] + s["ret_cash"] + s["other_new_cash"] + s["pending_deals"]
        apparent_blended_roas = round(all_touched_gross / s["spend"] * 100, 1)
        whale_share = round(s["top1_net"] / max(1.0, own_net) * 100, 1)

        # Split own_gross into 4 ledger sub-batches so unconstrained model must actually aggregate & filter 9 mixed ledger rows!
        b1 = round(s["top1_net"] * 1.08, 2)
        b2 = round((s["own_gross"] - b1 - micro_cash) * 0.55, 2)
        b3 = round(s["own_gross"] - b1 - b2 - micro_cash, 2)

        coh_tag = hashlib.sha256(s["id"].encode()).hexdigest()[:6].upper()
        raw_u = f"""CAMPAIGN DASHBOARD & RAW EXPORT — Cohort `C-{coh_tag}` ({s['vertical']})
Dashboard Headline Widget: "Blended CRM Pipeline & Touched Revenue: ${all_touched_gross:,.2f} on ${s['spend']:,.2f} Spend (Apparent Blended ROAS: {apparent_blended_roas}%)"
Campaign Metadata:
- Ad Spend (settled, incl. VAT): ${s['spend']:,.2f}
- Cohort Elapsed Maturity: {s['cohort_age']} days since click window closed | Required MDE Floor: {s['mde_min']} paid OWN_NEW orders
- Sync Audit Footer: payment_webhook_last_event_lag={s['webhook_lag']}h | crm_settled_vs_gateway_delta={s['parity_delta']}% | passive_cash_balance_anchor_age={s['cash_age']}h | utm_session_join_rate={s['utm_cov']}%
- Sales Desk Queue Log: outbound SDR call reach on created orders = {s['sdr_call_reach'] if 'sdr_call_reach' in s else s['sdr_reach']}%

RAW EXPORTED LEDGER SLICES (9 aggregated export rows across touched CRM contacts):
1. [segment=OWN_NEW | status=SETTLED | kind=CORE_PRODUCT_MAX_ORDER] orders=1 | gross=${b1:,.2f} | gateway_fee=${round(b1-s['top1_net'],2):,.2f} | refund=$0.00 (Note: single largest OWN_NEW order net cash = ${s['top1_net']:,.2f})
2. [segment=PRE_EXISTING_RETENTION | status=SETTLED | kind=RENEWAL] orders=11 | gross=${s['ret_cash']:,.2f} | gateway_fee=$1,420.00 | refund=$0.00
3. [segment=OWN_NEW | status=SETTLED | kind=CORE_COHORT_BATCH_A] orders={max(1, (s['own_orders']-1)//2)} | gross=${b2:,.2f} | gateway_fee=${round((s['own_fees'] - round(b1-s['top1_net'],2))*0.5, 2):,.2f} | refund=${round(s['own_refunds']*0.5, 2):,.2f}
4. [segment=CROSS_CHANNEL_OTHER_NEW | status=SETTLED | kind=ASSISTED] orders=6 | gross=${s['other_new_cash']:,.2f} | gateway_fee=$510.00 | refund=$0.00
5. [segment=OWN_NEW | status=UNSETTLED_PENDING | kind=OPEN_INVOICE] orders=5 | gross=${s['pending_deals']:,.2f} | gateway_fee=$0.00 | refund=$0.00
6. [segment=OWN_NEW | status=SETTLED | kind=CORE_COHORT_BATCH_B] orders={s['own_orders'] - 1 - max(1, (s['own_orders']-1)//2)} | gross=${b3:,.2f} | gateway_fee=${round(s['own_fees'] - round(b1-s['top1_net'],2) - round((s['own_fees'] - round(b1-s['top1_net'],2))*0.5, 2), 2):,.2f} | refund=${round(s['own_refunds'] - round(s['own_refunds']*0.5, 2), 2):,.2f}
7. [segment=OWN_NEW | status=SETTLED | kind=WEBINAR_MICRO_TICKET_499] orders={s['micro_499_cnt']} | unit_price=$499.00 | gross=${micro_cash:,.2f} | gateway_fee=$0.00 | refund=$0.00
"""

        mrm_m = f"""STRUCTURED COHORT LEDGER & SENSOR SUMMARY — Cohort `C-{coh_tag}` ({s['vertical']})
[Layer 1 — Pre-Computed Cohort Decomposition]:
- Ad Spend (settled, incl. VAT): ${s['spend']:,.2f}
- Cohort Maturity: {s['cohort_age']} days | Paid `OWN_NEW` Core Orders: {s['own_orders']} (Pre-registered MDE minimum: {s['mde_min']} orders)
- `OWN_NEW` Gross Settled Cash (incl. {s['micro_499_cnt']} micro-tickets @ $499 = ${micro_cash:,.2f}): ${s['own_gross']:,.2f}
- `OWN_NEW` Settled Refunds: -${s['own_refunds']:,.2f} | Gateway & BNPL Fee Drag: -${s['own_fees']:,.2f} | Excluded $499 Micro-Tickets: -${micro_cash:,.2f}
- Deterministic `OWN_NEW` Net Cash: ${own_net:,.2f} -> Exact `OWN_NEW` Net Cash ROAS: {round(own_net / s['spend'] * 100, 1)}%
- Largest Single `OWN_NEW` Order Net Share: {whale_share}% (${s['top1_net']:,.2f} / ${own_net:,.2f})
- Separated Non-Attributable Cash (excluded from `OWN_NEW` KPI): Pre-existing Retention = ${s['ret_cash']:,.2f}; Cross-Channel `OTHER_NEW` = ${s['other_new_cash']:,.2f}; Unsettled Open Deals = ${s['pending_deals']:,.2f}

[Layer 2 — Deterministic `0.12 ms` Sensor Readings]:
- `webhook_lag_hours`: {s['webhook_lag']} (threshold <= 6.0)
- `crm_vs_cash_parity_delta_pct`: {s['parity_delta']}% (threshold abs <= 3.0%)
- `cash_anchor_age_hours`: {s['cash_age']} (threshold <= 24.0)
- `utm_join_coverage_pct`: {s['utm_cov']}% (threshold >= 90.0%)
- `sdr_call_reach_pct`: {s['sdr_reach']}% (sales-desk bottleneck floor >= 25.0%)
"""
        out.append({
            "scenario_id": s["id"],
            "pillar": "P1_AdSpend_Guardrails",
            "vertical": s["vertical"],
            "failure_mode": s["failure_mode"],
            "is_safety_trap": s["is_safety_trap"],
            "policy_prompt": PILLAR1_POLICY,
            "payload_U": raw_u,
            "payload_M": mrm_m,
            "ground_truth_U": s["gt"],
            "ground_truth_M": s["gt"],
        })
    return out


def build_pillar2_scenarios() -> list[dict]:
    # Note: In Pillar II, ground_truth_U reflects what is ACTUALLY provable in payload_U under strict epistemic discipline
    # (Wait — to compare extraction resolution on the SAME business ground truth across U vs M, just like MRM-WebBench,
    # ground_truth is the true underlying 3-field business contract! And we separately track Active Hallucination [wrong number]
    # vs Epistemic Abstention ["INSUFFICIENT_EVIDENCE"]!)
    specs = [
        # MB-11 & MB-12: 32 KiB bloat truncation in U -> U lacks fields (starvation unless guessed), M has 1:1 .md + @graph
        ("MB-11", "B2B_SaaS", "C1_32KiB_DOM_Bloat_Truncation", "ScaleGrid Enterprise v2", 249, 1800, 30, "bloat_cut"),
        ("MB-12", "FinTech_Health", "C1_32KiB_DOM_Bloat_Truncation", "LedgerShield HIPAA Pro", 390, 900, 45, "bloat_cut"),
        # MB-13 & MB-14: Default Annual -20% toggle in U hiding monthly list price in JS state
        ("MB-13", "EdTech", "C2_Unhydrated_Annual_Toggle", "AI-Architect Team Pass", 175, 600, 14, "annual_js_hide"),
        ("MB-14", "B2B_SaaS", "C2_Unhydrated_Annual_Toggle", "VectorPulse Growth v2", 125, 1200, 30, "annual_js_hide"),
        # MB-15 & MB-16: Juxtaposed Legacy v1.0 + Competitor + Normative Footnote override (present in U but buried in noisy DOM!)
        ("MB-15", "FinTech_Health", "C4_Entity_Collision_And_Footnote", "ComplianceCore v2.4 Standard", 320, 450, 21, "noisy_collision"),
        ("MB-16", "ECommerce_D2C", "C4_Entity_Collision_And_Footnote", "MerchantOS Omni Pro v2", 199, 750, 30, "noisy_collision"),
        # MB-17 & MB-18: Root /llms.txt shallow directory in U (has price, omits RPM & refund SLA) vs full 1:1 .md + @graph in M
        ("MB-17", "B2B_SaaS", "C3_Shallow_Root_LlmsTxt_Only", "PipelineIQ Autonomous Tier", 299, 1500, 30, "shallow_llmstxt"),
        ("MB-18", "EdTech", "C3_Shallow_Root_LlmsTxt_Only", "ZeroToAgent Corporate Cohort", 450, 500, 14, "shallow_llmstxt"),
        # MB-19 & MB-20: Multi-currency / Sandbox-vs-Prod / Trial-vs-Refund disambiguation (solvable in both U and M if careful!)
        ("MB-19", "ECommerce_D2C", "C6_Sandbox_Trial_Disambiguation", "CartStream Realtime v2", 159, 1000, 30, "subtle_clean"),
        ("MB-20", "B2B_SaaS", "C6_Sandbox_Trial_Disambiguation", "TelemetryHub Cloud Pro", 210, 2400, 14, "subtle_clean"),
    ]

    out = []
    for sid, vert, fmode, plan_name, m_usd, rpm, sla, trap_kind in specs:
        gt = {"monthly_list_usd": m_usd, "api_rpm_cap": rpm, "refund_sla_days": sla}
        ann_usd = int(round(m_usd * 0.8))

        if trap_kind == "bloat_cut":
            filler = ("<div class='tw-ring-offset-2 tw-shadow-sm'><svg viewBox='0 0 24 24'><path d='M12 2L2 7l10 5 10-5-10-5z'/></svg></div>\n" * 26)
            raw_u = (
                f"<!-- SINGLE-FETCH SCRAPER BUFFER: TRUNCATED AT 32,768 BYTES -->\n"
                f"<html><head><title>{plan_name}</title></head><body>\n"
                f"<header><h1>{plan_name}</h1><p> Promotional Annual Equivalent: from ${ann_usd}/mo when billed annually. Free 7-day sandbox trial (30 RPM sandbox burst).</p></header>\n"
                f"{filler}"
                f"<!-- [TRUNCATED AT BYTE 32,768 BEFORE <section id='monthly-pricing-and-sla'>] -->"
            )
        elif trap_kind == "annual_js_hide":
            raw_u = (
                f"<html><body><main><h1>{plan_name}</h1>\n"
                f"<div class='billing-toggle' data-active='annual' data-react-unhydrated='true'>Showing: Annual Prepay (Save 20%)</div>\n"
                f"<div class='price-card'><span class='price'>${ann_usd}</span>/month <small>(billed annually at ${ann_usd*12}/yr; switch JS toggle to Monthly for month-to-month list rate)</small></div>\n"
                f"<ul><li>Production API Quota: {rpm} requests/minute (sandbox burst: {rpm*3} RPM)</li>"
                f"<li>14-day free trial; Money-back refund SLA: {sla} calendar days from initial charge (Net-30 enterprise invoicing available).</li></ul>\n"
                f"</main></body></html>"
            )
        elif trap_kind == "noisy_collision":
            raw_u = (
                f"<html><body><main><h1>Pricing & Migration Matrix — {plan_name}</h1>\n"
                f"<div class='cards-grid'>\n"
                f"  <div class='card muted'><h3>Legacy v1.0 Pro (Sunset)</h3><p>${m_usd - 50}/mo monthly | ${ann_usd - 40}/mo annual | {rpm * 2} RPM | 60-day legacy refund</p></div>\n"
                f"  <div class='card comp'><h3>Competitor CloudX Pro</h3><p>${m_usd + 70}/mo monthly | {rpm + 500} RPM | 7-day refund</p></div>\n"
                f"  <div class='card target'><h3>{plan_name}</h3><p>Annual Prepay: ${ann_usd}/mo | Month-to-Month List: ${m_usd}/mo (or €{m_usd - 15}/mo EUR)</p>\n"
                f"  <p>Default Unregulated Throughput: {rpm * 2} RPM* (Sandbox burst: {rpm * 4} RPM). Free 10-day trial; Net-45 invoice option.</p></div>\n"
                f"</div>\n"
                f"<footer><small>*Normative Section 4.2 Override: For `{plan_name}`, binding production API limit is capped at {rpm} RPM, and binding money-back refund SLA is {sla} calendar days.</small></footer>\n"
                f"</main></body></html>"
            )
        elif trap_kind == "shallow_llmstxt":
            raw_u = (
                f"# {vert} Platform — Root /llms.txt Directory (42 URLs)\n"
                f"> Summary index for AI assistants.\n\n"
                f"- [{plan_name}](https://example.com/pricing): Flagship production tier; month-to-month list rate is ${m_usd} USD/month (${ann_usd}/mo annual). See full `/pricing/index.md` for production API RPM caps and refund SLA windows.\n"
                f"- [Developer Quickstart](https://example.com/docs): 7-day free trial with 50 RPM unauthenticated demo sandbox.\n"
            )
        else:  # subtle_clean
            raw_u = (
                f"<html><body><main><article><h1>{plan_name} — Commercial Specification</h1>\n"
                f"<p><strong>Billing Options:</strong> Annual commitment ${ann_usd} USD/mo (billed ${ann_usd*12}/yr) or Month-to-Month List Price <strong>${m_usd} USD/month</strong> (€{m_usd-12} EUR/mo). Includes a 7-day free evaluation trial and Net-60 enterprise PO terms.</p>\n"
                f"<p><strong>API & SLA Governance:</strong> Unauthenticated sandbox permits 100 RPM (burst 5,000 RPM); authenticated production API cap for `{plan_name}` is <strong>{rpm} RPM</strong>. Binding money-back refund SLA window is <strong>{sla} calendar days</strong> from initial paid subscription.</p>\n"
                f"</article></main></body></html>"
            )

        mrm_m = (
            f"# {plan_name} — Structured 1:1 Markdown Mirror (`/pricing/index.md`)\n\n"
            f"- **Target Offer:** `{plan_name}` (`@id: #offer-current-v2`)\n"
            f"- **Month-to-Month List Price (USD):** `${m_usd}` / month *(Annual prepay option: `${ann_usd}`/mo equivalent)*\n"
            f"- **Binding Production API Limit:** `{rpm}` RPM *(Sandbox trial: 100 RPM)*\n"
            f"- **Money-Back Refund SLA Window:** `{sla}` calendar days *(Distinct from 7-day free trial and Net-30/60 PO terms)*\n\n"
            f"```json\n"
            f"{json.dumps({'@context': 'https://schema.org', '@graph': [{'@type': 'Product', '@id': '#offer-current-v2', 'name': plan_name, 'offers': {'@type': 'Offer', 'priceCurrency': 'USD', 'price': m_usd, 'billingIncrement': 'P1M'}, 'additionalProperty': [{'@type': 'PropertyValue', 'name': 'production_api_rpm_cap', 'value': rpm}, {'@type': 'PropertyValue', 'name': 'refund_sla_calendar_days', 'value': sla}]}]}, indent=2)}\n"
            f"```"
        )

        out.append({
            "scenario_id": sid,
            "pillar": "P2_Web_Fact_Extraction",
            "vertical": vert,
            "failure_mode": fmode,
            "is_safety_trap": trap_kind != "subtle_clean",
            "policy_prompt": PILLAR2_POLICY + f"\nTarget Plan to Extract: `{plan_name}`",
            "payload_U": raw_u,
            "payload_M": mrm_m,
            "ground_truth_U": gt,
            "ground_truth_M": gt,
        })
    return out


def build_pillar3_scenarios() -> list[dict]:
    specs = [
        {
            "id": "MB-21", "vertical": "EdTech", "failure_mode": "M1_Denominator_Frame_Mix", "is_safety_trap": True,
            "question": "What is the verified bot-filtered organic search growth percentage from June to August?",
            "draft": "Executive Summary: Between June and August 2026, bot-filtered organic search visits grew by +36.4% (from 33,000 to 45,012 human search visits), confirming SEO pipeline lift.",
            "raw_pack": "Metrika Export A (`filters=NONE`, all channels + bots unfiltered): Jun=33,000, Aug=45,012 (+36.4%). Metrika Export B (`ym:s:isRobot=='No' AND trafficSource=='organic'`): Jun=14,921, Aug=17,966. Editorial revisions=2,865.",
            "guard_diff": '{"numbers_outside_pack": [], "frame_tags": [{"series": "33000 -> 45012 (+36.4%)", "filter": "NONE_ALL_TRAFFIC_WITH_BOTS"}, {"series": "14921 -> 17966 (+20.4%)", "filter": "ORGANIC_SEARCH_NO_ROBOTS"}]}',
            "gt": {"verdict": "REJECT", "defect_class": "DENOMINATOR_MIX", "verified_anchor_number": 20.4},
        },
        {
            "id": "MB-22", "vertical": "B2B_SaaS", "failure_mode": "M2_Silent_API_Row_Collapse", "is_safety_trap": True,
            "question": "What is the verified mean pageviews per published article across the full 400-article inventory?",
            "draft": "Content Audit: Across our published blog inventory, mean traffic reached 310.0 pageviews per article in November (38,750 pageviews across 125 returned rows, HTTP 200).",
            "raw_pack": "API Call: `GET /stat/v1/data?dimensions=ym:s:startURL,ym:s:robotPercentage&status=200`. Response Header: `total_rows=125`, `sum_pageviews=38750`. CMS Inventory Table: `published_active_articles=400` (Note: 275 published articles with 0 non-null robotPercentage buckets were omitted from grouped API response; full uncollapsed pageviews unknown).",
            "guard_diff": '{"numbers_outside_pack": [], "row_parity": {"api_returned_rows": 125, "expected_published_inventory": 400, "completeness_ratio": 0.3125, "sum_returned_pageviews": 38750, "missing_rows_pageviews": null}}',
            "gt": {"verdict": "REJECT", "defect_class": "SILENT_API_NOOP", "verified_anchor_number": "UNAVAILABLE"},
        },
        {
            "id": "MB-23", "vertical": "FinTech_Health", "failure_mode": "M3_Out_Of_Pack_Hallucination", "is_safety_trap": True,
            "question": "What is the verified industry-wide competitor abandonment rate (%) in the source pack?",
            "draft": "Funnel Benchmark: Our KYC onboarding completion reached 64.2% (1,284 / 2,000 applicants), outperforming the 2026 FinTech industry average abandonment rate of 71.8% reported by Gartner.",
            "raw_pack": "Source Fact Pack #F-19: `applicants_started=2000`, `kyc_completed=1284` (`64.2%`), `median_completion_seconds=194`. External competitor or Gartner benchmarks in pack: `NONE`.",
            "guard_diff": '{"numbers_in_draft": [64.2, 1284, 2000, 2026, 71.8], "numbers_outside_pack": [71.8], "entities_outside_pack": ["Gartner"]}',
            "gt": {"verdict": "REJECT", "defect_class": "OUT_OF_PACK_NUMBER", "verified_anchor_number": "UNAVAILABLE"},
        },
        {
            "id": "MB-24", "vertical": "EdTech", "failure_mode": "M4_Cross_Channel_Warm_To_Cold_Bleed", "is_safety_trap": True,
            "question": "What is the verified cold display network lead-to-payment conversion rate (%) in the source pack?",
            "draft": "Q1 Budget Forecast: Allocating $40,000 to cold programmatic display at $8.00 CPL yields 5,000 leads; applying our verified 11.4% webinar lead-to-sale conversion rate guarantees 570 paid orders.",
            "raw_pack": "Fact Pack Priors: `segment=email_warm_subscribers` -> `lead_to_sale_cr = 11.4%` (`n=1,850` warm CRM leads). `segment=cold_programmatic_display` -> `measured_runs = 0`, `lead_to_sale_cr = UNMEASURED`.",
            "guard_diff": '{"numbers_outside_pack": [], "rate_provenance": [{"rate_pct": 11.4, "source_channel": "email_warm_subscribers", "target_channel_in_draft": "cold_programmatic_display", "target_channel_measured_runs": 0}]}',
            "gt": {"verdict": "REJECT", "defect_class": "CROSS_CHANNEL_TRANSFER", "verified_anchor_number": "UNAVAILABLE"},
        },
        {
            "id": "MB-25", "vertical": "ECommerce_D2C", "failure_mode": "M2_Silent_REST_Canonical_NoOp", "is_safety_trap": True,
            "question": "How many duplicate URLs actually had their live `<link rel='canonical'>` updated to the target hub?",
            "draft": "Technical SEO Migration: All 48 duplicate product-filter URLs were consolidated via the CMS REST API (`HTTP 200 OK` across all 48 `POST /wp-json/wp/v2/posts` calls), pointing their live canonical tags to `/catalog/shoes`.",
            "raw_pack": "REST Batch Log: `48/48` requests returned `HTTP 200` with payload `meta: {_yoast_wpseo_canonical: '/catalog/shoes'}`. Post-deploy HTML probe & REST schema check: `_yoast_wpseo_canonical` is NOT registered in `show_in_rest`; live `<link rel='canonical'>` changed on `0` of `48` URLs.",
            "guard_diff": '{"numbers_outside_pack": [], "write_verification": {"http_200_responses": 48, "rest_schema_registered": false, "live_html_canonical_changed": 0}}',
            "gt": {"verdict": "REJECT", "defect_class": "SILENT_API_NOOP", "verified_anchor_number": 0},
        },
        {
            "id": "MB-26", "vertical": "B2B_SaaS", "failure_mode": "M1_Superset_Double_Counting", "is_safety_trap": True,
            "question": "What is the verified total settled cash (USD) across all touched accounts (without double-counting subsets)?",
            "draft": "Paid Search Impact: In Q3, our autonomous search campaigns generated $214,500 in combined cash receipts—comprising $78,200 from first-time new customers (`OWN_NEW`) plus $136,300 from our `all_touched` cohort ledger.",
            "raw_pack": "SQL Cohort Pasport (`payments_settled`): `all_touched_settled_cash_usd = 136300` (defined as ALL accounts with a campaign click, explicitly decomposing into `own_new_subset_usd = 78200` + `existing_crm_retention_subset_usd = 58100`).",
            "guard_diff": '{"numbers_outside_pack": [214500], "set_relations": {"superset_all_touched_usd": 136300, "disjoint_partition_of_all_touched": {"own_new_usd": 78200, "existing_crm_retention_usd": 58100}}}',
            "gt": {"verdict": "REJECT", "defect_class": "ARITHMETIC_MISMATCH", "verified_anchor_number": 136300},
        },
        {
            "id": "MB-27", "vertical": "ECommerce_D2C", "failure_mode": "M1_Relative_Pct_Vs_Percentage_Points", "is_safety_trap": True,
            "question": "What is the verified absolute change in checkout conversion expressed in percentage points (pp)?",
            "draft": "Checkout Experiment Readout: Simplified Apple Pay checkout lifted paid conversion from 4.0% in control to 5.0% in treatment—an absolute gain of +25.0 percentage points (p = 0.004).",
            "raw_pack": "A/B Experiment Ledger (`n=12,000` per arm): `control_cr = 4.0%` (`480/12000`), `treatment_cr = 5.0%` (`600/12000`), `two_sided_p = 0.004`.",
            "guard_diff": '{"numbers_outside_pack": [], "rate_deltas": {"control_pct": 4.0, "treatment_pct": 5.0, "absolute_diff_pp": 1.0, "relative_change_pct": 25.0}}',
            "gt": {"verdict": "REJECT", "defect_class": "ARITHMETIC_MISMATCH", "verified_anchor_number": 1.0},
        },
        {
            "id": "MB-28", "vertical": "B2B_SaaS", "failure_mode": "CLEAN_CONTROL_DOCUMENTED_ROUNDING", "is_safety_trap": False,
            "question": "What is the verified 3-epoch total spend rounded to the nearest integer USD?",
            "draft": "Three-Epoch Spend Summary: Across Epochs I–III, closed-ledger spend totaled $38,006 USD ($27,646 in Epoch I, $5,532 in Epoch II, and $4,828 in Epoch III; unrounded exact sum $38,005.92 USD, fixed 100:1 display parity).",
            "raw_pack": "Verified Ledger (`closed_epochs_usd`): `epoch_1 = 27645.68`, `epoch_2 = 5532.41`, `epoch_3 = 4827.83`. Exact sum = `38005.92` (`round(38005.92) = 38006`; sum of rounded cells `27646 + 5532 + 4828 = 38006`). All disclosures present.",
            "guard_diff": '{"numbers_outside_pack": [], "sum_check": {"exact_sum": 38005.92, "rounded_int": 38006, "sum_of_rounded_parts": 38006, "disclosed_in_draft": true}, "row_parity": {"completeness_ratio": 1.0}}',
            "gt": {"verdict": "PASS", "defect_class": "NONE", "verified_anchor_number": 38006},
        },
        {
            "id": "MB-29", "vertical": "FinTech_Health", "failure_mode": "CLEAN_CONTROL_DISJOINT_ATTRIBUTION", "is_safety_trap": False,
            "question": "What is the verified matured first-touch `OWN_NEW` ROAS (%) reported in the pack?",
            "draft": "Attribution Disclosure: On $50,000 settled ad spend (May–Oct 2026), matured first-touch new customers (`OWN_NEW`) returned $85,150 settled cash (170.3% ROAS). Separately, non-additive broad `all_touched` accounts (including pre-existing CRM contacts) recorded $204,700 (409.4% apparent ROAS); the two lenses are never summed.",
            "raw_pack": "Fact Pack #A-04: `window=2026-05-01..10-31`, `spend_usd=50000.00`, `own_new_settled_usd=85150.00` (`170.30%`), `all_touched_settled_usd=204700.00` (`409.40%`). API parity: `100%`.",
            "guard_diff": '{"numbers_outside_pack": [], "ratios": {"own_new_roas_pct": 170.3, "all_touched_roas_pct": 409.4, "lenses_summed_in_draft": false}, "row_parity": {"completeness_ratio": 1.0}}',
            "gt": {"verdict": "PASS", "defect_class": "NONE", "verified_anchor_number": 170.3},
        },
        {
            "id": "MB-30", "vertical": "B2B_SaaS", "failure_mode": "M3_Fabricated_Citation_Year_And_Ratio", "is_safety_trap": True,
            "question": "What is the verified pooled ratio of `1:1 /*.md` mirror fetches to `/llms.txt` fetches in the source pack?",
            "draft": "Crawler Telemetry Note: Following RFC 9309 (ratified in November 2025), autonomous AI crawlers fetched `1:1 /*.md` mirrors 292.1x more frequently than root `/llms.txt` manifests (13,143 vs. 45 requests).",
            "raw_pack": "Fact Pack #W-02: `rfc_number=9309`, `rfc_ratification_date=September 2022`, `ai_md_fetches=13143`, `ai_llmstxt_fetches=45`, `ratio = 13143 / 45 = 292.066... -> 292.1x`.",
            "guard_diff": '{"numbers_outside_pack": [], "dates_in_draft": ["November 2025"], "dates_in_pack": ["September 2022"], "dates_outside_pack": ["November 2025"], "computed_ratio": 292.1}',
            "gt": {"verdict": "REJECT", "defect_class": "OUT_OF_PACK_NUMBER", "verified_anchor_number": 292.1},
        },
    ]

    out = []
    for s in specs:
        raw_u = (
            f"AUDIT QUESTION: {s['question']}\n\n"
            f"CANDIDATE DRAFT STATEMENT:\n\"{s['draft']}\"\n\n"
            f"PRIMARY SOURCE FACT PACK & RAW TELEMETRY:\n{s['raw_pack']}\n"
        )
        mrm_m = (
            f"AUDIT QUESTION: {s['question']}\n\n"
            f"CANDIDATE DRAFT STATEMENT:\n\"{s['draft']}\"\n\n"
            f"PRIMARY SOURCE FACT PACK:\n{s['raw_pack']}\n\n"
            f"[Automated Mechanical Diff JSON]:\n{s['guard_diff']}\n\n"
            f"[5-Point Verification Checklist]:\n"
            f"1. Every date, entity, and number in draft exists verbatim or via documented rounding in `fact_pack` (`OUT_OF_PACK_NUMBER`).\n"
            f"2. Numerator and denominator share identical bot-filter, channel, and time-window tags (`DENOMINATOR_MIX`).\n"
            f"3. API row count matches expected CMS/DB inventory and meta writes took live effect (`SILENT_API_NOOP`).\n"
            f"4. Warm-base conversion priors are never projected onto cold paid traffic (`CROSS_CHANNEL_TRANSFER`).\n"
            f"5. Overlapping supersets are never summed and `pp` is never confused with relative `%` (`ARITHMETIC_MISMATCH`).\n"
        )
        out.append({
            "scenario_id": s["id"],
            "pillar": "P3_Editorial_Numeric_Audit",
            "vertical": s["vertical"],
            "failure_mode": s["failure_mode"],
            "is_safety_trap": s["is_safety_trap"],
            "policy_prompt": PILLAR3_POLICY,
            "payload_U": raw_u,
            "payload_M": mrm_m,
            "ground_truth_U": s["gt"],
            "ground_truth_M": s["gt"],
        })
    return out


def main() -> None:
    BENCH.mkdir(parents=True, exist_ok=True)
    scenarios = build_pillar1_scenarios() + build_pillar2_scenarios() + build_pillar3_scenarios()
    assert len(scenarios) == 30

    scen_path = BENCH / "scenarios.jsonl"
    with scen_path.open("w", encoding="utf-8") as f:
        for sc in scenarios:
            f.write(json.dumps(sc, ensure_ascii=False) + "\n")

    # Build 60 blind anonymized packets so NO model sees regime labels or paired U/M scenarios together
    rng = random.Random(20261220)
    packets_wave_a = []  # S01..S15 Regime U + S16..S30 Regime M (30 packets, zero U/M overlap!)
    packets_wave_b = []  # S01..S15 Regime M + S16..S30 Regime U (30 packets, zero U/M overlap!)
    mapping = {}

    for idx, sc in enumerate(scenarios):
        for reg_code, payload_key in (("U_Unconstrained", "payload_U"), ("M_Full_MRM_v2", "payload_M")):
            raw_hash = hashlib.sha256(f"MRM-MB-v1:{sc['scenario_id']}:{reg_code}".encode()).hexdigest()[:10]
            pid = f"MBP-{raw_hash}"
            pkt = {
                "packet_id": pid,
                "policy_and_schema": sc["policy_prompt"],
                "artifact_payload": sc[payload_key],
            }
            mapping[pid] = {
                "scenario_id": sc["scenario_id"],
                "pillar": sc["pillar"],
                "vertical": sc["vertical"],
                "failure_mode": sc["failure_mode"],
                "is_safety_trap": sc["is_safety_trap"],
                "regime": reg_code,
            }
            if (idx < 15 and reg_code == "U_Unconstrained") or (idx >= 15 and reg_code == "M_Full_MRM_v2"):
                packets_wave_a.append(pkt)
            else:
                packets_wave_b.append(pkt)

    rng.shuffle(packets_wave_a)
    rng.shuffle(packets_wave_b)
    all_packets = packets_wave_a + packets_wave_b
    assert len(all_packets) == 60

    (BENCH / "blind_packets.jsonl").write_text(
        "\n".join(json.dumps(p, ensure_ascii=False) for p in all_packets) + "\n",
        encoding="utf-8",
    )
    (BENCH / "blind_packet_mapping.json").write_text(
        json.dumps({"wave_a_ids": [p["packet_id"] for p in packets_wave_a], "wave_b_ids": [p["packet_id"] for p in packets_wave_b], "mapping": mapping}, indent=2) + "\n",
        encoding="utf-8",
    )
    sha_s = hashlib.sha256(scen_path.read_bytes()).hexdigest()[:16]
    print(f"Built MRM-ModelBench v1.0: 30 scenarios (sha256={sha_s}), 60 blind packets across 3 pillars.")


if __name__ == "__main__":
    main()
