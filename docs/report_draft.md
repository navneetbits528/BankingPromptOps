# BankingPromptOps — Assignment 2, Part B

**PCAM ZG516: Applied Generative AI | Individual submission**  
**Project:** Versioned prompt operations for synthetic retail-banking KYC onboarding  
**Evidence cut-off:** 5 December 2026

> **Evidence status.** This report distinguishes saved current-run artifacts, historical measurements, and unavailable evidence. The 20-case benchmark is a classroom-scale synthetic evaluation, not evidence of production reliability. Review the golden labels, business rules, hardware details and this analysis before submission.

## 1. Anchor — business use case and workflow

### Business problem

Retail-bank onboarding operations receive customer-declared identity, address, occupation, income and source-of-funds information. Analysts must extract structured facts, assess preliminary operational risk, check mandatory information and prepare an auditable review note. Manual handling is repetitive and inconsistent, while unsupported inferences can create unfair or unsafe outcomes.

BankingPromptOps is an academic simulation of an LLM-assisted workflow. It separates four responsibilities into versioned prompt stages:

1. **KYC Extractor:** copy and normalise information explicitly present in the supplied application.
2. **Risk Classifier:** assign a preliminary LOW, MEDIUM, HIGH or OUT_OF_SCOPE band using the illustrative policy.
3. **Compliance Validator:** check required fields and cross-field controls, returning rule identifiers and remediation.
4. **Review Summarizer:** combine upstream evidence into a concise analyst-facing note.

**Workflow:** synthetic application → KYC extraction → preliminary risk classification → compliance validation → review summary → trained human analyst.

The LLMs provide decision support only. They do not approve or reject accounts, verify identity-document authenticity, conduct sanctions screening, make legal determinations or submit regulatory reports. A trained analyst retains decision authority.

### Stakeholders and correctness

The simulated stakeholders are onboarding operations analysts, compliance reviewers, policy owners and model/prompt maintainers. Correctness means: (a) output conforms to the declared schema; (b) extracted values are traceable to supplied evidence; (c) risk and compliance outcomes follow the stated classroom rules; (d) summaries do not add unsupported facts; and (e) uncertainty, missing information and conflicts are routed for human review.

### Data and handling

The dataset contains 20 synthetic cases. No real customer, identity, account, employer or screening data is used. Names and values are fictional placeholders. Thresholds and rule identifiers are illustrative educational assumptions, not actual bank policy or legal advice. The project does not claim to perform real KYC verification or screening. See `data/DATA_STATEMENT.md` and `data/GOLDEN_SET_PROVENANCE.md`.

## 2. Apply — prompt operations and typed contracts

### Versioned prompt registry

Four distinct YAML prompt roles are stored under `registry/prompts/` and accessed through a Python registry API. The current registry contains KYC Extractor 1.0.0, Risk Classifier 1.0.0 and 1.1.0, Compliance Validator 1.0.0, and Review Summarizer 1.0.0. The risk prompt has two semantic versions, providing a controlled prompt-version comparison.

Registry metadata includes prompt ID, semantic version, owner, description, task type, input/output schema references, template, model variants, default parameters, changelog and creation date. The registry API supports listing prompts, retrieving a selected version, resolving model variants and rendering Jinja2 templates.

The four latest workflow templates contain **4,940 tokens combined**, measured using the pinned GPT-OSS 20B tokenizer; each template exceeds 500 tokens. This count covers the YAML `template` field, not metadata or model configuration. The result was reported by the project's token-count script.

### Pydantic validation

Pydantic v2 models define typed inputs and outputs, constrained fields, enumerations and nested structures. Cross-field/business-rule validation is used to reject inconsistent data rather than relying only on syntactically valid JSON. The project test run reported **94 passing tests**. Schema validity is measured separately on the first response and after the optional repair attempt; repair success is not conflated with first-pass validity.

### Model configuration

The evaluation uses three open-weight model families:
- **Qwen3:8B** through Ollama.
- **DeepSeek-R1:7B** through Ollama.
- **GPT-OSS-20B** through Groq's hosted API (`openai/gpt-oss-20b`).

The local machine reported for the experiments is an AMD Ryzen 5 7530U laptop with 16 GB RAM and integrated AMD Radeon graphics. Local inference was CPU-bound in practice. Exact Ollama quantisation/build details and Groq's serving quantisation were not captured in the saved evidence; they are therefore marked **not recorded/provider-managed**, not guessed.

## 3. Analyse — golden set, method and results

