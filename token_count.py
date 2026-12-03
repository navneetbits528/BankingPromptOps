"""Count prompt template tokens with the pinned GPT-OSS tokenizer.

Counts only the YAML `template` field (not metadata or model configuration).
The assignment threshold is checked across the latest version of each workflow.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parent
PROMPT_DIR = ROOT / "registry" / "prompts"
TOKENIZER_NAME = "openai/gpt-oss-20b"
TOKENIZER_REVISION = "cbf31f62664d4b1360b3a78427f7b3c3ed8f0fa8"


def version_key(value: str) -> tuple[int, ...]:
    try:
        return tuple(int(part) for part in value.split("."))
    except ValueError as exc:
        raise ValueError(f"Prompt version must be numeric semver, got {value!r}") from exc


def load_prompts() -> list[dict[str, Any]]:
    prompts: list[dict[str, Any]] = []
    for path in sorted(PROMPT_DIR.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or not isinstance(data.get("template"), str):
            raise ValueError(f"{path.name} must contain a string 'template' field")
        if not data.get("id") or not data.get("version"):
            raise ValueError(f"{path.name} must contain prompt id and version")
        prompts.append({
            "file": path.name,
            "id": str(data["id"]),
            "version": str(data["version"]),
            "template": data["template"],
        })
    if not prompts:
        raise SystemExit(f"No prompt YAML files found in {PROMPT_DIR}")
    return prompts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--include-all-versions",
        action="store_true",
        help="Also use all stored versions for the combined threshold (default: latest version per workflow).",
    )
    args = parser.parse_args()

    tokenizer = AutoTokenizer.from_pretrained(
        TOKENIZER_NAME,
        revision=TOKENIZER_REVISION,
    )
    prompts = load_prompts()
    for prompt in prompts:
        prompt["template_tokens"] = len(
            tokenizer.encode(prompt["template"], add_special_tokens=False)
        )
        del prompt["template"]

    latest_by_id: dict[str, dict[str, Any]] = {}
    for prompt in prompts:
        current = latest_by_id.get(prompt["id"])
        if current is None or version_key(prompt["version"]) > version_key(current["version"]):
            latest_by_id[prompt["id"]] = prompt

    counted = prompts if args.include_all_versions else sorted(
        latest_by_id.values(), key=lambda item: item["id"]
    )
    per_prompt_ok = all(item["template_tokens"] >= 500 for item in counted)
    total = sum(item["template_tokens"] for item in counted)

    print(json.dumps({
        "tokenizer": TOKENIZER_NAME,
        "tokenizer_revision": TOKENIZER_REVISION,
        "counted_content": "YAML template field only; metadata excluded",
        "counting_mode": "all stored versions" if args.include_all_versions else "latest version per workflow",
        "all_versions": prompts,
        "counted_prompts": counted,
        "combined_template_tokens": total,
        "each_prompt_at_least_500": per_prompt_ok,
        "combined_at_least_4000": total >= 4000,
        "assignment_token_requirement_passed": per_prompt_ok and total >= 4000,
    }, indent=2))


if __name__ == "__main__":
    main()
