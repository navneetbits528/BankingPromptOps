# Submission checklist

## Verified
- [x] Automated test suite: user reported 94 passed.
- [x] Prompt token threshold: user reported 4,940 combined template tokens and all four above 500.
- [x] Risk-classifier v1.0.0/v1.1.0 comparison artifacts exist for Qwen3:8B and DeepSeek-R1:7B.

## Still required before claiming a complete empirical submission
- [ ] Student verifies all 20 expected golden labels and synthetic business rules.
- [ ] Confirm complete prompt metadata and schema references for every prompt.
- [ ] Run complete current evaluation for all four workflows; do not report unavailable runs as tested.
- [ ] Re-run affected stages after the latest fixture/schema/prompt changes, or explicitly label saved results as historical.
- [ ] Retry Groq GPT-OSS after quota resets if hosted evaluation is required; record quota errors separately from model failures.
- [ ] Report first-pass and after-repair schema validity separately.
- [ ] Report task metrics, P50/P95 latency, token usage, estimated hosted cost and per-case failures from actual artifacts.
- [ ] Inspect and annotate 2–3 real failure cases.
- [ ] Record actual model IDs, provider, quantisation and hardware.
- [ ] Replace assumption-based report sections with analysis of actual experiments.
- [ ] Export final report PDF (maximum 8 pages) with Anchor / Apply / Analyse / Reflect headings.
- [ ] Include AI-assistant-use declaration and student review of labels/business rules.
- [ ] Create submission ZIP excluding .venv, .env, caches and model files.

## Integrity note
`docs/report_draft.md` and `docs/ASSUMPTIONS_AND_EVIDENCE.md` distinguish actual saved risk-classifier measurements from assumptions and incomplete runs. Do not submit assumed results as measured model outputs.
