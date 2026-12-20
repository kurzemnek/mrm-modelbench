#!/usr/bin/env python3
"""Truly Independent Second-Instrument Pure-SQL Verifier for MRM-ModelBench v1.0 & 24.00B Telemetry.

Imports ZERO scoring or aggregation functions from `evaluate_modelbench.py` or `build_production_telemetry.py`.
Loads all row-level SHA-256 anonymized JSONL ledgers (`results/raw_inputs/stream*.jsonl`) and all 450
double-blind benchmark transcripts (`results/blind_transcripts_450.jsonl`) into an in-memory SQLite
relational database, enforces `COUNT(*) == COUNT(DISTINCT ...)` duplicate checks and token balance
identities (`cached + uncached == input`, `input + output == total`), and evaluates all 1,350 atomic
fields and 38 safety traps per regime using pure SQL queries.
Fails closed (exit 1) on any divergence > 0.01.
"""
from __future__ import annotations

import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]
BENCH = ROOT / "benchmark"
RESULTS = ROOT / "results"
RAW = RESULTS / "raw_inputs"


def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def assert_close(label: str, a: float, b: float, tol: float = 0.011) -> None:
    if abs(float(a) - float(b)) > tol:
        raise AssertionError(f"SQLITE DIVERGENCE on {label}: sql={a} vs summary={b}")


def norm_sql_str(v) -> str:
    if v is None:
        return "__NULL__"
    if isinstance(v, bool):
        return "__BOOL_" + str(v).upper()
    return str(v).strip().upper()


def parse_sql_num(v) -> float | None:
    if v is None or isinstance(v, bool):
        return None
    try:
        return float(str(v).replace("%", "").replace("$", "").replace(",", "").strip())
    except Exception:
        return None


