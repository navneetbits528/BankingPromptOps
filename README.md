# BankingPromptOps – Part B

## 1. Project
A synthetic retail-banking KYC onboarding workflow demonstrating a versioned prompt registry, typed I/O contracts, a 20-case golden set and reproducible evaluation across local and hosted open-weight models.

## 2. Scope and safety
This is an academic simulation. It does not perform real identity verification, sanctions screening, account approval or regulatory reporting. Only synthetic data is included. See data/DATA_STATEMENT.md and data/GOLDEN_SET_PROVENANCE.md. Human analysts retain decision authority.

## 3. Setup (Python 3.11+)

```powershell
uv sync
Copy-Item .env.example .env
```

Configure Ollama locally for Qwen and DeepSeek, and configure Groq for hosted GPT-OSS in your private .env file. Never commit .env or API keys.

Example .env values:

```env
OLLAMA_BASE_URL=http://localhost:11434
QWEN_MODEL=qwen3:8b
DEEPSEEK_MODEL=deepseek-r1:7b
GROQ_API_KEY=your_groq_api_key
GROQ_BASE_URL=https://api.groq.com/openai/v1
GROQ_MODEL=openai/gpt-oss-20b
```

Pull and verify the local models you actually have available:

```powershell
ollama pull qwen3:8b
ollama pull deepseek-r1:7b
ollama list
```

The Groq GPT-OSS 20B model is hosted and should not be pulled through Ollama for this evaluation configuration.

## 4. Tests and prompt token count

```powershell
uv run pytest -q
uv run python token_count.py
```

The token-count script uses the official `openai/gpt-oss-20b` tokenizer pinned to revision `cbf31f62664d4b1360b3a78427f7b3c3ed8f0fa8`. It counts only each YAML prompt's `template` field; metadata and model configuration are excluded. The default combined total uses the latest version of each distinct workflow, so the historical risk-classifier v1.0.0 is not double-counted. Use `uv run python token_count.py --include-all-versions` to show the total across every stored version as a separate figure. The script reports whether each counted prompt reaches 500 tokens and whether the latest four workflows reach 4,000 tokens combined. Retain its output as submission evidence; do not claim the threshold is met unless both checks pass.

## 5. Evaluation commands

Evaluate the risk workflow:

```powershell
uv run python -m eval.evaluate --provider ollama --model qwen3:8b --prompt-id risk_classifier --prompt-version 1.1.0
uv run python -m eval.evaluate --provider ollama --model deepseek-r1:7b --prompt-id risk_classifier --prompt-version 1.1.0
uv run python -m eval.evaluate --provider groq --model openai/gpt-oss-20b --prompt-id risk_classifier --prompt-version 1.1.0
```

Evaluate all four prompts for one model:

```powershell
uv run python -m eval.evaluate --provider groq --model openai/gpt-oss-20b --workflow all --prompt-version 1.0.0
```

After any change to prompt templates, schemas, or deterministic upstream-fixture logic, regenerate the affected evaluation outputs before using them in the report. Results generated with earlier fixture logic must not be presented as results for the current implementation. Keep provider rate-limit failures separate from model/schema failures.

The default behaviour makes at most one repair request after invalid JSON/schema output. Use --no-repair to measure only first-pass behaviour. Per-case JSONL and summary JSON are written to eval/results/<provider>_<model>/<prompt-id>_<version>/. For the required version comparison, evaluate risk_classifier 1.0.0 and 1.1.0 with the same model, provider, dataset and repair setting.

## 6. Metrics and interpretation
The harness records first-pass and after-repair schema validity separately, repair attempts/successes, workflow task metrics, P50/P95 latency, provider token usage (or a clearly identified cl100k estimate when provider usage is absent), and estimated cost.

Task metrics are scoped as follows:
- risk_classifier: risk-band exact match against the golden label.
- compliance_validator: compliance-status exact match.
- review_summarizer: operational-status and risk-band match.
- kyc_extractor: exact match on eight directly source-copyable fields only; nested/normalised extraction is not scored because the golden set does not contain complete reference extraction objects.

Compliance and summarizer are evaluated in stage-isolated mode: their input includes deterministic upstream fixtures derived only from raw case facts using the synthetic rule logic. The fixtures do not read golden expected labels. This isolates the prompt stage and is not an end-to-end chained model evaluation. Do not describe it as end-to-end performance. Extend the dataset with independently reviewed upstream outputs and expected full output objects before claiming complete semantic accuracy for extraction or summarisation.

Groq GPT-OSS 20B list-rate estimate is configured as $0.075 per 1M input tokens and $0.30 per 1M output tokens; rates can change. Verify the official model pricing page before submission: https://console.groq.com/docs/model/openai/gpt-oss-20b. Ollama cost is reported as $0 for API charges only; local compute/electricity is excluded.

Record exact model IDs/tags, provider, provider quantisation details, laptop/hardware and local model quantisation for the report. Never claim an evaluation was run unless the corresponding output artifact exists.

## 7. Registry API
The PromptRegistry supports listing prompts, retrieving a version, resolving model variants and rendering a Jinja2 template.

## 8. Model migration decision
Use measured evidence, not assumptions. Candidate regression gates: first-pass schema validity >=95%; no more than 0.02 absolute task-metric decline; P95 latency within the operational budget; and no critical compliance-rule regression. Use shadow evaluation, a limited canary and rollback to the previous model/prompt pair.

## 9. Academic integrity
AI assistance was used to generate project boilerplate and a starter implementation. The student must review and adapt the business policy, verify all golden-set expected labels, run the models, inspect failures, and write the final analysis/reflection independently.

## 10. Current evaluation evidence and report
The current report source is [docs/report_draft.md](docs/report_draft.md); the evidence register is [docs/ASSUMPTIONS_AND_EVIDENCE.md](docs/ASSUMPTIONS_AND_EVIDENCE.md), and the submission checklist is [SUBMISSION_CHECKLIST.md](SUBMISSION_CHECKLIST.md). These documents explicitly distinguish saved current-run artifacts from historical user-reported measurements and unavailable model/workflow combinations.

Current committed Groq artifacts cover KYC Extractor 1.0.0 and Review Summarizer 1.0.0. Historical Groq Risk Classifier and Compliance Validator metrics are disclosed separately and predate later fixture/schema corrections. Local Qwen3 and DeepSeek-R1 artifacts cover Risk Classifier only. Do not claim a complete four-workflow × three-model matrix.

KYC GS-07 is a Groq HTTP 429 TPM rate-limit failure, not an extraction/model failure. KYC exact-match is 100% on 19 successful responses only; the failed request is excluded from that task-metric denominator. Review Summarizer first-pass schema validity was 70%, increasing to 100% after six successful repairs.

The Markdown report is the editable source of truth. Before submission, export it to PDF, confirm it is no more than eight pages, review all golden labels and business rules, and personalise the reflection. The repository's existing PDF may be an earlier draft and should not be submitted without regenerating and checking it.
