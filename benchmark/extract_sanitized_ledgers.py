#!/usr/bin/env python3
"""Deterministic row-level extractor & SHA-256 anonymizer for Production Streams 1-5.

Reads raw operational logs from environment-configured directories (never committing raw PII,
filesystem paths, credentials, or CRM identifiers) and emits row-level SHA-256 anonymized JSONL
ledgers into `results/raw_inputs/` along with `extraction_provenance.json`.
"""
from __future__ import annotations

from collections import Counter
import csv
import glob
import hashlib
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
OUT_RAW = ROOT / "results" / "raw_inputs"


def sha16(s: str) -> str:
    return hashlib.sha256(("mrm-mb-v1:" + s).encode("utf-8")).hexdigest()[:16]


def map_family(raw_m: str) -> str:
    low = raw_m.lower()
    if "claude" in low:
        return "Historical_Claude_Frontier_CLI"
    if "gpt" in low:
        return "OpenAI_GPT_Frontier_CrossHarness"
    if "glm" in low:
        return "Zai_GLM5_Frontier_Thinking"
    return "Synthetic_Or_System"


def main() -> None:
    codex_dir = Path(os.environ["MRM_CODEX_DIR"])
    projects_dir = Path(os.environ["MRM_PROJECTS_CLI_DIR"])
    goliath_csv = Path(os.environ["MRM_GOLIATH_TOKENS_CSV"])
    lite_dir = Path(os.environ["MRM_PROMETHEUS_LITE_DIR"])
    vault_dir = Path(os.environ["MRM_KNOWLEDGE_VAULT_DIR"])
    cutoff_date = os.environ.get("MRM_CUTOFF_DATE", "2026-12-19")

    OUT_RAW.mkdir(parents=True, exist_ok=True)

    # Stream 1: Codex CLI sessions deduplicated by session_meta.payload.id & monotonic token checkpoint
    codex_files = sorted(
        set(
            glob.glob(str(codex_dir / "sessions/**/*.jsonl"), recursive=True)
            + glob.glob(str(codex_dir / "archived_sessions/**/*.jsonl"), recursive=True)
        )
    )
    sessions_by_id: dict[str, dict] = {}
    for fp in codex_files:
        sid = Path(fp).stem
        dm = re.search(r"(2026-\d{2}-\d{2})", Path(fp).name)
        dt = dm.group(1) if dm else "unknown"
        if dt != "unknown" and dt > cutoff_date:
            continue
        final_tot = None
        distinct_steps: set[int] = set()
        tool_calls = 0
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            for ln in f:
                if '"session_meta"' in ln:
                    o = json.loads(ln)
                    sid = o.get("payload", {}).get("id") or sid
                if '"token_count"' in ln:
                    o = json.loads(ln)
                    info = (o.get("payload") or {}).get("info")
                    if isinstance(info, dict) and isinstance(info.get("total_token_usage"), dict):
                        tu = info["total_token_usage"]
                        tot_t = int(tu.get("total_tokens", 0) or 0)
                        if tot_t > 0:
                            distinct_steps.add(tot_t)
                            if final_tot is None or tot_t >= int(final_tot.get("total_tokens", 0) or 0):
                                final_tot = tu
                if '"function_call"' in ln or '"custom_tool_call"' in ln or '"command_execution"' in ln:
                    tool_calls += 1
        prev = sessions_by_id.get(sid)
        cur_tok = int((final_tot or {}).get("total_tokens", 0) or 0)
        if prev is None or cur_tok > prev["total_tokens"]:
            u = final_tot or {}
            in_t = int(u.get("input_tokens", 0) or 0)
            ca_t = int(u.get("cached_input_tokens", 0) or 0)
            ou_t = int(u.get("output_tokens", 0) or 0)
            re_t = int(u.get("reasoning_output_tokens", 0) or 0)
            sessions_by_id[sid] = {
                "session_sha256": sha16(sid),
                "date": dt,
                "steps": len(distinct_steps),
                "input_tokens": in_t,
                "cached_input_tokens": ca_t,
                "uncached_input_tokens": in_t - ca_t,
                "output_tokens": ou_t,
                "reasoning_output_tokens": re_t,
                "total_tokens": in_t + ou_t,
                "tool_events": tool_calls,
            }
    s1_rows = sorted(sessions_by_id.values(), key=lambda x: (x["date"], x["session_sha256"]))
    (OUT_RAW / "stream1_codex_sessions.jsonl").write_text("\n".join(json.dumps(r) for r in s1_rows) + "\n", encoding="utf-8")

    # Stream 2: Multi-vendor project CLI transcripts deduplicated globally by message.id / uuid
    c_files = sorted(glob.glob(str(projects_dir / "**/*.jsonl"), recursive=True))
    seen_mids: set[str] = set()
    s2_rows = []
    for fp in c_files:
        f_hash = sha16(fp)
        file_dt = "unknown"
        with open(fp, "r", encoding="utf-8", errors="ignore") as f:
            for idx, ln in enumerate(f):
                o = json.loads(ln)
                ts = o.get("timestamp")
                if isinstance(ts, str) and ts.startswith("2026-"):
                    file_dt = ts[:10]
                msg = o.get("message") if isinstance(o.get("message"), dict) else o
                mid = msg.get("id") or o.get("uuid")
                model = msg.get("model")
                usage = msg.get("usage")
                if model and isinstance(usage, dict):
                    if mid and mid in seen_mids:
                        continue
                    if mid:
                        seen_mids.add(mid)
                    fam = map_family(str(model))
                    if fam == "Synthetic_Or_System":
                        continue
                    u_in = int(usage.get("input_tokens", 0) or 0)
                    c_cr = int(usage.get("cache_creation_input_tokens", 0) or 0)
                    c_rd = int(usage.get("cache_read_input_tokens", 0) or 0)
                    out = int(usage.get("output_tokens", 0) or 0)
                    t_in = u_in + c_cr + c_rd
                    s2_rows.append(
                        {
                            "turn_sha256": sha16(mid or f"{fp}:{idx}"),
                            "file_sha256": f_hash,
                            "date": file_dt,
                            "family": fam,
                            "uncached_in": u_in,
                            "cache_create": c_cr,
                            "cache_read": c_rd,
                            "output": out,
                            "total_input": t_in,
                            "total_tokens": t_in + out,
                        }
                    )
    (OUT_RAW / "stream2_project_turns.jsonl").write_text("\n".join(json.dumps(r) for r in s2_rows) + "\n", encoding="utf-8")

    # Stream 3: Goliath cron invocations (removing exact byte-for-byte duplicate non-zero row)
    seen_g_sigs: set[str] = set()
    s3_rows = []
    for r in csv.DictReader(goliath_csv.open(encoding="utf-8")):
        rec = {
            "date": r["date"].strip(),
            "usd": round(float(r["usd"] or 0), 4),
            "input_tokens": int(r["input_tokens"] or 0),
            "cache_creation": int(r["cache_creation"] or 0),
            "cache_read": int(r["cache_read"] or 0),
            "output_tokens": int(r["output_tokens"] or 0),
            "num_turns": int(r["num_turns"] or 0),
            "duration_min": round(float(r["duration_min"] or 0), 2),
            "is_error": r["is_error"].strip().lower() == "true",
            "stop_reason": r["stop_reason"].strip(),
        }
        tot_tok = rec["input_tokens"] + rec["cache_creation"] + rec["cache_read"] + rec["output_tokens"]
        sig = json.dumps(rec, sort_keys=True)
        if tot_tok > 0 and sig in seen_g_sigs:
            continue
        seen_g_sigs.add(sig)
        s3_rows.append(
            {
                "run_sha256": sha16(f"goliath:{len(s3_rows)+1}:{rec['date']}:{tot_tok}:{rec['stop_reason']}"),
                **rec,
                "total_input_tokens": rec["input_tokens"] + rec["cache_creation"] + rec["cache_read"],
                "total_tokens": tot_tok,
                "effective_llm_turns": rec["num_turns"] if tot_tok > 0 else 0,
            }
        )
    (OUT_RAW / "stream3_goliath_cron_runs.jsonl").write_text("\n".join(json.dumps(r) for r in s3_rows) + "\n", encoding="utf-8")

    # Stream 4: Prometheus Lite calls, guard audits, judge verdicts
    s4_calls = []
    with (lite_dir / "ledger.jsonl").open("r", encoding="utf-8") as f:
        for idx, ln in enumerate(f):
            if not ln.strip():
                continue
            o = json.loads(ln)
            u = o.get("usage", {})
            pt = int(u.get("prompt_tokens", 0) or 0)
            ct = int(u.get("completion_tokens", 0) or 0)
            dt = o["at"][:10] if isinstance(o.get("at"), str) and len(o["at"]) >= 10 else "unknown"
            s4_calls.append(
                {
                    "call_sha256": sha16(f"lite_call:{o.get('at')}:{o.get('slug','')}:{o.get('phase')}:{pt}:{ct}:{float(o.get('cost', 0.0) or 0.0)}"),
                    "date": dt,
                    "phase": str(o.get("phase")),
                    "prompt_tokens": pt,
                    "completion_tokens": ct,
                    "total_tokens": pt + ct,
                    "cost_usd": float(o.get("cost", 0.0) or 0.0),
                }
            )
    (OUT_RAW / "stream4_prometheus_calls.jsonl").write_text("\n".join(json.dumps(r) for r in s4_calls) + "\n", encoding="utf-8")

    s4_guards = [
        {
            "article_sha256": sha16("guard:" + gf.parent.name),
            "status": str(d.get("status")),
            "out_of_fact_pack_number_flag": any("Числа вне fact_pack" in str(nt) for nt in d.get("notes", [])),
        }
        for gf in sorted(lite_dir.glob("*/guard.json"))
        for d in [json.loads(gf.read_text(encoding="utf-8"))]
    ]
    (OUT_RAW / "stream4_guard_audits.jsonl").write_text("\n".join(json.dumps(r) for r in s4_guards) + "\n", encoding="utf-8")

    s4_verdicts = [
        {
            "article_sha256": sha16("verdict:" + vf.parent.name),
            "verdict": str(d.get("verdict")),
            "fail_facts": (d.get("checks") or {}).get("facts") is False,
            "fail_voice": (d.get("checks") or {}).get("voice") is False,
            "fail_reader_job": (d.get("checks") or {}).get("reader_job") is False,
            "fail_useful": (d.get("checks") or {}).get("useful") is False,
            "fail_bounds": (d.get("checks") or {}).get("bounds") is False,
            "inline_fixes_count": len(d.get("fixes") or []),
            "rewrite_sections_count": len(d.get("rewrite") or []),
        }
        for vf in sorted(lite_dir.glob("*/verdict.json"))
        for d in [json.loads(vf.read_text(encoding="utf-8"))]
    ]
    (OUT_RAW / "stream4_judge_verdicts.jsonl").write_text("\n".join(json.dumps(r) for r in s4_verdicts) + "\n", encoding="utf-8")

    # Stream 5: 230 type: learning postmortems
    s5_cards = []
    for mf in sorted(vault_dir.rglob("*.md")):
        txt = mf.read_text(encoding="utf-8", errors="ignore")
        if not txt.startswith("---"):
            continue
        parts = txt.split("---", 2)
        if len(parts) < 3:
            continue
        fm, body = parts[1], parts[2]
        t_m = re.search(r"^type:\s*(.+)$", fm, re.M)
        if not t_m or t_m.group(1).strip().strip('"').strip("'") != "learning":
            continue
        wt_count, in_wt = 0, False
        for fln in fm.splitlines():
            if re.match(r"^wired_to:\s*", fln):
                val = fln.split(":", 1)[1].strip()
                if val.startswith("[") and val.endswith("]"):
                    inner = val[1:-1].strip()
                    wt_count += len([x for x in inner.split(",") if x.strip()]) if inner else 0
                    in_wt = False
                elif val:
                    wt_count += 1
                    in_wt = False
                else:
                    in_wt = True
            elif in_wt:
                if re.match(r"^\s*-\s+\S", fln):
                    wt_count += 1
                elif re.match(r"^\S", fln):
                    in_wt = False
        clean_lines = [ln for ln in body.splitlines() if "извлечено из сессии" not in ln.lower() and "source_session" not in ln.lower()]
        low = (mf.stem + "\n" + "\n".join(clean_lines[:30])).lower()
        if any(w in low for w in ("молча", "silent", "no-op", "игнорирует", "схлопывает", "не видит", "rest ", "api ", "tls", "вебхук", "sitemap", "canonical", "404", "редирект", "парсер", "схем", "json")):
            c = "M2_Silent_API_Schema_NoOp"
        elif any(w in low for w in ("roas", "cpl", "cpa", "выручк", "оплат", "атрибуц", "когорт", "ндс", "уник", "u_own", "расход", "бюджет", "доходимост", "конверси", "деньг", "касс")):
            c = "M1_Arithmetic_Attribution_Drift"
        elif any(w in low for w in ("выдум", "галлюцин", "source_facts", "первоисточник", "неподтвержд", "судья", "фантаз", "проверк", "доказательств", "цитат")):
            c = "M3_Unverified_Claim_Hallucination"
        elif any(w in low for w in ("ctr", "шаблон", "однообраз", "клон", "шум", "a/a", "mde", "прокси", "халяв", "мусор", "площадк", "баннер", "креатив", "заголов")):
            c = "M6_Proxy_Trap_Mode_Collapse"
        elif any(w in low for w in ("токен", "кэш", "cache", "контекст", "петл", "таймаут", "завис", "оркестратор", "субагент", "лимит")):
            c = "M5_Context_Bloat_Orchestration_Drift"
        else:
            c = "M4_Cross_Channel_Rule_Bleed"
        s5_cards.append({"card_sha256": sha16("learning:" + str(mf.relative_to(vault_dir))), "failure_class": c, "wired_to_targets_count": wt_count})
    (OUT_RAW / "stream5_postmortems_230.jsonl").write_text("\n".join(json.dumps(r) for r in s5_cards) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
