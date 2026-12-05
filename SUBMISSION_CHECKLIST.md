# Submission checklist

## Repository and implementation
- [x] Four distinct prompt roles in YAML registry.
- [x] At least one prompt has multiple semantic versions (Risk Classifier 1.0.0 and 1.1.0).
- [x] Registry API and model-variant metadata.
- [x] Pydantic v2 typed schemas and business-rule validation (confirm current test suite before final submission).
- [x] 20-case synthetic golden set and provenance/data statement.
- [x] Token-count evidence reported: 4,940 combined latest-template tokens; each prompt >500.
- [x] Evaluation harness, metrics module and per-case JSONL/summary artifacts.
- [x] Three open-weight model families represented: Qwen3, DeepSeek-R1 and GPT-OSS 20B.

## Empirical evidence
- [x] Saved local Qwen3 and DeepSeek Risk Classifier 1.0.0/1.1.0 comparisons (historical).
- [x] Saved Groq KYC Extractor 1.0.0 results; GS-07 correctly identified as provider HTTP 429.
- [x] Saved Groq Review Summarizer 1.0.0 results, including first-pass and after-repair schema metrics.
- [x] Historical Groq Risk Classifier and Compliance Validator metrics disclosed separately in report/evidence register.
- [ ] Complete current same-version evaluation matrix for all four workflows and all three model families.
- [ ] Re-run historical results after the latest fixture/schema changes if a refreshed comparison is required.
- [ ] Add independently reviewed golden labels and complete expected extraction/summary objects.
- [ ] Confirm exact model quantisation/build details; currently not recorded.
- [x] Annotated real failure evidence: Groq GS-07 HTTP 429; Review Summarizer GS-01 first-pass key_findings length violation (12 items, repaired); DeepSeek-R1 GS-04 schema-valid LOW prediction against expected HIGH.
- [x] Disclosed unresolved golden/policy inconsistencies in GS-13, GS-14 and GS-18; retained unchanged by decision, with no evaluation rerun.
- [ ] Confirm exact local Ollama quantisation/build details using `ollama show` and record them if available.

## Report and submission packaging
- [x] Report source contains Anchor, Apply, Analyse and Reflect.
- [x] AI-assistance declaration included.
- [ ] Student reviews and personalises the reflection and verifies all golden labels/business rules.
- [ ] Export and inspect final PDF; maximum 8 pages.
- [ ] Confirm PDF page count and that no draft/placeholder wording remains.
- [ ] Create submission ZIP excluding `.env`, `.venv`, caches, model files and secrets.

## Integrity note
Do not describe historical or unavailable runs as current experiments. Keep provider rate-limit errors separate from model/schema failures. The prototype is stage-isolated for compliance/review and is not an end-to-end chained production system.
