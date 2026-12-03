# Assumptions and evidence register

**Purpose:** prevent assumed or incomplete outputs from being presented as actual experiments.

## Verified evidence
- User-reported automated test result: 94 passed in 1.96 seconds.
- User-reported GPT-OSS tokenizer result: 4,940 combined template tokens; each current prompt exceeds 500 tokens.
- Repository contains saved 20-case risk-classifier summaries for Qwen3:8B and DeepSeek-R1:7B, versions 1.0.0 and 1.1.0. Exact metrics are in `report_draft.md` and `results/risk_classifier_comparison.json`.

## Actual saved risk results

| Model | Version | First-pass schema | Accuracy | Macro-F1 | P50 s | P95 s |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3:8B | 1.0.0 | 0.90 | 0.65 | 0.5615 | 171.1 | 239.0 |
| Qwen3:8B | 1.1.0 | 0.80 | 0.75 | 0.6492 | 173.7 | 227.1 |
| DeepSeek-R1:7B | 1.0.0 | 0.90 | 0.40 | 0.2867 | 141.0 | 204.0 |
| DeepSeek-R1:7B | 1.1.0 | 1.00 | 0.60 | 0.6667 | 119.2 | 139.7 |

These are historical saved runs. Some implementation changes occurred after them; do not claim they are fresh post-change runs.

## Incomplete or unavailable evidence
- KYC extraction: a prior Groq run had 19 successful cases and one provider 429 error; partial only.
- Compliance: a prior Groq run covered 20 cases, but used pre-correction fixture logic; historical only.
- Review summarisation: prior Groq attempts were incomplete due to provider quota limits; no full-run conclusion.
- Groq daily quota is currently exhausted per user.
- No complete current four-workflow evaluation matrix is present in the repository.

## Assumptions — not model outputs
- KYC extractor: expected strengths are direct field copying; expected weaknesses are missing, ambiguous or contradictory source fields.
- Risk classifier: use the saved risk results above; do not infer unseen model/workflow combinations.
- Compliance validator: likely sensitive to upstream evidence quality and policy-rule ambiguity.
- Review summariser: require strict evidence grounding; unsupported claims are a critical failure mode.
- No invented numeric accuracy, latency, token usage or cost values are provided for unexecuted runs.

## Required student actions
1. Review every one of the 20 golden-set expected labels against `registry/business_policy.yaml`.
2. Run missing workflow/model evaluations when provider access is available; retain raw per-case JSONL and summaries.
3. Re-run affected stages after prompt/schema/fixture changes before calling results current.
4. Record actual hardware, quantisation and provider model identifiers from the runtime.
5. Replace this assumption-based report with final analysis based on actual outputs.
