# Assumptions and evidence register

**Evidence cut-off:** 5 December 2026. This register separates repository artifacts, user-reported historical results and assumptions.

## Verified project evidence
- User reported automated tests: **94 passed in 1.96 seconds**.
- User reported pinned GPT-OSS tokenizer output: **4,940 combined template tokens**, with each of the four latest workflow templates above 500 tokens. The count covers YAML `template` fields only.
- Four prompt roles exist: `kyc_extractor`, `risk_classifier`, `compliance_validator`, `review_summarizer`. Risk Classifier has versions 1.0.0 and 1.1.0; the other three have version 1.0.0.
- Golden set: 20 synthetic cases. The provenance document says expected labels are illustrative and require student review.
- Local saved 20-case risk-classifier summaries exist for Qwen3:8B and DeepSeek-R1:7B, versions 1.0.0 and 1.1.0.
- Groq GPT-OSS 20B KYC Extractor 1.0.0 and Review Summarizer 1.0.0 per-case JSONL and summary JSON files are committed under `eval/results/groq_openai_gpt-oss-20b/`.

## Saved local Risk Classifier results (historical)
| Model | Version | First-pass schema | Accuracy | Macro-F1 | P50 s | P95 s |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3:8B | 1.0.0 | 0.90 | 0.65 | 0.5615 | 171.1 | 239.0 |
| Qwen3:8B | 1.1.0 | 0.80 | 0.75 | 0.6492 | 173.7 | 227.1 |
| DeepSeek-R1:7B | 1.0.0 | 0.90 | 0.40 | 0.2867 | 141.0 | 204.0 |
| DeepSeek-R1:7B | 1.1.0 | 1.00 | 0.60 | 0.6667 | 119.2 | 139.7 |

These saved runs predate some later fixture/schema changes. They are historical comparisons, not refreshed final-code measurements.

## Groq GPT-OSS 20B evidence

### Saved latest result artifacts
- **KYC Extractor 1.0.0:** 20 attempted; 19 model responses; first-pass and after-repair schema rates 0.95 when failed request is included in denominator; direct source-field exact match 1.0 on n=19; p50 21.2014 s; p95 28.8669 s; 51,973 input tokens; 12,547 output tokens; estimated cost $0.007662075; one error.
- GS-07 error is provider HTTP 429 (TPM): 8,000 TPM limit, 4,411 already used, 3,607 requested, 3,589 available. No model output, no token usage, no repair. Classify as infrastructure/rate-limit failure, not a model/schema failure.
- **Review Summarizer 1.0.0:** 20 cases; review-decision accuracy 0.85; first-pass schema 0.70; after-repair schema 1.00; six repair attempts and six successes; p50 21.3282 s; p95 32.7598 s; 48,446 input tokens; 15,615 output tokens; estimated cost $0.00831795; zero errors.
- Both workflows used stage-isolated deterministic upstream context, not end-to-end chained inference.

### Historical reported Groq runs (not present as current local artifacts)
- **Risk Classifier 1.1.0:** 20 cases; accuracy 0.85; macro-F1 0.8785714; first-pass and after-repair schema validity 1.00; p50 20.03 s; p95 24.37 s; 44,087 input and 14,822 output tokens; estimated cost $0.007753125.
- **Compliance Validator 1.0.0:** 20 cases; compliance-status accuracy 0.65; first-pass schema 0.90; after-repair schema 1.00; two repair attempts; p50 23.44 s; p95 32.08 s; 49,059 input and 26,057 output tokens; estimated cost $0.011496525.
- These results predate fixture/schema corrections and are not current-code measurements. Do not present them as equivalent to the latest saved KYC and Review runs.

## Evaluation methodology and limitations
- The compliance and review stages use deterministic upstream fixtures derived from raw case facts, not expected golden labels. This is stage-isolated evaluation, not end-to-end chained inference.
- KYC exact-match scores only eight directly source-copyable fields; full expected extraction objects are not present in the golden set.
- There is no complete current same-version four-workflow × three-model matrix.
- The local machine reported for experiments: AMD Ryzen 5 7530U, 16 GB RAM, integrated AMD Radeon graphics; local inference was CPU-bound. Exact local model quantisation/build details and Groq serving quantisation were not recorded.
- The 20 synthetic labels require independent student/domain review; structural validation does not prove semantic correctness.

## Assumptions — not measurements
- Expected KYC strengths/weaknesses, compliance sensitivities and summarisation grounding risks are hypotheses, not measured findings unless supported by the results above.
- No numeric performance values should be assigned to unrun model/workflow combinations.
- Groq pricing is estimated using the project configuration and may change; verify current official rates before submission.

## Student verification actions
1. Review all 20 golden expected labels against `registry/business_policy.yaml`.
2. Personalise the reflection and confirm that it accurately describes the student's work.
3. Preserve per-case JSONL and summary JSON for every future run.
4. Re-run affected stages after prompt/schema/fixture changes before calling results current.
5. Record exact model build, quantisation, hardware, provider usage and current pricing where available.
