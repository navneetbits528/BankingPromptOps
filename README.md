# BankingPromptOps – Part B

## 1. Project
A synthetic retail-banking KYC onboarding workflow demonstrating a versioned prompt registry, typed I/O contracts, automated golden-set evaluation and cross-model comparison.

## 2. Scope and safety
This is an academic simulation. It does not perform real identity verification, sanctions screening, account approval or regulatory reporting. Only synthetic data is included. See `data/DATA_STATEMENT.md`.

## 3. Setup (Python 3.11+)
```bash
uv venv
uv sync
cp .env.example .env
```
Install Ollama separately, then pull the three permitted model families. Example tags are hardware-dependent:
```bash
ollama pull qwen3:8b
ollama pull deepseek-r1:8b
ollama pull gpt-oss:20b
ollama list
```
Update `.env` and `models/config.yaml` to match the exact tags actually installed. gpt-oss-20b may require substantial RAM/VRAM; do not claim it was evaluated if it could not be run.

## 4. Tests and prompt token count
```bash
uv run pytest -q
uv run python token_count.py
```
The supplied token-count script uses `cl100k_base` as a reproducible proxy. The assignment asks for a tokenizer of at least one target model; for final evidence, run the matching model tokenizer (for example through Hugging Face Transformers) and record exact model/tokenizer revision. Do not claim the 4,000-token criterion is met until the measured total is at least 4,000 and each prompt is at least 500.

## 5. Run evaluation
Start Ollama, then run one command per model:
```bash
uv run python eval/evaluate.py --model qwen3:8b --prompt-version 1.1.0
uv run python eval/evaluate.py --model deepseek-r1:8b --prompt-version 1.1.0
uv run python eval/evaluate.py --model gpt-oss:20b --prompt-version 1.1.0
```
Compare prompt versions:
```bash
uv run python eval/evaluate.py --model qwen3:8b --prompt-version 1.0.0
uv run python eval/evaluate.py --model qwen3:8b --prompt-version 1.1.0
```
Each run writes per-case JSONL and a summary JSON under `eval/results/<model-tag>/`.

## 6. Registry API
```python
from registry.registry import PromptRegistry
registry = PromptRegistry()
entry = registry.get("risk_classifier", version="1.1.0", model="qwen3")
rendered = registry.render(
    "risk_classifier", "1.1.0",
    case_payload={"case_id":"KYC-0001"},
    business_policy="...",
    few_shots=[],
    output_json_schema={}
)
```

## 7. Interpretation and reporting
Report schema validity on first pass separately from any repair. The current baseline evaluator deliberately does not silently repair invalid outputs. It records failures. The included evaluator currently benchmarks the risk-classifier prompt across the golden set; extend the same harness to the other three prompt/schema pairs before claiming full prompt-by-model coverage. Record provider, exact model tag, quantisation, hardware, elapsed time, token counts and any unavailable model.

## 8. Model migration decision
Use measured evidence, not assumptions. Candidate regression gates: first-pass schema validity >=95%; macro-F1 decline no more than 0.02 absolute; P95 latency within the operational budget; no critical rule regression. Use shadow evaluation before canary deployment and retain rollback to the previous model/prompt pair.

## 9. Academic integrity
AI assistance was used to generate project boilerplate and a starter implementation. The student must review and adapt the business policy, verify all golden-set expected labels, run the models, analyse failures and write the final reflection independently.
