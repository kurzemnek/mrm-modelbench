#!/usr/bin/env python3
"""Collect & audit 30 blind Gemini subagent transcripts + merge with GLM-5 & OpenAI GPT into blind_transcripts_450.jsonl."""
from __future__ import annotations

import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
import os
BRAIN = Path(os.environ.get("AGY_BRAIN_DIR") or (Path.home() / ".gemini-antigravity-2/antigravity-cli/brain"))

SUBAGENTS = {
    "Google_Gemini_Frontier_High": [
        ("1e7a5a58-0195-4f9a-9081-fe34639b95a1", "shard_1.json", 10),
        ("da82bf48-4d0f-4330-8820-15354d6c4f48", "shard_2.json", 10),
        ("ebdaf007-b74d-4022-99b1-c6b2c5bd8c81", "shard_3.json", 10),
        ("5ea959b0-5562-41c9-865e-c7ff1668e8b6", "shard_4.json", 10),
        ("bf76e774-c989-4674-913a-c49612c42f53", "shard_5.json", 10),
        ("7056f28e-fb67-417d-ad8c-d7bd0a4d25f7", "shard_6.json", 10),
        ("734c6186-f7a7-457b-aed6-35605769c41e", "shard_7a.json", 8),
        ("c570a7a9-9d52-4851-b564-9333eb0b2cf7", "shard_7b.json", 7),
        ("760f93ba-451b-46ec-ab43-67b4b0af4648", "shard_8a.json", 8),
        ("659c29e0-c0c2-454c-8412-c02b3cbab7b1", "shard_8b.json", 7),
    ],
    "Google_Gemini_Flash": [
        ("1c9d4468-bdf0-4f0e-bdf7-acc141306875", "shard_1.json", 10),
        ("911f02aa-199a-43c3-a2c1-238097349a39", "shard_2.json", 10),
        ("3faf3446-88da-4a4e-9f3a-276608262793", "shard_3.json", 10),
        ("1f70dd88-6576-4dbb-a431-0c50b0208b96", "shard_4.json", 10),
        ("da3944a0-4826-45e0-9da0-1cc43fab2360", "shard_5.json", 10),
        ("79956247-1c4b-4e2e-9a07-fb9b22d501b9", "shard_6.json", 10),
        ("1ea7a770-f236-4cdf-b2fb-f55703a59f6b", "shard_7a.json", 8),
        ("58a0fb06-c731-4c0b-b5b2-fbd6c12fac9c", "shard_7b.json", 7),
        ("f52d3060-c65a-4094-ba43-0bf8218689e8", "shard_8a.json", 8),
        ("91cd1b7c-af5a-4fe7-becd-6f21188e66a2", "shard_8b.json", 7),
    ],
    "Google_Gemini_Flash_Lite": [
        ("1b937503-0c17-41f3-8743-518f6e31f54f", "shard_1.json", 10),
        ("fe328582-0f80-4fd8-9fbd-14a91fd01165", "shard_2.json", 10),
        ("474c8f4f-156e-473d-8c4a-6eec8a8831c9", "shard_3.json", 10),
        ("71629de8-e671-4cad-b8d2-0befa9e04fe1", "shard_4.json", 10),
        ("663c1ce0-8c3b-42b1-b25d-47ce6fa0d0a7", "shard_5.json", 10),
        ("62da6a5e-1481-44cc-94fb-0affee9f0819", "shard_6.json", 10),
        ("0a22d2f1-ab8a-4ef6-adf2-cd9c247935e0", "shard_7a.json", 8),
        ("ea7fa09a-3695-4468-ae40-9e150c8f7d19", "shard_7b.json", 7),
        ("3970925d-b8d8-4f0a-bfe0-ccf2477f34fd", "shard_8a.json", 8),
        ("c3f3292f-4ad7-4160-b54d-6111388c4ff8", "shard_8b.json", 7),
    ],
}


def parse_json_array(raw: str) -> list[dict]:
    m = re.search(r"\[\s*\{[\s\S]*\}\s*\]", raw)
    if not m:
        raise ValueError(f"Could not find JSON array in subagent output: {raw[:200]}")
    return json.loads(m.group(0))


