# BankingPromptOps: Versioned Prompt Registry for KYC Onboarding

## Anchor
This individual project models a retail-bank customer onboarding workflow. Operations analysts receive applications containing customer-declared identity, address, occupation, income and source-of-funds information. Manual review requires staff to extract fields, classify operational risk, check completeness and prepare a review note. A structured LLM pipeline can reduce repetitive drafting while preserving explicit validation and human decision authority.

The project uses synthetic data and an illustrative policy. It does not represent an actual bank policy or regulatory interpretation. No real personal or confidential data is used.

### Workflow
Application data → KYC extractor → risk classifier → compliance validator → analyst review summariser → human analyst decision.

## Apply
The registry stores four prompt roles in YAML. Each entry has an identifier, semantic version, owner, description, task type, input/output schema references, Jinja2 template, model variants, default parameters, changelog and creation date. `PromptRegistry` supports listing, version retrieval, model-variant lookup and rendering.

Pydantic v2 schemas enforce constrained fields, enums, nested structures and cross-field business rules. The compliance output validator prevents an escalated case from being marked as not requiring human review and prevents a pass result from containing critical findings.

## Analyse
The golden set contains 20 synthetic cases including complete applications, missing fields, identity conflicts, possible and confirmed screening matches, PEP/EDD conditions, duplicate indicators, vague source-of-funds explanations, prompt injection and out-of-scope corporate requests. Ground truth is based on the explicitly documented synthetic rule catalogue and must be reviewed by the student before submission.

Evaluation supports Ollama-hosted Qwen and DeepSeek plus Groq-hosted OpenAI gpt-oss-20b. It records first-pass and after-repair schema validity, repair attempts, workflow task metrics, per-case errors, p50/p95 latency, token usage and estimated hosted cost. The harness supports all four prompt stages. Compliance and summary runs use deterministic upstream fixtures derived from golden labels to isolate each stage; they must not be presented as end-to-end chained inference. Extraction scoring is limited to eight directly source-copyable fields because the current golden set does not contain full extraction reference objects. Populate result tables only from generated output files.

### Prompt version comparison
Risk classifier v1.0.0 is the baseline. Version 1.1.0 clarifies possible-match handling, protected-characteristic exclusions and evidence discipline. Compare both versions against the same fixed golden set and report observed differences. Do not substitute earlier baseline runs that used a different model tag, run configuration or metric implementation without clearly labelling those differences.

### Migration plan
Recommend a target model only after all required model runs complete. Suggested gates are >=95% first-pass schema validity, no more than 0.02 absolute macro-F1 regression, acceptable P95 latency and no critical compliance-rule regression. Use shadow evaluation, a limited canary and rollback to the previous model/prompt pair.

## Reflect
Discuss observed differences between model families, schema failures, edge-case weaknesses, limitations of a 20-case synthetic benchmark, and production requirements such as policy-owner approval, monitoring, drift detection, privacy controls, access management and audit logging. The student should replace this draft with their own interpretation of actual experiments.
