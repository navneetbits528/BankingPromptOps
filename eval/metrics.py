from math import ceil
from statistics import median

def percentile(values, p):
    if not values: return None
    ordered=sorted(values)
    return ordered[max(0,min(len(ordered)-1,ceil(p*len(ordered))-1))]

def summarize(rows):
    n=len(rows)
    first=sum(bool(r.get("schema_valid_first_pass",r.get("schema_valid"))) for r in rows)
    after=sum(bool(r.get("schema_valid_after_repair",r.get("schema_valid"))) for r in rows)
    lat=[r["latency_seconds"] for r in rows if r.get("latency_seconds") is not None]
    vals=[r["metric_correct"] for r in rows if isinstance(r.get("metric_correct"),(int,float))]
    names={r.get("metric_name") for r in rows if r.get("metric_name")}
    costs=[r["estimated_cost_usd"] for r in rows if r.get("estimated_cost_usd") is not None]
    pt=sum(r.get("prompt_tokens") or 0 for r in rows); ct=sum(r.get("completion_tokens") or 0 for r in rows)
    result={"cases":n,"schema_valid_first_pass_rate":first/max(1,n),"schema_valid_after_repair_rate":after/max(1,n),
      "repair_attempts":sum(bool(r.get("repair_attempted")) for r in rows),"repair_successes":sum(bool(r.get("repair_succeeded")) for r in rows),
      "task_metric_name":next(iter(names)) if len(names)==1 else ("mixed_case_metrics" if names else None),
      "task_metric_mean":sum(vals)/len(vals) if vals else None,"task_metric_n":len(vals),
      "latency_p50_seconds":median(lat) if lat else None,"latency_p95_seconds":percentile(lat,.95),
      "input_tokens_total":pt,"output_tokens_total":ct,"tokens_total":pt+ct,
      "avg_input_tokens":pt/max(1,n),"avg_output_tokens":ct/max(1,n),
      "estimated_cost_usd_total":sum(costs) if costs else None,
      "avg_input_chars":sum(r.get("input_chars",0) for r in rows)/max(1,n),
      "avg_output_chars":sum(r.get("output_chars",0) for r in rows)/max(1,n),
      "error_cases":sum(bool(r.get("error")) for r in rows)}
    return result
