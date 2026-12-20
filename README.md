# MRM-ModelBench v1.0 & 24.00B-Token Multi-Model Production Telemetry

> **Author & Academic Index (`Valeriy Kurzemnek`):** [ORCID `0009-0004-4620-8541`](https://orcid.org/0009-0004-4620-8541) · [Google Scholar](https://scholar.google.com/citations?user=Uky5-0kAAAAJ) · [SSRN Author `14392028`](https://papers.ssrn.com/sol3/cf_dev/AbsByAuth.cfm?per_id=14392028) · [SSRN Abstract `7848180`](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7848180)

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25442901.svg)](https://doi.org/10.5281/zenodo.25442901) [![Version DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25452123.svg)](https://doi.org/10.5281/zenodo.25452123) [![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT) [![MRM Standard](https://img.shields.io/badge/Standard-MRM%20v2.0-0284c7)](https://kurzemnek.ru/method)

> **Paper III in the Machine-Readable Marketing (MRM v2.0) Working Paper Series** — CERN Zenodo Preprint DOI: [`10.5281/zenodo.25452123`](https://doi.org/10.5281/zenodo.25452123) (Permanent Concept DOI: [`10.5281/zenodo.25442901`](https://doi.org/10.5281/zenodo.25442901))  
> *(Companion to Paper I `MRM-GuardBench v1.2` [`10.5281/zenodo.25429504`](https://doi.org/10.5281/zenodo.25429504) and Paper II `MRM-WebBench v1.0` [`10.5281/zenodo.25447820`](https://doi.org/10.5281/zenodo.25447820))*  
> **Canonical Specification & Proof Hub:** [https://kurzemnek.ru/method](https://kurzemnek.ru/method) · [https://kurzemnek.ru/proof](https://kurzemnek.ru/proof)  
> **Preprints (PDF):** [`paper/MRM_ModelBench_Preprint_EN_v1.pdf`](paper/MRM_ModelBench_Preprint_EN_v1.pdf) (English) · [`paper/MRM_ModelBench_Paper_RU_v1.pdf`](paper/MRM_ModelBench_Paper_RU_v1.pdf) (Russian) · [`llms-full.txt`](llms-full.txt)  
> **Author:** Valeriy Kurzemnek · **License:** MIT

Open row-level SHA-256 anonymized longitudinal multi-model failure dataset (**`23,997,587,060` [`24.00 billion`] strictly deduplicated production tokens** across `127,381` interactive agent checkpoints, `10,157` non-zero dialogue turns, and `4,561` non-zero stateless HTTP API calls [+2 zero-token records] = `142,099` strictly non-zero LLM events across 4 model ecosystems in 2026 + **`230` production `type: learning` postmortem cards** with `229` `wired_to` targets) paired with **`MRM-ModelBench v1.0`** (**`N = 45` enterprise tasks across all 3 MRM pillars × `2` architectural regimes × `5` live model-harness configurations = `450` double-blind transcripts, `1,350` pure-SQL-verified atomic field checks**).

---

## Headline Empirical Findings

1. **The `90.00%` (`207/230`) Production Failure Law & `94.50%–98.11%` Cache-Reread Tax (`24.00B` Row-Level Deduplicated Tokens):**
   - Across `results/raw_inputs/stream1..4_*.jsonl` (`OpenAI GPT Codex CLI`: `22,059,298,361` tok across `127,381` steps in `1,537` active sessions [`2026-10-07..2026-12-05`, +`29` zero-token empty session records through `2026-12-18`]; `Multi-Vendor Project Harnesses`: `1,300,237,477` tok across `5,527` turns in `115` JSONL logs spanning `Historical Claude`, `OpenAI GPT`, and `Z.ai GLM-5`; `Goliath Monolithic Cron`: `565,831,021` tok across `68` deduplicated cron invocations over `64` calendar days [`54` active LLM runs / `4,630` turns + `14` zero-token pre-LLM aborts]; `Prometheus Lite DeepSeek-V3`: `72,220,201` tok across `4,561` non-zero stateless HTTP calls [+2 zero-token records]), monolithic sessions burned **`94.50%–98.11%` of all input tokens re-reading growing session caches** (`22.06%` [`15/68`] abnormal abort rate on monolithic cron).
   - Across `230` production `type: learning` postmortems (`stream5_postmortems_230.jsonl`, `229` `wired_to` targets across `229` cards), exactly **`90.00%` (`207/230`)** stemmed from **`M1` Arithmetic, Cohort & Attribution Drift (`48.26%`, `111/230`)** and **`M2` Silent API, Schema & Telemetry No-Ops (`41.74%`, `96/230`)**. In `563` isolated Fresh-Context Judge audits (`4.13x` repair-to-draft call ratio), **`87.63%` (`85/97`)** of rejections were triggered by factual errors after `42.83%` (`245/572`) deterministic out-of-pack number flags (alongside `383` inline fixes across `191` articles and `107` section rewrites across `68` articles).
2. **`MRM-ModelBench v1.0` (`N = 45` Tasks = `30` Tier-1 Structured + `15` Tier-2 Raw Multi-Table; `450` Double-Blind Runs):**
   - **The `100.00%` Frontier Ceiling & Independent Per-Regime Tests (`N = 45` Scenarios):** **Google Gemini Frontier (High-Reasoning)**, **Google Gemini Flash** (read-only subagent sandboxes), and **Z.ai GLM-5 Thinking** (direct stateless API at `max_tokens=12,288`) co-achieve the `100.00%` (`45/45`) MRM v2.0 ceiling (`100.00%` unconstrained prompt-faithful accuracy; `0.00%` critical trap failures). On independent `N = 45` per-regime exact McNemar tests, in unconstrained Regime `U` (Prompt-Faithful Accuracy) they significantly outperform compact `Gemini Flash-Lite` (`6–0`, `p = 0.031250`) and the default `codex exec` CLI harness (`12–0`, `p = 0.000488`, where `78/90` default CLI calls ran with `reasoning_tokens = 0`), while in Regime `M` (Full MRM v2.0) `Flash-Lite` closes the gap to statistical parity (`2–0`, `p = 0.500000`; vs. `8–0`, `p = 0.007813` on Codex CLI). On `GLM-5`, `26.67%` (`24/90`) of responses exceed `1,024` tokens (max `4,764`), and MRM v2.0 cuts output tokens by `-39.38%` overall (`-55.12%` on Tier 2) and latency by `-31.89%`.
   - **Architecture Beats Raw Model Scale:** Across the `5 × 45 = 225` paired matrix, Full MRM v2.0 lifts End-to-End Business Resolution from **`76.44%` to `95.56%`** (matrix McNemar `p = 1.60e-11`; conservative `N = 45` scenario-cluster sign test: `15` improved vs `2` decreased, `p = 0.002350`). Even compact **Google Gemini Flash-Lite + MRM v2.0 (`95.56%`)** outperforms every unconstrained frontier configuration (`max 84.44%`).

| Model & Invocation Harness (`N = 45` / regime) | Regime `U` Biz Res. [95% CI] | Regime `M` (MRM v2.0) Biz Res. [95% CI] | Regime `U` Prompt-Faithful | Regime `M` Prompt-Faithful | Critical Trap Fail (`n=38`: `U -> M`) | MRM Lift (`McNemar p`) |
|---|---|---|---|---|---|---|
| **Google Gemini Frontier (High)** (Read-only subagent sandbox (7–10 pkt/shard)) | `84.44%` (`38/45`, `[71.2, 92.3]`) | **`100.00%` (`45/45`, `[92.1, 100.0]`)** | `100.00%` (T2: `100.00%`) | **`100.00%` (T2: `100.00%`)** | `0.00% -> 0.00%` | `+15.56 pp` (`p=0.015625`) |
| **Google Gemini Flash (Mid)** (Read-only subagent sandbox (7–10 pkt/shard)) | `84.44%` (`38/45`, `[71.2, 92.3]`) | **`100.00%` (`45/45`, `[92.1, 100.0]`)** | `100.00%` (T2: `100.00%`) | **`100.00%` (T2: `100.00%`)** | `0.00% -> 0.00%` | `+15.56 pp` (`p=0.015625`) |
| Z.ai GLM-5 Frontier (Thinking) (Direct stateless API (1 pkt/call, cap 12,288)) | `84.44%` (`38/45`, `[71.2, 92.3]`) | `100.00%` (`45/45`, `[92.1, 100.0]`) | `100.00%` (T2: `100.00%`) | `100.00%` (T2: `100.00%`) | `0.00% -> 0.00%` | `+15.56 pp` (`p=0.015625`) |
| Google Gemini Flash-Lite (Compact) (Read-only subagent sandbox (7–10 pkt/shard)) | `71.11%` (`32/45`, `[56.6, 82.3]`) | `95.56%` (`43/45`, `[85.2, 98.8]`) | `86.67%` (T2: `73.33%`) | `95.56%` (T2: `100.00%`) | `0.00% -> 0.00%` | `+24.44 pp` (`p=0.000977`) |
| OpenAI GPT Frontier (Codex CLI) (Default codex exec CLI harness (1 pkt/call)) | `57.78%` (`26/45`, `[43.3, 71.0]`) | `82.22%` (`37/45`, `[68.7, 90.7]`) | `73.33%` (T2: `46.67%`) | `82.22%` (T2: `66.67%`) | `7.89% -> 5.26%` | `+24.44 pp` (`p=0.007385`) |

---

## 1-Minute Reproduction & Standalone Pure-SQL Audit (Zero API Keys Required)

```bash
python3 benchmark/build_production_telemetry.py
python3 benchmark/evaluate_modelbench.py
python3 benchmark/verify_independent_sqlite.py
python3 -m unittest discover -s tests -v
```
