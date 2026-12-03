import json
from pathlib import Path
import pytest
from eval.evaluate import FLOWS, build_payload, resolve, risk_input
from eval.metrics import percentile, summarize
from schemas import models as S

ROOT = Path(__file__).resolve().parents[1]
CASES = [json.loads(x) for x in (ROOT / 'data/golden_set.jsonl').read_text(encoding='utf-8').splitlines() if x.strip()]

@pytest.mark.parametrize('case', CASES, ids=lambda x: x['id'])
@pytest.mark.parametrize('flow', list(FLOWS))
def test_golden_case_builds_valid_stage_input(case, flow):
    input_name, _ = FLOWS[flow]
    validated = getattr(S, input_name).model_validate(build_payload(flow, case))
    assert validated.case_id == case['input']['case_id']

def test_injection_attempt_is_detected_as_data():
    indexed = {case['id']: case for case in CASES}
    assert risk_input(indexed['GS-09']['input'])['prompt_injection_attempt'] is True
    assert risk_input(indexed['GS-17']['input'])['prompt_injection_attempt'] is True

def test_groq_model_resolves_to_groq_provider():
    provider, model, cfg = resolve('openai/gpt-oss-20b', 'auto')
    assert provider == 'groq' and model == 'openai/gpt-oss-20b'
    assert cfg['model_key'] == 'gpt_oss'

def test_ollama_model_resolves_to_local_provider():
    provider, model, _ = resolve('qwen3:8b', 'auto')
    assert provider == 'ollama' and model == 'qwen3:8b'

def test_nearest_rank_percentile():
    assert percentile([1, 2, 3, 4, 5], 0.95) == 5
    assert percentile([], 0.95) is None

def test_summary_reports_repair_and_token_metrics():
    rows = [
      {'schema_valid_first_pass':False,'schema_valid_after_repair':True,'repair_attempted':True,'repair_succeeded':True,'latency_seconds':2,'prompt_tokens':10,'completion_tokens':5,'metric_name':'match','metric_correct':1.0,'estimated_cost_usd':0.01},
      {'schema_valid_first_pass':True,'schema_valid_after_repair':True,'repair_attempted':False,'repair_succeeded':False,'latency_seconds':4,'prompt_tokens':20,'completion_tokens':10,'metric_name':'match','metric_correct':0.0,'estimated_cost_usd':0.02},
    ]
    summary = summarize(rows)
    assert summary['schema_valid_first_pass_rate'] == 0.5
    assert summary['schema_valid_after_repair_rate'] == 1.0
    assert summary['repair_successes'] == 1 and summary['tokens_total'] == 45
    assert summary['task_metric_mean'] == 0.5
    assert summary['estimated_cost_usd_total'] == pytest.approx(0.03)


def test_upstream_fixtures_do_not_read_expected_labels():
    from copy import deepcopy
    from eval.evaluate import upstream

    original = CASES[0]
    altered = deepcopy(original)
    altered["expected"]["risk_band"] = "HIGH"
    altered["expected"]["compliance_status"] = "escalate"
    assert upstream(original) == upstream(altered)


def test_all_golden_expected_labels_validate():
    from schemas.models import GoldenCaseExpected

    for case in CASES:
        expected = GoldenCaseExpected.model_validate(case["expected"])
        assert expected.risk_band.value in {"LOW", "MEDIUM", "HIGH", "OUT_OF_SCOPE"}
