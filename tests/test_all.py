#!/usr/bin/env python3
"""Unit, Pure-SQL Independence, LaTeX Syntax & Confidentiality Test Suite for MRM-ModelBench v1.0."""
from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TestMrmModelBench(unittest.TestCase):
    def test_production_telemetry_reproducibility(self) -> None:
        prod = json.loads((ROOT / "results/production_multimodel_telemetry.json").read_text(encoding="utf-8"))
        self.assertEqual(prod["pooled_operational_footprint"]["total_processed_tokens"], 23997587060)
        self.assertEqual(prod["pooled_operational_footprint"]["total_nonzero_llm_events_pooled"], 142099)
        self.assertEqual(prod["stream_3_goliath_monolithic_cron_pathology"]["deduplicated_cron_invocations"], 68)
        self.assertEqual(prod["stream_3_goliath_monolithic_cron_pathology"]["distinct_calendar_days"], 64)
        self.assertEqual(prod["stream_3_goliath_monolithic_cron_pathology"]["token_consuming_runs"], 54)
        self.assertEqual(prod["stream_3_goliath_monolithic_cron_pathology"]["error_abort_invocations"], 15)
        self.assertEqual(prod["stream_4_prometheus_lite_generator_guard_judge"]["total_logged_api_calls"], 4563)
        self.assertEqual(prod["stream_4_prometheus_lite_generator_guard_judge"]["nonzero_stateless_api_calls"], 4561)
        self.assertEqual(prod["stream_4_prometheus_lite_generator_guard_judge"]["zero_token_empty_calls"], 2)
        self.assertEqual(
            prod["stream_4_prometheus_lite_generator_guard_judge"]["fresh_context_judge_audits"]["total_section_rewrites_requested"],
            107,
        )
        self.assertEqual(prod["stream_5_postmortem_failure_taxonomy"]["total_learning_postmortems"], 230)
        self.assertEqual(prod["stream_5_postmortem_failure_taxonomy"]["wired_to_law_or_code_contracts"], 229)

    def test_benchmark_450_runs_and_pure_sql_dual_audit(self) -> None:
        summary = json.loads((ROOT / "results/mrm_modelbench_summary.json").read_text(encoding="utf-8"))
        self.assertEqual(summary["scenarios_count"], 45)
        self.assertEqual(summary["models_evaluated"], 5)
        self.assertEqual(summary["total_blind_runs"], 450)
        self.assertEqual(summary["total_atomic_field_checks"], 1350)
        self.assertEqual(
            summary["assumption_sensitivity"]["assumption_2_numeric_rounding_tolerance"]["verdicts_changed_of_450"],
            0,
        )
        v_src = (ROOT / "benchmark/verify_independent_sqlite.py").read_text(encoding="utf-8")
        self.assertNotIn("evaluate_modelbench", v_src.split('"""', 2)[-1])
        res = subprocess.run(
            [sys.executable, str(ROOT / "benchmark/verify_independent_sqlite.py")],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("PURE-SQL STANDALONE SECOND-INSTRUMENT VERIFICATION: PASS", res.stdout)

    def test_latex_and_citation_cff_integrity(self) -> None:
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        self.assertIn("24.00B", cff)
        self.assertNotIn("24.02B", cff)

        tex = (ROOT / "paper/paper_en.tex").read_text(encoding="utf-8")
        bib = (ROOT / "paper/references.bib").read_text(encoding="utf-8")
        # Zero HTML entities (&minus;, &rarr;, etc.) in LaTeX
        self.assertIsNone(re.search(r"&[a-zA-Z]+;", tex), "HTML entity leaked into paper_en.tex")
        # Balanced braces
        self.assertEqual(tex.count("{"), tex.count("}"), "Unbalanced braces in paper_en.tex")
        # Every \cite{} key exists in references.bib
        bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", bib))
        cited_keys = {
            k.strip()
            for grp in re.findall(r"\\cite\{([^}]+)\}", tex)
            for k in grp.split(",")
        }
        self.assertEqual(cited_keys, bib_keys)
        # Verify tabular column counts match unescaped '&' separators on every data row
        for m in re.finditer(r"\\begin\{tabular\}\{((?:[^{}]|\{[^{}]*\})+)\}(.*?)\\end\{tabular\}", tex, re.S):
            col_spec = re.sub(r"\{[^}]*\}", "", m.group(1))
            ncols = len([c for c in col_spec if c in "lcrp"])
            for ln in m.group(2).splitlines():
                s = ln.strip()
                if not s or s in (r"\toprule", r"\midrule", r"\bottomrule"):
                    continue
                amps = len(re.findall(r"(?<!\\)&", s))
                self.assertEqual(amps, ncols - 1, f"Tabular column mismatch ({amps+1} vs {ncols}): {s}")

    def test_zero_confidentiality_ban_or_codename_leaks(self) -> None:
        forbidden = re.compile(
            r"getcourse|геткурс|176\.53\.|y0__wgBE|sk-or-v1-|/home/pulsius|/mnt/i/|getbb\.app|"
            r"claude-fable|gpt-6\.1-sol|gpt-6\.2-sol|gpt-6-luna|gpt-6-astra|gpt-5\.6-terra",
            re.I,
        )
        for p in sorted(ROOT.rglob("*")):
            if not p.is_file() or "__pycache__" in p.parts or ".git" in p.parts:
                continue
            if p.name == "test_all.py":
                continue
            if p.suffix in (".md", ".txt", ".json", ".jsonl", ".html", ".tex", ".bib", ".cff", ".svg", ".py", ".mjs"):
                txt = p.read_text(encoding="utf-8", errors="ignore")
                m = forbidden.search(txt)
                self.assertIsNone(m, f"Confidentiality or codename leak in {p.relative_to(ROOT)}: {m.group(0) if m else ''}")


if __name__ == "__main__":
    unittest.main()
