# BankingPromptOps: Versioned Prompt Registry for KYC Onboarding

> **ASSUMPTION-BASED DRAFT — NOT A COMPLETE MEASURED BENCHMARK.** This report distinguishes saved experimental evidence from assumptions. Do not submit it as a completed all-model/all-workflow evaluation until the missing runs and student review are completed.

## Anchor

This individual project models a synthetic retail-banking KYC onboarding workflow. The four prompt stages are KYC extraction, risk classification, compliance validation and review summarisation. It uses fictional customer-declared information and an illustrative business policy. It does not perform real identity verification, sanctions screening, account approval or regulatory reporting. Human analysts retain final decision authority.

Workflow: application data → KYC extractor → risk classifier → compliance validator → review summariser → human analyst.

## Apply

The YAML registry contains four distinct workflow roles and two risk-classifier versions. Metadata includes prompt ID, semantic version, owner, description, task type, input/output schema references, Jinja2 template, model variants, default parameters, changelog and creation date. The registry API supports listing, version retrieval, model-variant resolution and template rendering.

Pydantic v2 schemas enforce constrained fields, enums, nested models and cross-field business rules. The user reported **94 tests passed in 1.96 seconds**. The pinned GPT-OSS 20B tokenizer reported **4,940 combined template tokens**, with each of the four current workflow prompts above 500 tokens.

The golden set contains 20 synthetic cases. Its provenance file states that expected labels are illustrative and student review remains pending. Structural validation does not establish that a label is substantively correct.

## Analyse

### Verified saved risk-classifier results

| Model | Prompt | First-pass schema validity | Accuracy | Macro-F1 | P50 (s) | P95 (s) |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3:8B | 1.0.0 | 90% | 65% | 0.5615 | 171.1 | 239.0 |
| Qwen3:8B | 1.1.0 | 80% | 75% | 0.6492 | 173.7 | 227.1 |
| DeepSeek-R1:7B | 1.0.0 | 90% | 40% | 0.2867 | 141.0 | 204.0 |
| DeepSeek-R1:7B | 1.1.0 | 100% | 60% | 0.6667 | 119.2 | 139.7 |

These are actual saved 20-case risk-classifier results. They are historical runs and predate some recent fixture/schema changes; label them accordingly. Qwen v1.1.0 improved accuracy and macro-F1 over its baseline but had lower first-pass schema validity. DeepSeek v1.1.0 improved both task metrics over its baseline and recorded 100% first-pass schema validity. A 20-case synthetic sample does not establish statistical significance.

### Other workflows and provider limitations

The repository does not contain a complete comparable model-by-workflow matrix. Prior conversation records describe partial Groq results for KYC extraction and compliance validation, and incomplete review-summariser runs due to provider quota errors. Those historical results are not represented as current complete runs. The user reports Groq's daily quota is exhausted. This is a provider limitation, not a model-quality failure.

The current evaluator's compliance and review stages use deterministic upstream fixtures derived from raw case facts; they do not use expected golden labels. This is stage-isolated evaluation, not end-to-end chained inference. KYC extraction scoring is limited to eight directly source-copyable fields because the golden set does not contain complete reference extraction objects.

### Explicit assumptions (not measurements)

- KYC extraction is expected to perform best on direct source copying and worse on missing or ambiguous fields.
- Compliance validation is expected to be sensitive to upstream evidence quality and false-positive/false-negative trade-offs.
- Review summarisation is expected to require strict evidence grounding to avoid unsupported statements.
- No numeric accuracy, latency, token-usage or cost values are assigned to unexecuted combinations.

## Reflect

The saved risk results suggest model choice should be use-case-specific. DeepSeek-R1 v1.1.0 has the strongest recorded macro-F1 and lowest P95 latency among these four comparisons; Qwen3 v1.1.0 has higher accuracy than its own baseline. A release decision should wait for complete, reproducible workflow evaluation and independent review of the golden labels.

Suggested gates: first-pass schema validity ≥95%; no more than 0.02 absolute decline in the relevant task metric; P95 latency within budget; and no critical compliance-rule regression. Use shadow evaluation, a limited canary and rollback to the last approved model/prompt pair.

Limitations: 20 synthetic cases, pending student label verification, incomplete model/workflow coverage, CPU-only local inference, hosted-provider quota constraints and stage-isolated rather than end-to-end evaluation for compliance/review. Production use would require policy-owner approval, privacy/security controls, access management, audit trails, drift monitoring and periodic revalidation.

**AI-assistance declaration:** AI assistance was used for project scaffolding, code support and drafting. The student must review and own the business rules, expected labels, experimental interpretation and final submission.

**Submission status:** draft only. See [ASSUMPTIONS_AND_EVIDENCE.md](ASSUMPTIONS_AND_EVIDENCE.md) and [SUBMISSION_CHECKLIST.md](../SUBMISSION_CHECKLIST.md).