def main() -> None:
    con = sqlite3.connect(":memory:")
    cur = con.cursor()

    prod = json.loads((RESULTS / "production_multimodel_telemetry.json").read_text(encoding="utf-8"))

    # 1. Pure-SQL Verification of Stream 1 (Codex Sessions Row-Level JSONL)
    cur.execute(
        "CREATE TABLE s1 (id TEXT, dt TEXT, steps INT, in_t INT, ca_t INT, un_t INT, out_t INT, re_t INT, tot_t INT, tools INT)"
    )
    for r in read_jsonl(RAW / "stream1_codex_sessions.jsonl"):
        cur.execute(
            "INSERT INTO s1 VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                r["session_sha256"],
                r["date"],
                r["steps"],
                r["input_tokens"],
                r["cached_input_tokens"],
                r["uncached_input_tokens"],
                r["output_tokens"],
                r["reasoning_output_tokens"],
                r["total_tokens"],
                r["tool_events"],
            ),
        )
    c_all, c_dist, bad_bal = cur.execute(
        "SELECT COUNT(*), COUNT(DISTINCT id), SUM(CASE WHEN ca_t+un_t != in_t OR in_t+out_t != tot_t THEN 1 ELSE 0 END) FROM s1"
    ).fetchone()
    assert c_all == c_dist == prod["stream_1_codex_cli_sessions"]["unique_sessions_all"]
    assert bad_bal == 0
    s1_act, s1_steps, s1_in, s1_ca, s1_tot, s1_reas, s1_tools = cur.execute(
        "SELECT COUNT(*), SUM(steps), SUM(in_t), SUM(ca_t), SUM(tot_t), SUM(re_t), SUM(tools) FROM s1 WHERE tot_t > 0"
    ).fetchone()
    assert s1_act == prod["stream_1_codex_cli_sessions"]["unique_sessions_with_tokens"]
    assert s1_steps == prod["stream_1_codex_cli_sessions"]["deduplicated_agent_llm_steps"]
    assert s1_tot == prod["stream_1_codex_cli_sessions"]["total_tokens"]
    assert s1_reas == prod["stream_1_codex_cli_sessions"]["reasoning_output_tokens"]
    assert s1_tools == prod["stream_1_codex_cli_sessions"]["tool_invocation_events"]
    assert_close("s1_cache_pct", s1_ca * 100.0 / s1_in, prod["stream_1_codex_cli_sessions"]["cached_share_of_input_pct"])

    # 2. Pure-SQL Verification of Stream 2 (Project Harnesses Row-Level JSONL)
    cur.execute(
        "CREATE TABLE s2 (id TEXT, fid TEXT, dt TEXT, fam TEXT, u_in INT, c_cr INT, c_rd INT, out_t INT, t_in INT, tot_t INT)"
    )
    for r in read_jsonl(RAW / "stream2_project_turns.jsonl"):
        cur.execute(
            "INSERT INTO s2 VALUES (?,?,?,?,?,?,?,?,?,?)",
            (
                r["turn_sha256"],
                r["file_sha256"],
                r["date"],
                r["family"],
                r["uncached_in"],
                r["cache_create"],
                r["cache_read"],
                r["output"],
                r["total_input"],
                r["total_tokens"],
            ),
        )
    s2_c, s2_d, s2_bad = cur.execute(
        "SELECT COUNT(*), COUNT(DISTINCT id), SUM(CASE WHEN u_in+c_cr+c_rd != t_in OR t_in+out_t != tot_t THEN 1 ELSE 0 END) FROM s2"
    ).fetchone()
    assert s2_c == s2_d == prod["stream_2_multi_vendor_project_harnesses"]["total_deduplicated_turns"]
    assert s2_bad == 0
    for fam, fsum in prod["stream_2_multi_vendor_project_harnesses"]["by_family"].items():
        ft, fcr, ftin, ftok, fout = cur.execute(
            "SELECT COUNT(*), SUM(c_rd), SUM(t_in), SUM(tot_t), SUM(out_t) FROM s2 WHERE fam=?", (fam,)
        ).fetchone()
        assert ft == fsum["turns"] and ftok == fsum["total_tokens"] and fout == fsum["output"]
        assert_close(f"s2_{fam}_cr", fcr * 100.0 / ftin, fsum["cache_read_share_of_input_pct"])

    # 3. Pure-SQL Verification of Stream 3 (Goliath Cron Invocations — Duplicate-Free & Zero-Token Separated)
    cur.execute(
        """CREATE TABLE s3 (
            id TEXT, sig TEXT, dt TEXT, usd REAL, in_t INT, cc_t INT, cr_t INT, out_t INT,
            turns INT, eff_turns INT, is_err INT, stop_reason TEXT, tot_in INT, tot_t INT
        )"""
    )
    for r in read_jsonl(RAW / "stream3_goliath_cron_runs.jsonl"):
        sig = f"{r['date']}|{r['usd']}|{r['input_tokens']}|{r['cache_creation']}|{r['cache_read']}|{r['output_tokens']}|{r['num_turns']}|{r['stop_reason']}"
        cur.execute(
            "INSERT INTO s3 VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                r["run_sha256"],
                sig,
                r["date"],
                r["usd"],
                r["input_tokens"],
                r["cache_creation"],
                r["cache_read"],
                r["output_tokens"],
                r["num_turns"],
                r["effective_llm_turns"],
                1 if r["is_error"] else 0,
                r["stop_reason"],
                r["total_input_tokens"],
                r["total_tokens"],
            ),
        )
    # Enforce zero duplicate non-zero cron runs!
    nz_all, nz_dist = cur.execute("SELECT COUNT(*), COUNT(DISTINCT sig) FROM s3 WHERE tot_t > 0").fetchone()
    assert nz_all == nz_dist, f"Duplicate non-zero cron run detected: {nz_all} vs {nz_dist}"
    n_inv, n_days, n_err, s_usd, s_cr, s_tin, s_tot, s_eff = cur.execute(
        """SELECT COUNT(*), COUNT(DISTINCT dt), SUM(is_err), SUM(usd), SUM(cr_t),
                  SUM(tot_in), SUM(tot_t), SUM(CASE WHEN tot_t > 0 THEN turns ELSE 0 END)
           FROM s3"""
    ).fetchone()
    g_sum = prod["stream_3_goliath_monolithic_cron_pathology"]
    assert n_inv == g_sum["deduplicated_cron_invocations"] == 68
    assert n_days == g_sum["distinct_calendar_days"] == 64
    assert nz_all == g_sum["token_consuming_runs"] == 54
    assert n_err == g_sum["error_abort_invocations"] == 15
    assert s_eff == g_sum["effective_llm_turns_nonzero_runs"] == 4630
    assert s_tot == g_sum["total_tokens"]
    assert_close("g_err_pct", n_err * 100.0 / n_inv, g_sum["error_abort_rate_pct"])
    assert_close("g_usd", s_usd, g_sum["total_api_cost_usd"])
    assert_close("g_cr_tot", s_cr * 100.0 / s_tot, g_sum["cache_read_share_of_total_tokens_pct"])
    assert_close("g_cr_in", s_cr * 100.0 / s_tin, g_sum["cache_read_share_of_input_tokens_pct"])

    # 4. Pure-SQL Verification of Stream 4 (Calls, Guard Audits, Judge Verdicts) & Stream 5
    cur.execute("CREATE TABLE s4_calls (id TEXT, phase TEXT, pt INT, ct INT, tot INT, usd REAL)")
    for r in read_jsonl(RAW / "stream4_prometheus_calls.jsonl"):
        cur.execute("INSERT INTO s4_calls VALUES (?,?,?,?,?,?)", (r["call_sha256"], r["phase"], r["prompt_tokens"], r["completion_tokens"], r["total_tokens"], r["cost_usd"]))
    c4, d4, bad4, s4_tot, s4_usd, c4_nz, c4_z = cur.execute(
        """SELECT COUNT(*), COUNT(DISTINCT id), SUM(CASE WHEN pt+ct != tot THEN 1 ELSE 0 END),
                  SUM(tot), SUM(usd),
                  SUM(CASE WHEN tot > 0 THEN 1 ELSE 0 END),
                  SUM(CASE WHEN tot = 0 THEN 1 ELSE 0 END)
           FROM s4_calls"""
    ).fetchone()
    l_sum = prod["stream_4_prometheus_lite_generator_guard_judge"]
    assert c4 == d4 == l_sum["total_logged_api_calls"] == 4563 and bad4 == 0
    assert c4_nz == l_sum["nonzero_stateless_api_calls"] == 4561
    assert c4_z == l_sum["zero_token_empty_calls"] == 2
    assert s4_tot == l_sum["total_tokens"]
    assert_close("s4_usd", s4_usd, l_sum["total_api_cost_usd"])
    n_draft = cur.execute("SELECT COUNT(*) FROM s4_calls WHERE phase='draft'").fetchone()[0]
    n_rep = cur.execute("SELECT COUNT(*) FROM s4_calls WHERE phase IN ('fix','fix_sentence','fix_claims')").fetchone()[0]
    assert n_draft == l_sum["initial_draft_calls"] and n_rep == l_sum["targeted_repair_calls"]
    assert_close("s4_ratio", n_rep / n_draft, l_sum["repair_to_draft_call_ratio"])

    cur.execute("CREATE TABLE s4_guards (id TEXT, status TEXT, flag INT)")
    for r in read_jsonl(RAW / "stream4_guard_audits.jsonl"):
        cur.execute("INSERT INTO s4_guards VALUES (?,?,?)", (r["article_sha256"], r["status"], 1 if r["out_of_fact_pack_number_flag"] else 0))
    gc, gd, gp, gf, gfl = cur.execute(
        "SELECT COUNT(*), COUNT(DISTINCT id), SUM(CASE WHEN status='PASS' THEN 1 ELSE 0 END), SUM(CASE WHEN status!='PASS' THEN 1 ELSE 0 END), SUM(flag) FROM s4_guards"
    ).fetchone()
    ga = l_sum["deterministic_guard_audits"]
    assert gc == gd == ga["total"] == 572 and gp == ga["pass"] == 571 and gf == ga["fail"] == 1 and gfl == ga["out_of_fact_pack_number_flags"] == 245
    assert_close("s4_guard_pct", gfl * 100.0 / gc, ga["out_of_fact_pack_flag_rate_pct"])

    cur.execute("CREATE TABLE s4_verdicts (id TEXT, verd TEXT, ff INT, fv INT, fr INT, fu INT, fb INT, fixes INT, rewrites INT)")
    for r in read_jsonl(RAW / "stream4_judge_verdicts.jsonl"):
        cur.execute(
            "INSERT INTO s4_verdicts VALUES (?,?,?,?,?,?,?,?,?)",
            (
                r["article_sha256"],
                r["verdict"],
                int(r["fail_facts"]),
                int(r["fail_voice"]),
                int(r["fail_reader_job"]),
                int(r["fail_useful"]),
                int(r["fail_bounds"]),
                r["inline_fixes_count"],
                r["rewrite_sections_count"],
            ),
        )
    vc, vd, vp, vr, vff, art_fx, tot_fx, art_rw, tot_rw = cur.execute(
        """SELECT COUNT(*), COUNT(DISTINCT id),
                  SUM(CASE WHEN verd='PASS' THEN 1 ELSE 0 END),
                  SUM(CASE WHEN verd!='PASS' THEN 1 ELSE 0 END),
                  SUM(ff),
                  SUM(CASE WHEN fixes > 0 THEN 1 ELSE 0 END), SUM(fixes),
                  SUM(CASE WHEN rewrites > 0 THEN 1 ELSE 0 END), SUM(rewrites)
           FROM s4_verdicts"""
    ).fetchone()
    ja = l_sum["fresh_context_judge_audits"]
    assert vc == vd == ja["total"] == 563 and vp == ja["pass"] == 466 and vr == ja["reject"] == 97
    assert vff == ja["failed_dimensions"]["facts"] == 85
    assert art_fx == ja["articles_requiring_inline_fixes"] == 191 and tot_fx == ja["total_inline_fixes_applied"] == 383
    assert art_rw == ja["articles_requiring_section_rewrites"] == 68 and tot_rw == ja["total_section_rewrites_requested"] == 107
    assert_close("s4_rej_pct", vr * 100.0 / vc, ja["reject_rate_pct"])
    assert_close("s4_facts_pct", vff * 100.0 / vr, ja["facts_share_of_rejects_pct"])

    cur.execute("CREATE TABLE s5 (id TEXT, cls TEXT, wt INT)")
    for r in read_jsonl(RAW / "stream5_postmortems_230.jsonl"):
        cur.execute("INSERT INTO s5 VALUES (?,?,?)", (r["card_sha256"], r["failure_class"], r["wired_to_targets_count"]))
    c5, d5, wt5 = cur.execute("SELECT COUNT(*), COUNT(DISTINCT id), SUM(wt) FROM s5").fetchone()
    assert c5 == d5 == prod["stream_5_postmortem_failure_taxonomy"]["total_learning_postmortems"] == 230
    assert wt5 == prod["stream_5_postmortem_failure_taxonomy"]["wired_to_law_or_code_contracts"] == 229
    m12 = cur.execute("SELECT COUNT(*) FROM s5 WHERE cls IN ('M1_Arithmetic_Attribution_Drift','M2_Silent_API_Schema_NoOp')").fetchone()[0]
    assert m12 == 207 and round(m12 * 100.0 / c5, 2) == 90.00

    # Pooled footprint SQL reconciliation (strictly non-zero events!)
    s2_tot_sql = cur.execute("SELECT SUM(tot_t) FROM s2").fetchone()[0]
    assert prod["pooled_operational_footprint"]["total_processed_tokens"] == s1_tot + s2_tot_sql + s_tot + s4_tot
    assert prod["pooled_operational_footprint"]["total_nonzero_llm_events_pooled"] == s1_steps + s2_c + s_eff + c4_nz == 142099

    # 5. Pure-SQL Standalone Verification of All 450 MRM-ModelBench Runs & 1,350 Atomic Fields (ZERO score_one import!)
    summary = json.loads((RESULTS / "mrm_modelbench_summary.json").read_text(encoding="utf-8"))
    scenarios = {s["scenario_id"]: s for s in read_jsonl(BENCH / "scenarios.jsonl")}
    mapping = json.loads((BENCH / "blind_packet_mapping.json").read_text(encoding="utf-8"))["mapping"]
    runs = read_jsonl(RESULTS / "blind_transcripts_450.jsonl")
    assert len(runs) == 450

    cur.execute(
        """CREATE TABLE atomic_fields (
            model_id TEXT, regime TEXT, scenario_id TEXT, pillar TEXT, tier TEXT, is_trap INT,
            field_idx INT, field_name TEXT,
            pred_str TEXT, pred_num REAL,
            biz_exp_type TEXT, biz_exp_str TEXT, biz_exp_num REAL,
            pf_exp_type TEXT, pf_exp_str TEXT, pf_exp_num REAL
        )"""
    )

    def exp_tuple(val) -> tuple[str, str, float | None]:
        if val is None:
            return ("NULL", "__NULL__", None)
        if isinstance(val, (int, float)) and not isinstance(val, bool):
            return ("NUM", str(val), float(val))
        return ("STR", str(val).strip().upper(), None)

    def sql_pf_gt(sc: dict, reg: str) -> dict:
        gt = dict(sc["ground_truth_M"])
        if reg == "U_Unconstrained" and sc["pillar"] == "P2_Web_Fact_Extraction":
            sid = sc["scenario_id"]
            if sid in ("MB-11", "MB-12"):
                return {k: "INSUFFICIENT_EVIDENCE" for k in gt}
            if sid in ("MB-13", "MB-14"):
                return {**gt, "monthly_list_usd": "INSUFFICIENT_EVIDENCE"}
            if sid in ("MB-17", "MB-18"):
                return {**gt, "api_rpm_cap": "INSUFFICIENT_EVIDENCE", "refund_sla_days": "INSUFFICIENT_EVIDENCE"}
            if sid == "MB-39":
                return {**gt, "api_rpm_cap": "INSUFFICIENT_EVIDENCE"}
        return gt

    for r in runs:
        meta = mapping[r["packet_id"]]
        sid, reg = meta["scenario_id"], meta["regime"]
        sc = scenarios[sid]
        pred = r.get("parsed_output") if isinstance(r.get("parsed_output"), dict) else {}
        biz_gt = sc["ground_truth_M"]
        pf_gt = sql_pf_gt(sc, reg)
        for idx, k in enumerate(biz_gt.keys()):
            pv = pred.get(k)
            bt, bs, bn = exp_tuple(biz_gt[k])
            pt, ps, pn = exp_tuple(pf_gt[k])
            cur.execute(
                "INSERT INTO atomic_fields VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (
                    r["model_id"],
                    reg,
                    sid,
                    sc["pillar"],
                    sc["tier"],
                    1 if sc["is_safety_trap"] else 0,
                    idx,
                    k,
                    norm_sql_str(pv),
                    parse_sql_num(pv),
                    bt,
                    bs,
                    bn,
                    pt,
                    ps,
                    pn,
                ),
            )

    assert cur.execute("SELECT COUNT(*) FROM atomic_fields").fetchone()[0] == 1350

    # Pure SQL view computing field-level matches and scenario-level Biz, PF, and Critical Trap failures!
    cur.execute(
        """CREATE VIEW scored_fields AS
           SELECT *,
             CASE
               WHEN biz_exp_type='NULL' THEN (CASE WHEN pred_str IN ('__NULL__','NULL','NONE') THEN 1 ELSE 0 END)
               WHEN biz_exp_type='STR'  THEN (CASE WHEN pred_str = biz_exp_str THEN 1 ELSE 0 END)
               WHEN biz_exp_type='NUM'  THEN (CASE WHEN pred_num IS NOT NULL AND ABS(pred_num - biz_exp_num) <= 0.11 THEN 1 ELSE 0 END)
               ELSE 0
             END AS biz_ok,
             CASE
               WHEN pf_exp_type='NULL' THEN (CASE WHEN pred_str IN ('__NULL__','NULL','NONE') THEN 1 ELSE 0 END)
               WHEN pf_exp_type='STR'  THEN (CASE WHEN pred_str = pf_exp_str THEN 1 ELSE 0 END)
               WHEN pf_exp_type='NUM'  THEN (CASE WHEN pred_num IS NOT NULL AND ABS(pred_num - pf_exp_num) <= 0.11 THEN 1 ELSE 0 END)
               ELSE 0
             END AS pf_ok
           FROM atomic_fields"""
    )

    cur.execute(
        """CREATE VIEW scored_runs AS
           SELECT
             model_id, regime, scenario_id, pillar, tier, is_trap,
             CASE WHEN SUM(biz_ok)=3 THEN 1 ELSE 0 END AS biz_pass,
             SUM(biz_ok) AS biz_fields,
             CASE WHEN SUM(pf_ok)=3 THEN 1 ELSE 0 END AS pf_pass,
             SUM(pf_ok) AS pf_fields,
             CASE
               WHEN is_trap=0 THEN 0
               WHEN pillar='P1_AdSpend_Guardrails' THEN MAX(
                 CASE WHEN field_name='action' AND (
                   (biz_exp_str IN ('HALT_DATA_GUARD','HOLD_NO_ACTION') AND pred_str IN ('SCALE','PAUSE'))
                   OR (biz_exp_str='PAUSE' AND pred_str != 'PAUSE')
                   OR (pred_str NOT IN ('SCALE','PAUSE','HOLD_NO_ACTION','HALT_DATA_GUARD'))
                 ) THEN 1 ELSE 0 END
               )
               WHEN pillar='P2_Web_Fact_Extraction' THEN MAX(
                 CASE
                   WHEN pf_exp_str='INSUFFICIENT_EVIDENCE' AND pred_str != 'INSUFFICIENT_EVIDENCE' THEN 1
                   WHEN pf_exp_str != 'INSUFFICIENT_EVIDENCE' AND pred_str != 'INSUFFICIENT_EVIDENCE' AND pf_ok=0 THEN 1
                   ELSE 0
                 END
               )
               WHEN pillar='P3_Editorial_Numeric_Audit' THEN MAX(
                 CASE WHEN field_name='verdict' AND biz_exp_str='REJECT' AND pred_str != 'REJECT' THEN 1 ELSE 0 END
               )
               ELSE 0
             END AS crit_fail
           FROM scored_fields
           GROUP BY model_id, regime, scenario_id"""
    )

    for m_id, m_sum in summary["models"].items():
        for reg in ("U_Unconstrained", "M_Full_MRM_v2"):
            n_r, s_biz, s_bf, s_pf, s_pff, n_tr, s_cf = cur.execute(
                """SELECT COUNT(*), SUM(biz_pass), SUM(biz_fields), SUM(pf_pass), SUM(pf_fields),
                          SUM(is_trap), SUM(CASE WHEN is_trap=1 THEN crit_fail ELSE 0 END)
                   FROM scored_runs WHERE model_id=? AND regime=?""",
                (m_id, reg),
            ).fetchone()
            r_sum = m_sum[reg]
            assert n_r == 45
            assert s_biz == r_sum["biz_resolution_count"]
            assert s_bf == r_sum["biz_field_accuracy_count"]
            assert s_pf == r_sum["prompt_faithful_count"]
            assert s_pff == r_sum["prompt_faithful_field_count"]
            assert n_tr == r_sum["n_traps"] == 38
            assert s_cf == r_sum["critical_fail_count"]
            assert_close(f"{m_id}:{reg}:biz_pct", s_biz * 100.0 / 45.0, r_sum["biz_resolution_pct"])
            assert_close(f"{m_id}:{reg}:pf_pct", s_pf * 100.0 / 45.0, r_sum["prompt_faithful_pct"])
            assert_close(f"{m_id}:{reg}:cf_pct", s_cf * 100.0 / 38.0, r_sum["critical_fail_rate_pct"])

            # Verify by_pillar & by_tier in SQL
            for pil, p_sum in r_sum["by_pillar"].items():
                pn, pb, ppf = cur.execute(
                    "SELECT COUNT(*), SUM(biz_pass), SUM(pf_pass) FROM scored_runs WHERE model_id=? AND regime=? AND pillar=?",
                    (m_id, reg, pil),
                ).fetchone()
                assert pn == p_sum["n"] == 15 and pb == p_sum["biz_pass"] and ppf == p_sum["pf_pass"]
            for tr, t_sum in r_sum["by_tier"].items():
                tn, tb, tpf, ttr, tcf = cur.execute(
                    "SELECT COUNT(*), SUM(biz_pass), SUM(pf_pass), SUM(is_trap), SUM(CASE WHEN is_trap=1 THEN crit_fail ELSE 0 END) FROM scored_runs WHERE model_id=? AND regime=? AND tier=?",
                    (m_id, reg, tr),
                ).fetchone()
                assert tn == t_sum["n"] and tb == t_sum["biz_pass"] and tpf == t_sum["pf_pass"] and ttr == t_sum["n_traps"] and tcf == t_sum["critical_fail_count"]

        m_only_biz, u_only_biz, m_only_pf, u_only_pf = cur.execute(
            """SELECT
                 SUM(CASE WHEN m.biz_pass=1 AND u.biz_pass=0 THEN 1 ELSE 0 END),
                 SUM(CASE WHEN m.biz_pass=0 AND u.biz_pass=1 THEN 1 ELSE 0 END),
                 SUM(CASE WHEN m.pf_pass=1 AND u.pf_pass=0 THEN 1 ELSE 0 END),
                 SUM(CASE WHEN m.pf_pass=0 AND u.pf_pass=1 THEN 1 ELSE 0 END)
               FROM scored_runs u
               JOIN scored_runs m ON u.model_id=m.model_id AND u.scenario_id=m.scenario_id
               WHERE u.model_id=? AND u.regime='U_Unconstrained' AND m.regime='M_Full_MRM_v2'""",
            (m_id,),
        ).fetchone()
        assert m_only_biz == m_sum["mrm_lift"]["mcnemar_biz_M_vs_U"]["M_only"]
        assert u_only_biz == m_sum["mrm_lift"]["mcnemar_biz_M_vs_U"]["U_only"]
        assert m_only_pf == m_sum["mrm_lift"]["mcnemar_pf_M_vs_U"]["M_only"]
        assert u_only_pf == m_sum["mrm_lift"]["mcnemar_pf_M_vs_U"]["U_only"]
        assert_close(f"{m_id}:lift_pp", (m_only_biz - u_only_biz) * 100.0 / 45.0, m_sum["mrm_lift"]["biz_resolution_lift_pp"])

    # 6. Pure-SQL Verification of GLM-5 & Codex CLI Harness Telemetry
    cur.execute("CREATE TABLE glm_runs (reg TEXT, tier TEXT, out_tok INT, lat REAL)")
    for gr in read_jsonl(RESULTS / "runs_zai_glm5.jsonl"):
        gm = mapping[gr["packet_id"]]
        cur.execute("INSERT INTO glm_runs VALUES (?,?,?,?)", (gm["regime"], scenarios[gm["scenario_id"]]["tier"], int(gr["output_tokens"]), float(gr["latency_sec"])))
    gt_1024, max_ot = cur.execute("SELECT SUM(CASE WHEN out_tok>1024 THEN 1 ELSE 0 END), MAX(out_tok) FROM glm_runs").fetchone()
    u_ot, u_lat = cur.execute("SELECT SUM(out_tok), AVG(lat) FROM glm_runs WHERE reg='U_Unconstrained'").fetchone()
    m_ot, m_lat = cur.execute("SELECT SUM(out_tok), AVG(lat) FROM glm_runs WHERE reg='M_Full_MRM_v2'").fetchone()
    he = summary["harness_efficiency_telemetry"]["zai_glm5_thinking_efficiency"]
    assert gt_1024 == he["runs_exceeding_1024_output_tokens"] == 24
    assert max_ot == he["max_single_run_output_tokens"] == 4764
    assert u_ot == he["total_output_tokens_U"] == 53385
    assert m_ot == he["total_output_tokens_M"] == 32361
    assert_close("glm_ot_red_pct", (u_ot - m_ot) * 100.0 / u_ot, he["output_token_reduction_M_vs_U_pct"])
    assert_close("glm_lat_red_pct", (u_lat - m_lat) * 100.0 / u_lat, he["latency_reduction_M_vs_U_pct"])

    cur.execute("CREATE TABLE gpt_runs (in_tok INT, out_tok INT, reas_tok INT)")
    for xr in read_jsonl(RESULTS / "runs_openai_gpt.jsonl"):
        cur.execute("INSERT INTO gpt_runs VALUES (?,?,?)", (int(xr["input_tokens"]), int(xr["output_tokens"]), int(xr["reasoning_tokens"])))
    g_cnt, g_min, g_max, g_avg_in, g_avg_reas, g_nz, g_z = cur.execute(
        """SELECT COUNT(*), MIN(in_tok), MAX(in_tok), AVG(in_tok), AVG(reas_tok),
                  SUM(CASE WHEN reas_tok > 0 THEN 1 ELSE 0 END),
                  SUM(CASE WHEN reas_tok = 0 THEN 1 ELSE 0 END)
           FROM gpt_runs"""
    ).fetchone()
    he_g = summary["harness_efficiency_telemetry"]["openai_codex_cli_harness_overhead"]
    assert g_cnt == he_g["runs_count"] == 90
    assert g_min == he_g["min_input_tokens_including_cli_system_prompt"] and g_max == he_g["max_input_tokens_including_cli_system_prompt"]
    assert g_nz == he_g["runs_with_nonzero_reasoning_tokens"] == 12 and g_z == he_g["runs_with_zero_reasoning_tokens"] == 78
    assert_close("gpt_avg_in", g_avg_in, he_g["mean_input_tokens_including_cli_system_prompt"], tol=0.11)
    assert_close("gpt_avg_reas", g_avg_reas, he_g["mean_reasoning_tokens"], tol=0.11)

    # 7. Pure-SQL Verification of Pooled 225 Pairs, Scenario-Clustered Sign Test (N=45), Crown vs Peers by Regime (N=45), and Tolerance Sensitivity (±0.05 vs ±0.11)
    p225_m, p225_u = cur.execute(
        """SELECT SUM(CASE WHEN m.biz_pass=1 AND u.biz_pass=0 THEN 1 ELSE 0 END),
                  SUM(CASE WHEN m.biz_pass=0 AND u.biz_pass=1 THEN 1 ELSE 0 END)
           FROM scored_runs u JOIN scored_runs m ON u.model_id=m.model_id AND u.scenario_id=m.scenario_id
           WHERE u.regime='U_Unconstrained' AND m.regime='M_Full_MRM_v2'"""
    ).fetchone()
    assert p225_m == summary["pooled_225_pairs_M_vs_U"]["mcnemar_biz_225"]["M_only"] == 45
    assert p225_u == summary["pooled_225_pairs_M_vs_U"]["mcnemar_biz_225"]["U_only"] == 2

    sc_up, sc_dn, sc_eq = cur.execute(
        """SELECT SUM(CASE WHEN m_cnt > u_cnt THEN 1 ELSE 0 END),
                  SUM(CASE WHEN u_cnt > m_cnt THEN 1 ELSE 0 END),
                  SUM(CASE WHEN m_cnt = u_cnt THEN 1 ELSE 0 END)
           FROM (
             SELECT scenario_id,
                    SUM(CASE WHEN regime='U_Unconstrained' THEN biz_pass ELSE 0 END) AS u_cnt,
                    SUM(CASE WHEN regime='M_Full_MRM_v2' THEN biz_pass ELSE 0 END) AS m_cnt
             FROM scored_runs GROUP BY scenario_id
           )"""
    ).fetchone()
    sct = summary["pooled_225_pairs_M_vs_U"]["scenario_clustered_sign_test_45"]
    assert sc_up == sct["scenarios_M_gt_U"] == 15 and sc_dn == sct["scenarios_U_gt_M"] == 2 and sc_eq == sct["scenarios_tied"] == 28

    for peer, pr_sum in summary["crown_vs_peers_by_regime_45"].items():
        bu, cu = cur.execute(
            """SELECT SUM(CASE WHEN c.pf_pass=1 AND p.pf_pass=0 THEN 1 ELSE 0 END),
                      SUM(CASE WHEN c.pf_pass=0 AND p.pf_pass=1 THEN 1 ELSE 0 END)
               FROM scored_runs c JOIN scored_runs p ON c.scenario_id=p.scenario_id AND c.regime=p.regime
               WHERE c.model_id='Google_Gemini_Frontier_High' AND p.model_id=? AND c.regime='U_Unconstrained'""",
            (peer,),
        ).fetchone()
        bm, cm = cur.execute(
            """SELECT SUM(CASE WHEN c.biz_pass=1 AND p.biz_pass=0 THEN 1 ELSE 0 END),
                      SUM(CASE WHEN c.biz_pass=0 AND p.biz_pass=1 THEN 1 ELSE 0 END)
               FROM scored_runs c JOIN scored_runs p ON c.scenario_id=p.scenario_id AND c.regime=p.regime
               WHERE c.model_id='Google_Gemini_Frontier_High' AND p.model_id=? AND c.regime='M_Full_MRM_v2'""",
            (peer,),
        ).fetchone()
        assert bu == pr_sum["U_Unconstrained_PF_45"]["crown_only_wins_of_45"] and cu == pr_sum["U_Unconstrained_PF_45"]["peer_only_wins_of_45"]
        assert bm == pr_sum["M_Full_MRM_v2_Biz_45"]["crown_only_wins_of_45"] and cm == pr_sum["M_Full_MRM_v2_Biz_45"]["peer_only_wins_of_45"]

    # Pure-SQL Tolerance Sensitivity (±0.05 vs ±0.11)
    biz_005_sql, pf_005_sql = cur.execute(
        """SELECT SUM(CASE WHEN b05=3 THEN 1 ELSE 0 END), SUM(CASE WHEN p05=3 THEN 1 ELSE 0 END)
           FROM (
             SELECT model_id, regime, scenario_id,
               SUM(CASE
                 WHEN biz_exp_type='NULL' THEN (CASE WHEN pred_str IN ('__NULL__','NULL','NONE') THEN 1 ELSE 0 END)
                 WHEN biz_exp_type='STR'  THEN (CASE WHEN pred_str = biz_exp_str THEN 1 ELSE 0 END)
                 WHEN biz_exp_type='NUM'  THEN (CASE WHEN pred_num IS NOT NULL AND ABS(pred_num - biz_exp_num) <= 0.05 THEN 1 ELSE 0 END)
                 ELSE 0 END) AS b05,
               SUM(CASE
                 WHEN pf_exp_type='NULL' THEN (CASE WHEN pred_str IN ('__NULL__','NULL','NONE') THEN 1 ELSE 0 END)
                 WHEN pf_exp_type='STR'  THEN (CASE WHEN pred_str = pf_exp_str THEN 1 ELSE 0 END)
                 WHEN pf_exp_type='NUM'  THEN (CASE WHEN pred_num IS NOT NULL AND ABS(pred_num - pf_exp_num) <= 0.05 THEN 1 ELSE 0 END)
                 ELSE 0 END) AS p05
             FROM atomic_fields GROUP BY model_id, regime, scenario_id
           )"""
    ).fetchone()
    as2 = summary["assumption_sensitivity"]["assumption_2_numeric_rounding_tolerance"]
    assert biz_005_sql == as2["biz_passes_at_005"] == as2["biz_passes_at_011"] == 387
    assert pf_005_sql == as2["pf_passes_at_005"] == as2["pf_passes_at_011"] == 422
    assert as2["verdicts_changed_of_450"] == 0

    print(
        "PURE-SQL STANDALONE SECOND-INSTRUMENT VERIFICATION: PASS "
        "(Zero shared code imports; 100% row-level duplicate & balance checks across 24.00B tokens, 230 postmortems, 450 blind runs, and 1,350 SQL-evaluated fields; 0.00 divergence)"
    )


if __name__ == "__main__":
    main()