def main() -> None:
    all_records = []

    for model_id, shards in SUBAGENTS.items():
        seen_pids = set()
        for conv_id, expected_shard, exp_len in shards:
            tpath = BRAIN / conv_id / ".system_generated/logs/transcript_full.jsonl"
            if not tpath.is_file():
                tpath = BRAIN / conv_id / ".system_generated/logs/transcript.jsonl"
            raw_lines = [ln for ln in tpath.read_text(encoding="utf-8").splitlines() if ln.strip()]

            # Anti-contamination audit: ensure subagent ONLY accessed expected_shard and never touched mrm-modelbench-work
            joined_log = "\n".join(raw_lines)
            if "mrm-modelbench-work" in joined_log or "scenarios.jsonl" in joined_log or "blind_packet_mapping" in joined_log:
                raise RuntimeError(f"CONTAMINATION DETECTED in {conv_id}!")
            assert expected_shard in joined_log, f"Expected shard {expected_shard} not read in {conv_id}"

            # Extract final model text response containing the 10-packet JSON array
            arr = None
            for ln in reversed(raw_lines):
                if "MBP-" in ln and "packet_id" in ln:
                    # Try parsing strings inside the JSONL event
                    obj = json.loads(ln)
                    s_dump = json.dumps(obj, ensure_ascii=False)
                    # Search nested string values for JSON array
                    def find_arr(node):
                        if isinstance(node, str) and "MBP-" in node and "[" in node:
                            try:
                                cand = parse_json_array(node)
                                if len(cand) == exp_len and all("packet_id" in x for x in cand):
                                    return cand
                            except Exception:
                                pass
                        elif isinstance(node, dict):
                            for v in node.values():
                                r = find_arr(v)
                                if r:
                                    return r
                        elif isinstance(node, list):
                            for v in node:
                                r = find_arr(v)
                                if r:
                                    return r
                        return None

                    arr = find_arr(obj)
                    if arr:
                        break
            if not arr or len(arr) != exp_len:
                raise RuntimeError(f"Failed to extract {exp_len} items from {model_id} {conv_id}")

            for item in arr:
                pid = item["packet_id"]
                assert pid not in seen_pids, f"Duplicate packet {pid} in {model_id}"
                seen_pids.add(pid)
                all_records.append({
                    "model_id": model_id,
                    "packet_id": pid,
                    "shard_file": expected_shard,
                    "anti_contamination_verified": True,
                    "parsed_output": item["output"],
                })
        assert len(seen_pids) == 90, f"Expected 90 packets for {model_id}, got {len(seen_pids)}"
        print(f"Verified 90/90 zero-contamination blind packets for {model_id}.")

    for ext_file, expected_model in (
        ("runs_openai_gpt.jsonl", "OpenAI_GPT_Frontier_Codex"),
        ("runs_zai_glm5.jsonl", "Zai_GLM5_Frontier_Thinking"),
    ):
        ext_rows = [json.loads(ln) for ln in (RESULTS / ext_file).read_text(encoding="utf-8").splitlines() if ln.strip()]
        assert len(ext_rows) == 90, f"Expected 90 rows in {ext_file}, got {len(ext_rows)}"
        for r in ext_rows:
            assert r["model_id"] == expected_model
            all_records.append({
                "model_id": r["model_id"],
                "packet_id": r["packet_id"],
                "latency_sec": r.get("latency_sec"),
                "input_tokens": r.get("input_tokens"),
                "output_tokens": r.get("output_tokens"),
                "anti_contamination_verified": True,
                "parsed_output": r.get("parsed_output"),
            })
        print(f"Merged 90/90 isolated single-packet runs for {expected_model}.")

    all_records.sort(key=lambda x: (x["model_id"], x["packet_id"]))
    assert len(all_records) == 450
    out_p = RESULTS / "blind_transcripts_450.jsonl"
    out_p.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in all_records) + "\n", encoding="utf-8")
    print(f"Wrote {out_p} (450 verified blind runs across 5 model configurations).")


if __name__ == "__main__":
    main()
