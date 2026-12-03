# Submission checklist

- [ ] Verify business rules and all 20 expected golden labels personally.
- [ ] Run `uv run pytest -q` and save the terminal output.
- [ ] Run tokenizer count with the exact tokenizer for a target model; confirm >=4,000 total and >=500 per prompt.
- [ ] Pull and record one model from each permitted family.
- [ ] Run full golden set on all three models; do not report unavailable models as tested.
- [ ] Evaluate risk prompt v1.0.0 vs v1.1.0 on the same model and cases.
- [ ] Extend evaluator to all four prompt/schema pairs if claiming complete cross-model evaluation.
- [ ] Inspect per-case errors; write 2–3 annotated examples.
- [ ] Populate report tables with actual metrics and hardware/model details.
- [ ] Add a migration decision justified by measured evidence.
- [ ] Replace draft reflection with your own observations.
- [ ] Export `docs/report_draft.md` as PDF, maximum 8 pages.
- [ ] Include AI-assistant-use declaration.
- [ ] Zip repository excluding `.venv`, `.env`, and model files.
