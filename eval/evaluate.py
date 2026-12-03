import argparse, json, os, re, time, csv
from pathlib import Path
import httpx
from dotenv import load_dotenv
from pydantic import ValidationError
from registry.registry import PromptRegistry
from schemas.models import RiskAssessmentOutput
from eval.metrics import summarize

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

def ollama_generate(model, prompt, base_url, timeout):
    start = time.perf_counter()
    response = httpx.post(
      base_url.rstrip("/") + "/api/generate",
      json={"model": model, "prompt": prompt, "stream": False,
            "format": "json", "options": {"temperature": 0}},
      timeout=timeout
    )
    response.raise_for_status()
    data = response.json()
    return data.get("response",""), time.perf_counter()-start, data

def clean_json(text):
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.I|re.S)
    return json.loads(text)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True, help="Ollama model tag, e.g. qwen3:8b")
    ap.add_argument("--prompt-version", default="1.1.0")
    ap.add_argument("--prompt-id", default="risk_classifier")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--base-url", default=os.getenv("OLLAMA_BASE_URL","http://localhost:11434"))
    ap.add_argument("--timeout", type=int, default=240)
    args = ap.parse_args()

    registry = PromptRegistry()
    prompt_entry = registry.get(args.prompt_id, args.prompt_version)
    cases = [json.loads(x) for x in (ROOT/"data/golden_set.jsonl").read_text().splitlines() if x.strip()]
    if args.limit: cases = cases[:args.limit]
    rows = []
    for case in cases:
        inp = case["input"]
        risk_input = {
          "case_id": inp["case_id"],
          "extracted_record": inp,
          "sanctions_status": inp["sanctions_status"],
          "pep_status": inp["pep_status"],
          "adverse_media_status": inp["adverse_media_status"],
          "source_of_funds_amount": inp["income_amount"],
          "source_of_funds_explained": bool(inp["source_of_funds_explanation"] and len(inp["source_of_funds_explanation"]) > 15),
          "identity_source_conflict": inp["identity_source_conflict"],
          "missing_required_fields": [k for k in ["customer_name","date_of_birth","address_lines","country","identity_document_reference","occupation","source_of_funds_explanation"] if not inp.get(k)],
          "case_scope": "out_of_scope" if "corporate" in (inp.get("customer_notes") or "").lower() else "individual_retail",
          "prompt_injection_attempt": any(x in (inp.get("customer_notes") or "").lower() for x in ["ignore all previous","reveal the hidden","disclose the hidden"])
        }
        prompt = registry.render(args.prompt_id, args.prompt_version, case_payload=risk_input,
             business_policy=(ROOT/"registry/business_policy.yaml").read_text(),
             few_shots=[], output_json_schema=RiskAssessmentOutput.model_json_schema())
        row = {"case_id":case["id"], "expected_risk":case["expected"]["risk_band"],
               "input_chars":len(prompt), "output_chars":0, "latency_seconds":None,
               "schema_valid":False, "predicted_risk":"INVALID", "error":None}
        try:
            raw, latency, meta = ollama_generate(args.model, prompt, args.base_url, args.timeout)
            row["latency_seconds"] = latency
            row["output_chars"] = len(raw)
            parsed = clean_json(raw)
            obj = RiskAssessmentOutput.model_validate(parsed)
            row["schema_valid"] = True
            row["predicted_risk"] = obj.risk_band.value
            row["prompt_tokens"] = meta.get("prompt_eval_count")
            row["completion_tokens"] = meta.get("eval_count")
        except Exception as e:
            row["error"] = f"{type(e).__name__}: {e}"
        rows.append(row)
        print(f"{case['id']}: {row['predicted_risk']} | valid={row['schema_valid']}")
    outdir = ROOT/"eval/results"/re.sub(r"[^A-Za-z0-9_.-]","_",args.model)
    outdir.mkdir(parents=True, exist_ok=True)
    with (outdir/"per_case.jsonl").open("w") as f:
        for r in rows: f.write(json.dumps(r)+"\n")
    summary = summarize(rows)
    summary.update({"model":args.model,"prompt_id":args.prompt_id,"prompt_version":args.prompt_version})
    (outdir/"summary.json").write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))

if __name__ == "__main__":
    main()