### Evaluation design

The golden set contains 20 synthetic cases with expected labels and difficulty/adversarial examples. The provenance statement says the labels are illustrative and require student review. Structural validation does not prove that a reference label is substantively correct. The evaluator records per-case outcomes and aggregate summaries, including schema validity, task metrics and latency. Hosted usage/cost is recorded when provider usage is available; local Ollama API cost is not equivalent to total compute cost.

The evaluator's compliance and review stages use deterministic upstream fixtures derived from raw case facts. They do not read the expected golden labels, avoiding label leakage. This is **stage-isolated evaluation**, not end-to-end chained model inference. KYC extraction exact match is restricted to eight directly source-copyable fields because the golden set does not contain complete reference extraction objects.

### Risk Classifier — local Ollama results

All four results below are saved 20-case runs for the risk-classifier workflow. They are historical runs and predate some later fixture/schema changes; use them as historical comparison evidence, not as a refreshed benchmark of the final code state.

| Model | Prompt | First-pass schema | Accuracy | Macro-F1 | P50 (s) | P95 (s) |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3:8B | 1.0.0 | 90% | 65% | 0.5615 | 171.1 | 239.0 |
| Qwen3:8B | 1.1.0 | 80% | 75% | 0.6492 | 173.7 | 227.1 |
| DeepSeek-R1:7B | 1.0.0 | 90% | 40% | 0.2867 | 141.0 | 204.0 |
| DeepSeek-R1:7B | 1.1.0 | 100% | 60% | 0.6667 | 119.2 | 139.7 |

For Qwen3, v1.1.0 improved accuracy from 65% to 75% and macro-F1 from 0.5615 to 0.6492, while first-pass schema validity fell from 90% to 80%. For DeepSeek-R1, v1.1.0 improved accuracy from 40% to 60%, macro-F1 from 0.2867 to 0.6667 and first-pass schema validity from 90% to 100%. These differences are descriptive only; 20 cases are too few to establish statistical significance.

### GPT-OSS-20B — Groq results

The following table combines the latest saved Groq KYC and review results with earlier reported risk and compliance runs. The risk and compliance values are **historical** and predate some fixture/schema corrections; the latest KYC and review result files are committed under `eval/results/groq_openai_gpt-oss-20b/`.

| Workflow / version | Cases | Task metric | First-pass schema | After-repair schema | P50 / P95 (s) | Evidence status |
|---|---:|---:|---:|---:|---:|---|
| Risk Classifier 1.1.0 | 20 | Accuracy 85%; macro-F1 0.8786 | 100% | 100% | 20.03 / 24.37 | Historical reported run |
| KYC Extractor 1.0.0 | 20 attempted; 19 model responses | Direct source-field exact match 100% (n=19) | 95%* | 95%* | 21.20 / 28.87 | Saved per-case and summary files |
| Compliance Validator 1.0.0 | 20 | Status accuracy 65% | 90% | 100% | 23.44 / 32.08 | Historical reported run |
| Review Summarizer 1.0.0 | 20 | Review-decision accuracy 85% | 70% | 100% | 21.33 / 32.76 | Saved per-case and summary files |

*KYC's 95% denominator includes the failed request. GS-07 returned no model output because Groq rejected the request with HTTP 429: the request needed 3,607 tokens while 3,589 tokens remained under the 8,000-token-per-minute limit. It is a provider rate-limit failure, not a model extraction or Pydantic failure. The 100% exact-match score applies only to the 19 successful responses. No repair was attempted for GS-07 because no response was generated.

For Review Summarizer, six invalid first-pass outputs were repaired successfully, increasing schema validity from 70% to 100%. Task decision accuracy was 85% across 20 cases. For KYC, no repair attempts were recorded; 19 responses passed schema validation and achieved 100% exact match on the eight directly source-copyable fields. Compliance's 65% status accuracy and 90%/100% schema rates are historical measurements from a pre-correction run and must not be treated as current-code results.

The historical Groq Risk Classifier result showed the strongest recorded risk accuracy and macro-F1 among the three model families, but it is not a fully refreshed apples-to-apples comparison because it predates later implementation corrections. It should not be used alone to select a production model.

### Failure analysis

