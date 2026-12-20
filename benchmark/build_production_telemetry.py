#!/usr/bin/env python3
"""Deterministically compile multi-model production telemetry from row-level anonymized JSONL ledgers."""
from __future__ import annotations

from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "results" / "raw_inputs"
OUT = ROOT / "results" / "production_multimodel_telemetry.json"


def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(ln) for ln in p.read_text(encoding="utf-8").splitlines() if ln.strip()]


def main() -> None:
    prov = json.loads((RAW / "extraction_provenance.json").read_text(encoding="utf-8"))
    s1 = read_jsonl(RAW / "stream1_codex_sessions.jsonl")
    s2 = read_jsonl(RAW / "stream2_project_turns.jsonl")
    s3 = read_jsonl(RAW / "stream3_goliath_cron_runs.jsonl")
    s4_calls = read_jsonl(RAW / "stream4_prometheus_calls.jsonl")
    s4_guards = read_jsonl(RAW / "stream4_guard_audits.jsonl")
    s4_verdicts = read_jsonl(RAW / "stream4_judge_verdicts.jsonl")
    s5 = read_jsonl(RAW / "stream5_postmortems_230.jsonl")

    # Stream 1: Codex CLI
    s1_active = [r for r in s1 if r["total_tokens"] > 0]
    s1_zero = [r for r in s1 if r["total_tokens"] == 0]
    s1_dates = sorted(r["date"] for r in s1_active if r["date"] != "unknown")
    s1_all_dates = sorted(r["date"] for r in s1 if r["date"] != "unknown")
    s1_in = sum(r["input_tokens"] for r in s1_active)
    s1_ca = sum(r["cached_input_tokens"] for r in s1_active)
    s1_un = sum(r["uncached_input_tokens"] for r in s1_active)
    s1_out = sum(r["output_tokens"] for r in s1_active)
    s1_reas = sum(r["reasoning_output_tokens"] for r in s1_active)
    s1_tot = sum(r["total_tokens"] for r in s1_active)
    s1_steps = sum(r["steps"] for r in s1_active)
    assert s1_ca + s1_un == s1_in and s1_in + s1_out == s1_tot

    stream1 = {
        "ecosystem": "OpenAI_GPT_Frontier_Codex_CLI",
        "ledger_file": "results/raw_inputs/stream1_codex_sessions.jsonl",
        "parsed_session_files": prov["streams"]["stream1_codex_sessions.jsonl"]["parsed_session_files"],
        "unique_sessions_all": len(s1),
        "unique_sessions_with_tokens": len(s1_active),
        "zero_token_empty_sessions": len(s1_zero),
        "date_window": f"{s1_dates[0]}..{s1_dates[-1]}",
        "all_sessions_date_window": f"{s1_all_dates[0]}..{s1_all_dates[-1]}",
        "deduplicated_agent_llm_steps": s1_steps,
        "input_tokens": s1_in,
        "cached_input_tokens": s1_ca,
        "uncached_input_tokens": s1_un,
        "output_tokens": s1_out,
        "reasoning_output_tokens": s1_reas,
        "total_tokens": s1_tot,
        "cached_share_of_input_pct": round(s1_ca * 100.0 / s1_in, 2),
        "tool_invocation_events": sum(r["tool_events"] for r in s1_active),
    }

    # Stream 2: Multi-Vendor Project Harnesses
    s2_dates = sorted(r["date"] for r in s2 if r["date"] != "unknown")
    by_fam: dict[str, dict] = {}
    fam_groups: dict[str, list[dict]] = defaultdict(list)
    for r in s2:
        fam_groups[r["family"]].append(r)
    for fam in ("Historical_Claude_Frontier_CLI", "OpenAI_GPT_Frontier_CrossHarness", "Zai_GLM5_Frontier_Thinking"):
        grp = fam_groups[fam]
        u_in = sum(x["uncached_in"] for x in grp)
        c_cr = sum(x["cache_create"] for x in grp)
        c_rd = sum(x["cache_read"] for x in grp)
        out = sum(x["output"] for x in grp)
        t_in = u_in + c_cr + c_rd
        t_tok = t_in + out
        by_fam[fam] = {
            "turns": len(grp),
            "uncached_in": u_in,
            "cache_create": c_cr,
            "cache_read": c_rd,
            "output": out,
            "mean_output_tokens_per_turn": round(out / len(grp), 1),
            "total_input": t_in,
            "total_tokens": t_tok,
            "cache_read_share_of_input_pct": round(c_rd * 100.0 / t_in, 2),
        }
    s2_tot_turns = len(s2)
    s2_tot_tok = sum(v["total_tokens"] for v in by_fam.values())

    stream2 = {
        "ledger_file": "results/raw_inputs/stream2_project_turns.jsonl",
        "parsed_jsonl_files": prov["streams"]["stream2_project_turns.jsonl"]["parsed_jsonl_files"],
        "distinct_nonempty_files": len({r["file_sha256"] for r in s2}),
        "date_window": f"{s2_dates[0]}..{s2_dates[-1]}",
        "total_deduplicated_turns": s2_tot_turns,
        "total_tokens": s2_tot_tok,
        "by_family": by_fam,
    }

    # Stream 3: Goliath Monolithic Cron (68 deduplicated invocations across 64 calendar dates)
    n_inv = len(s3)
    cal_days = len({r["date"] for r in s3})
    active_s3 = [r for r in s3 if r["total_tokens"] > 0]
    zero_s3 = [r for r in s3 if r["total_tokens"] == 0]
    err_s3 = [r for r in s3 if r["is_error"]]
    ok_s3 = [r for r in s3 if not r["is_error"]]
    g_in = sum(r["input_tokens"] for r in s3)
    g_cc = sum(r["cache_creation"] for r in s3)
    g_cr = sum(r["cache_read"] for r in s3)
    g_out = sum(r["output_tokens"] for r in s3)
    g_tot_in = g_in + g_cc + g_cr
    g_tot = g_tot_in + g_out
    g_eff_turns = sum(r["effective_llm_turns"] for r in s3)
    g_usd = round(sum(r["usd"] for r in s3), 4)
    peak_run = max(s3, key=lambda r: r["total_tokens"])
    stop_counts = dict(Counter(r["stop_reason"] for r in s3))

    stream3 = {
        "ledger_file": "results/raw_inputs/stream3_goliath_cron_runs.jsonl",
        "window": f"{min(r['date'] for r in s3)}..{max(r['date'] for r in s3)}",
        "raw_csv_rows_before_dedup": prov["streams"]["stream3_goliath_cron_runs.jsonl"]["raw_csv_rows"],
        "exact_duplicate_rows_removed": prov["streams"]["stream3_goliath_cron_runs.jsonl"]["exact_duplicate_rows_removed"],
        "deduplicated_cron_invocations": n_inv,
        "distinct_calendar_days": cal_days,
        "token_consuming_runs": len(active_s3),
        "zero_token_pre_llm_aborts": len(zero_s3),
        "completed_non_error_runs": len(ok_s3),
        "error_abort_invocations": len(err_s3),
        "error_abort_rate_pct": round(len(err_s3) * 100.0 / n_inv, 2),
        "effective_llm_turns_nonzero_runs": g_eff_turns,
        "stop_reasons": stop_counts,
        "uncached_input_tokens": g_in,
        "cache_creation_tokens": g_cc,
        "cache_read_tokens": g_cr,
        "output_tokens": g_out,
        "total_input_tokens": g_tot_in,
        "total_tokens": g_tot,
        "mean_tokens_per_active_run": round(g_tot / len(active_s3)),
        "mean_cost_usd_per_active_run": round(g_usd / len(active_s3), 2),
        "mean_tokens_per_invocation_all68": round(g_tot / n_inv),
        "mean_cost_usd_per_invocation_all68": round(g_usd / n_inv, 2),
        "cache_read_share_of_total_tokens_pct": round(g_cr * 100.0 / g_tot, 2),
        "cache_read_share_of_input_tokens_pct": round(g_cr * 100.0 / g_tot_in, 2),
        "total_api_cost_usd": g_usd,
        "peak_single_run": {
            "date": peak_run["date"],
            "num_turns": peak_run["num_turns"],
            "cache_read_tokens": peak_run["cache_read"],
            "total_tokens": peak_run["total_tokens"],
            "cost_usd": peak_run["usd"],
        },
    }

    # Stream 4: Prometheus Lite DeepSeek-V3 + Guard + Judge
    s4_dates = sorted(r["date"] for r in s4_calls if r["date"] != "unknown")
    s4_nonzero = [r for r in s4_calls if r["total_tokens"] > 0]
    s4_zero = [r for r in s4_calls if r["total_tokens"] == 0]
    phases = Counter(r["phase"] for r in s4_calls)
    p_tok = sum(r["prompt_tokens"] for r in s4_calls)
    c_tok = sum(r["completion_tokens"] for r in s4_calls)
    l_tot = sum(r["total_tokens"] for r in s4_calls)
    l_usd = round(sum(r["cost_usd"] for r in s4_calls), 4)
    repairs = phases["fix"] + phases["fix_sentence"] + phases["fix_claims"]

    g_pass = sum(1 for r in s4_guards if r["status"] == "PASS")
    g_fail = len(s4_guards) - g_pass
    g_flags = sum(1 for r in s4_guards if r["out_of_fact_pack_number_flag"])

    v_pass = sum(1 for r in s4_verdicts if r["verdict"] == "PASS")
    v_rej = len(s4_verdicts) - v_pass

    stream4 = {
        "ecosystem": "DeepSeek_V3_Editorial_Generator_With_MRM_Guard_And_Fresh_Judge",
        "ledger_files": [
            "results/raw_inputs/stream4_prometheus_calls.jsonl",
            "results/raw_inputs/stream4_guard_audits.jsonl",
            "results/raw_inputs/stream4_judge_verdicts.jsonl",
        ],
        "date_window": f"{s4_dates[0]}..{s4_dates[-1]}",
        "total_logged_api_calls": len(s4_calls),
        "nonzero_stateless_api_calls": len(s4_nonzero),
        "zero_token_empty_calls": len(s4_zero),
        "calls_by_phase": dict(phases),
        "initial_draft_calls": phases["draft"],
        "targeted_repair_calls": repairs,
        "repair_to_draft_call_ratio": round(repairs / phases["draft"], 2),
        "prompt_tokens": p_tok,
        "completion_tokens": c_tok,
        "total_tokens": l_tot,
        "total_api_cost_usd": l_usd,
        "mean_tokens_per_nonzero_api_call": round(l_tot / len(s4_nonzero)),
        "mean_cost_usd_per_nonzero_api_call": round(l_usd / len(s4_nonzero), 5),
        "mean_tokens_per_logged_api_call": round(l_tot / len(s4_calls)),
        "mean_cost_usd_per_logged_api_call": round(l_usd / len(s4_calls), 5),
        "deterministic_guard_audits": {
            "total": len(s4_guards),
            "pass": g_pass,
            "fail": g_fail,
            "out_of_fact_pack_number_flags": g_flags,
            "out_of_fact_pack_flag_rate_pct": round(g_flags * 100.0 / len(s4_guards), 2),
        },
        "fresh_context_judge_audits": {
            "total": len(s4_verdicts),
            "pass": v_pass,
            "reject": v_rej,
            "reject_rate_pct": round(v_rej * 100.0 / len(s4_verdicts), 2),
            "failed_dimensions": {
                "facts": sum(1 for r in s4_verdicts if r["fail_facts"]),
                "voice": sum(1 for r in s4_verdicts if r["fail_voice"]),
                "reader_job": sum(1 for r in s4_verdicts if r["fail_reader_job"]),
                "useful": sum(1 for r in s4_verdicts if r["fail_useful"]),
                "bounds": sum(1 for r in s4_verdicts if r["fail_bounds"]),
            },
            "facts_share_of_rejects_pct": round(sum(1 for r in s4_verdicts if r["fail_facts"]) * 100.0 / v_rej, 2),
            "articles_requiring_inline_fixes": sum(1 for r in s4_verdicts if r["inline_fixes_count"] > 0),
            "total_inline_fixes_applied": sum(r["inline_fixes_count"] for r in s4_verdicts),
            "articles_requiring_section_rewrites": sum(1 for r in s4_verdicts if r["rewrite_sections_count"] > 0),
            "total_section_rewrites_requested": sum(r["rewrite_sections_count"] for r in s4_verdicts),
        },
    }

    # Stream 5: 230 Postmortems
    cls_counts = Counter(r["failure_class"] for r in s5)
    stream5 = {
        "ledger_file": "results/raw_inputs/stream5_postmortems_230.jsonl",
        "total_learning_postmortems": len(s5),
        "cards_with_wired_to_contracts": sum(1 for r in s5 if r["wired_to_targets_count"] > 0),
        "wired_to_law_or_code_contracts": sum(r["wired_to_targets_count"] for r in s5),
        "classes": dict(cls_counts),
    }

    grand_total_tokens = s1_tot + s2_tot_tok + g_tot + l_tot
    dialogue_turns_nonzero = s2_tot_turns + g_eff_turns
    pooled_nonzero_events = s1_steps + dialogue_turns_nonzero + len(s4_nonzero)

    compiled = {
        "schema": "mrm.modelbench.production_telemetry.v2",
        "extracted_at_utc": prov["extracted_at_utc"],
        "scope_note": (
            "First-party operational multi-model logs collected across Zerocoder & Machine-Readable Marketing Lab "
            "production systems in 2026, compiled deterministically from row-level SHA-256 anonymized JSONL ledgers "
            "in results/raw_inputs/. Event units (interactive agent checkpoints/steps, multi-turn dialogue turns, "
            "and stateless HTTP API calls) are reported both separately by unit and as a pooled count of strictly "
            "non-zero token-consuming LLM events (excluding 29 zero-token empty Codex sessions, 14 zero-token pre-LLM "
            "cron aborts, 2 zero-token HTTP calls, and 1 exact duplicate CSV row)."
        ),
        "pooled_operational_footprint": {
            "total_processed_tokens": grand_total_tokens,
            "total_processed_tokens_billions": round(grand_total_tokens / 1e9, 2),
            "event_counts_by_unit": {
                "interactive_agent_llm_steps_codex": s1_steps,
                "multi_turn_session_turns_nonzero": dialogue_turns_nonzero,
                "stateless_http_api_calls_nonzero": len(s4_nonzero),
                "stateless_http_api_calls_zero_token": len(s4_zero),
            },
            "total_nonzero_llm_events_pooled": pooled_nonzero_events,
            "distinct_model_ecosystems_logged": 4,
            "ecosystems": [
                "OpenAI_GPT_Frontier (Codex CLI & Cross-Harness)",
                "Historical_Claude_Frontier (Project CLI & Monolithic Cron)",
                "Zai_GLM5_Frontier (Extended-Thinking CLI Route)",
                "DeepSeek_V3 (Editorial Draft & Targeted Repair Pipeline)",
            ],
        },
        "stream_1_codex_cli_sessions": stream1,
        "stream_2_multi_vendor_project_harnesses": stream2,
        "stream_3_goliath_monolithic_cron_pathology": stream3,
        "stream_4_prometheus_lite_generator_guard_judge": stream4,
        "stream_5_postmortem_failure_taxonomy": stream5,
    }

    payload = json.dumps(compiled, ensure_ascii=False, indent=2) + "\n"
    OUT.write_text(payload, encoding="utf-8")
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()[:16]
    print(
        f"Compiled {OUT.name} (sha256={digest}): {grand_total_tokens:,} tokens ({compiled['pooled_operational_footprint']['total_processed_tokens_billions']:.2f}B); "
        f"steps={s1_steps:,}, turns={dialogue_turns_nonzero:,}, api_calls_nonzero={len(s4_nonzero):,} (pooled non-zero={pooled_nonzero_events:,})."
    )


if __name__ == "__main__":
    main()
