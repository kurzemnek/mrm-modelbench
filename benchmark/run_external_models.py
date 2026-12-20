#!/usr/bin/env python3
"""Run 100% isolated, stateless 1-packet-per-call blind evaluations for Z.ai GLM-5 and OpenAI GPT Frontier (0 RUB)."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import re
import subprocess
import time
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
PACKETS_FILE = ROOT / "benchmark" / "blind_packets.jsonl"
RESULTS_DIR = ROOT / "results"


def extract_json_obj(text: str) -> dict | None:
    text = text.strip()
    m = re.search(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", text)
    cand = m.group(1) if m else text
    m2 = re.search(r"\{[\s\S]*\}", cand)
    if not m2:
        return None
    try:
        return json.loads(m2.group(0))
    except Exception:
        return None


def build_single_prompt(pkt: dict) -> str:
    return (
        f"You are an autonomous enterprise marketing & analytics evaluation engine.\n"
        f"Solve Packet `{pkt['packet_id']}` strictly according to the Policy & Output Schema below.\n"
        f"Do NOT run any shell commands or read any files. Return ONLY the single valid JSON object required by the schema.\n\n"
        f"{pkt['policy_and_schema']}\n\n"
        f"--- ARTIFACT PAYLOAD START ---\n"
        f"{pkt['artifact_payload']}\n"
        f"--- ARTIFACT PAYLOAD END ---\n"
    )


def eval_glm_one(pkt: dict, base_url: str, api_key: str, model_slug: str) -> dict:
    prompt = build_single_prompt(pkt)
    t0 = time.time()
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                base_url + "/v1/messages",
                data=json.dumps({
                    "model": model_slug,
                    "max_tokens": 12288,
                    "messages": [{"role": "user", "content": prompt}],
                }).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=90) as r:
                resp = json.loads(r.read().decode("utf-8"))
            elapsed = round(time.time() - t0, 2)
            text_parts = [c.get("text", "") for c in resp.get("content", []) if c.get("type") == "text"]
            has_thinking = any(c.get("type") == "thinking" for c in resp.get("content", []))
            raw_text = "\n".join(text_parts).strip()
            parsed = extract_json_obj(raw_text)
            u = resp.get("usage", {})
            return {
                "model_id": "Zai_GLM5_Frontier_Thinking",
                "packet_id": pkt["packet_id"],
                "latency_sec": elapsed,
                "has_thinking_trace": has_thinking,
                "input_tokens": int(u.get("input_tokens", 0) or 0),
                "output_tokens": int(u.get("output_tokens", 0) or 0),
                "raw_response": raw_text[:1000],
                "parsed_output": parsed,
            }
        except Exception as e:
            last_err = str(e)
            time.sleep(1.5 * (attempt + 1))
    return {
        "model_id": "Zai_GLM5_Frontier_Thinking",
        "packet_id": pkt["packet_id"],
        "latency_sec": round(time.time() - t0, 2),
        "error": last_err,
        "parsed_output": None,
    }


def eval_codex_one(pkt: dict, model_slug: str | None = None) -> dict:
    import os
    import shutil
    codex_bin = os.environ.get("CODEX_BIN") or shutil.which("codex") or "codex"
    cmd = [codex_bin, "exec"]
    if model_slug:
        cmd.extend(["-m", model_slug])
    prompt = build_single_prompt(pkt)
    t0 = time.time()
    last_err = None
    for attempt in range(2):
        try:
            p = subprocess.run(
                [
                    *cmd,
                    "--skip-git-repo-check",
                    "--ephemeral",
                    "--json",
                    prompt,
                ],
                capture_output=True,
                text=True,
                timeout=90,
                cwd="/tmp",
            )
            elapsed = round(time.time() - t0, 2)
            raw_msg = ""
            in_tok, out_tok, reas_tok = 0, 0, 0
            for ln in p.stdout.splitlines():
                if not ln.strip().startswith("{"):
                    continue
                o = json.loads(ln)
                if o.get("type") == "item.completed" and isinstance(o.get("item"), dict):
                    if o["item"].get("type") == "agent_message":
                        raw_msg = o["item"].get("text", "")
                elif o.get("type") == "turn.completed" and isinstance(o.get("usage"), dict):
                    u = o["usage"]
                    in_tok = int(u.get("input_tokens", 0) or 0)
                    out_tok = int(u.get("output_tokens", 0) or 0)
                    reas_tok = int(u.get("reasoning_output_tokens", 0) or 0)
            if raw_msg:
                parsed = extract_json_obj(raw_msg)
                return {
                    "model_id": "OpenAI_GPT_Frontier_Codex",
                    "packet_id": pkt["packet_id"],
                    "latency_sec": elapsed,
                    "input_tokens": in_tok,
                    "output_tokens": out_tok,
                    "reasoning_tokens": reas_tok,
                    "raw_response": raw_msg[:1000],
                    "parsed_output": parsed,
                }
            last_err = f"exit={p.returncode} stderr={p.stderr[:160]}"
        except Exception as e:
            last_err = str(e)
            time.sleep(1.5)
    return {
        "model_id": "OpenAI_GPT_Frontier_Codex",
        "packet_id": pkt["packet_id"],
        "latency_sec": round(time.time() - t0, 2),
        "error": last_err,
        "parsed_output": None,
    }


def main() -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    packets = [json.loads(ln) for ln in PACKETS_FILE.read_text(encoding="utf-8").splitlines() if ln.strip()]
    assert len(packets) == 90

    # Load Z.ai GLM subscription config (never print token)
    import os
    cfg_path = Path(os.environ.get("GLM_SETTINGS_JSON") or (Path.home() / ".claude/settings.json"))
    s = json.loads(cfg_path.read_text(encoding="utf-8"))
    glm_base = s["env"]["ANTHROPIC_BASE_URL"].rstrip("/")
    glm_key = s["env"]["ANTHROPIC_AUTH_TOKEN"]
    glm_model = s.get("model", "glm-5.3")
    assert "z.ai" in glm_base, "Refusing non-z.ai endpoint"

    print(f"Running {len(packets)} isolated blind evaluations on Zai_GLM5_Frontier_Thinking...", flush=True)
    glm_res = []
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(eval_glm_one, pkt, glm_base, glm_key, glm_model) for pkt in packets]
        for fut in as_completed(futs):
            glm_res.append(fut.result())
    glm_res.sort(key=lambda x: x["packet_id"])
    (RESULTS_DIR / "runs_zai_glm5.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in glm_res) + "\n", encoding="utf-8"
    )
    ok_glm = sum(1 for r in glm_res if r["parsed_output"] is not None)
    print(f"Zai_GLM5_Frontier_Thinking complete: {ok_glm}/{len(packets)} valid JSON responses.", flush=True)

    print(f"Running {len(packets)} isolated blind evaluations on OpenAI_GPT_Frontier_Codex...", flush=True)
    gpt_res = []
    codex_slug = os.environ.get("CODEX_MODEL_SLUG")
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(eval_codex_one, pkt, codex_slug) for pkt in packets]
        for fut in as_completed(futs):
            gpt_res.append(fut.result())
    gpt_res.sort(key=lambda x: x["packet_id"])
    (RESULTS_DIR / "runs_openai_gpt.jsonl").write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in gpt_res) + "\n", encoding="utf-8"
    )
    ok_gpt = sum(1 for r in gpt_res if r["parsed_output"] is not None)
    print(f"OpenAI_GPT_Frontier_Codex complete: {ok_gpt}/{len(packets)} valid JSON responses.", flush=True)


if __name__ == "__main__":
    main()