1. **GS-07 KYC:** provider HTTP 429 caused by the TPM limit. The model produced zero output tokens, so this case cannot be judged as an extraction mistake. Mitigation: pace requests, apply bounded exponential backoff with jitter, respect retry-after guidance and record provider errors separately from model/schema failures.
2. **Review Summarizer schema failures:** six first-pass outputs failed schema validation but all six succeeded after repair. This demonstrates the value of structured output validation and a repair path, while the 30-percentage-point first-pass gap shows that repair should not hide initial formatting weaknesses.
3. **DeepSeek-R1 classification miss (GS-04, v1.1.0):** the saved local per-case log records a schema-valid prediction of LOW where the expected label is HIGH. This is a substantive false-negative classification, not a formatting failure. It illustrates why schema validity cannot be treated as decision correctness; high-risk triggers need explicit regression tests and analyst escalation.

4. **Known reference/policy inconsistencies retained:** the audit identified three cases that were not modified, as requested. GS-13 expects HIGH although the raw case does not provide the separate source-of-funds amount used by the deterministic threshold rule; GS-14 expects `needs_information` although the current reference compliance function maps unverified adverse media to `escalate`; and GS-18 uses `not_screened` sanctions status while the current deterministic reference logic does not consistently treat that as a screening hold. These cases remain in the benchmark unchanged. Their labels and related metrics should therefore be interpreted cautiously; the evaluation was not rerun or corrected.

5. **Local inference latency:** local Qwen and DeepSeek p95 latency was approximately 227 s and 140 s respectively in the saved v1.1.0 runs. The laptop's CPU-bound execution is a practical throughput constraint. A deployment would need workload-based latency targets, batching/queueing and hardware benchmarking.

### Coverage and evidence limitations

There is no complete, current, same-version, same-fixture four-workflow × three-model matrix. Current committed Groq artifacts cover KYC Extractor and Review Summarizer; the Groq Risk and Compliance figures above are historical reported results, not saved in the current results folder. The local Qwen/DeepSeek saved artifacts cover Risk Classifier only. Do not infer performance for unrun combinations. Token and cost figures are reported only where an actual run summary exists; historical estimates are not a substitute for a current cost benchmark.

## 4. Reflect — findings and production readiness

### Findings

The experiments show that model choice and prompt version are task-dependent. On the saved local risk runs, DeepSeek-R1 1.1.0 had the best local macro-F1 (0.6667) and first-pass schema validity (100%), while Qwen3 1.1.0 had higher risk accuracy (75% versus 60%). The historical Groq GPT-OSS risk run scored higher, but requires a refreshed run before drawing a firm cross-provider conclusion. Review Summarizer achieved 85% decision accuracy and needed repair for six of 20 outputs. KYC's source-copying score was perfect on the 19 successful cases, but one provider rate-limit failure reduced coverage.

### Limitations and next changes

The benchmark is small, synthetic and based on illustrative labels that still require student/domain review. The audit identified unresolved reference/policy inconsistencies in GS-13, GS-14 and GS-18; these were deliberately left unchanged, and no rerun was performed. KYC scoring covers only eight directly copyable fields. Compliance and summarisation were evaluated with deterministic upstream fixtures rather than outputs from preceding model stages. Some reported Groq measurements are historical and the full workflow/model matrix is incomplete. Exact local Ollama quantisation/build details were not captured; Groq reports provider-managed TruePoint Numerics in the model configuration.

Before a stronger evaluation, I would (1) independently review all 20 expected labels against the policy; (2) expand the dataset with more diverse, independently labelled cases and complete expected extraction/summary objects; (3) rerun all affected stages after prompt/schema/fixture changes; (4) capture model build, quantisation, hardware, provider usage and costs; (5) add end-to-end chained tests and annotate further real failure cases; and (6) test rate-limit handling under controlled load.

### Proposed production controls

A real deployment would require policy-owner and legal/compliance approval, privacy/security assessment, data minimisation, encryption, role-based access, retention controls, audit trails and human approval for consequential actions. Monitor first-pass and post-repair schema validity, task-specific precision/recall, false-positive and false-negative rates, drift, latency p50/p95, token usage, provider errors and cost. Version prompts and models together; require approval and golden-set regression tests for every change; use shadow deployment, a limited canary and rollback. A candidate release gate is ≥95% first-pass schema validity, no material task-metric regression, latency within an agreed budget and zero critical policy-rule regressions. These are proposed operational gates, not results achieved by this prototype.

### AI-assistance declaration

AI assistance was used for project scaffolding, code support, debugging and drafting. The student is responsible for reviewing and adapting the implementation, independently checking the 20 expected labels and illustrative business rules, verifying experiment artifacts, and personalising this reflection to accurately represent their own work and decisions.
