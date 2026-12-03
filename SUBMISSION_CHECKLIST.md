# Submission checklist

## Implementation and governance
- [ ] Verify business rules and all 20 expected golden labels personally.
- [ ] Confirm every prompt has complete semver metadata, input schema and output schema.
- [ ] Run the project test suite and retain the terminal output.
- [ ] Run tokenizer count with the exact tokenizer for a target model; confirm >=4,000 total and >=500 per prompt.
- [ ] Record model/provider IDs, quantisation, hardware and inference settings.

## Evaluation
- [ ] Run the full golden set for Qwen, DeepSeek and GPT-OSS; do not report unavailable runs as tested.
- [ ] Evaluate risk prompt v1.0.0 vs v1.1.0 with the same model, cases and settings.
- [ ] Run all four prompt workflows; distinguish stage-isolated evaluation from end-to-end chained inference.
- [ ] Report first-pass schema validity separately from after-repair validity.
- [ ] Report per-workflow task metrics, P50/P95 latency, token usage, estimated hosted cost and per-case failures.
- [ ] Inspect failures and write 2–3 annotated examples. Do not hide invalid outputs or repair failures.

## Report and submission
- [ ] Populate report tables only with actual results and explain limitations of the 20-case synthetic set.
- [ ] Add a model-to-use-case decision, regression gates, canary and rollback plan based on measured evidence.
- [ ] Replace draft reflection with your own interpretation of observed experiments.
- [ ] Export the report as PDF, maximum 8 pages, with Anchor / Apply / Analyse / Reflect headings.
- [ ] Include the AI-assistant-use declaration and personal verification of labels/business rules.
- [ ] Zip the repository excluding .venv, .env, caches and model files.
