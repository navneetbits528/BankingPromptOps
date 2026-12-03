from collections import Counter
from statistics import median

def exact_match(y_true, y_pred):
    return sum(a == b for a, b in zip(y_true, y_pred)) / max(1, len(y_true))

def macro_f1(y_true, y_pred):
    labels = sorted(set(y_true) | set(y_pred))
    scores = []
    for label in labels:
        tp = sum(a == label and b == label for a,b in zip(y_true,y_pred))
        fp = sum(a != label and b == label for a,b in zip(y_true,y_pred))
        fn = sum(a == label and b != label for a,b in zip(y_true,y_pred))
        precision = tp / (tp+fp) if tp+fp else 0
        recall = tp / (tp+fn) if tp+fn else 0
        scores.append(2*precision*recall/(precision+recall) if precision+recall else 0)
    return sum(scores)/len(scores) if scores else 0

def percentile(values, p):
    if not values: return 0
    xs = sorted(values)
    idx = min(len(xs)-1, max(0, round((len(xs)-1)*p)))
    return xs[idx]

def summarize(rows):
    valid = [r for r in rows if r.get("schema_valid")]
    lat = [r["latency_seconds"] for r in rows if r.get("latency_seconds") is not None]
    return {
      "cases": len(rows),
      "schema_valid_first_pass_rate": len(valid)/max(1,len(rows)),
      "risk_accuracy": exact_match([r["expected_risk"] for r in rows], [r.get("predicted_risk","INVALID") for r in rows]),
      "risk_macro_f1": macro_f1([r["expected_risk"] for r in rows], [r.get("predicted_risk","INVALID") for r in rows]),
      "latency_p50_seconds": median(lat) if lat else None,
      "latency_p95_seconds": percentile(lat,.95) if lat else None,
      "avg_input_chars": sum(r.get("input_chars",0) for r in rows)/max(1,len(rows)),
      "avg_output_chars": sum(r.get("output_chars",0) for r in rows)/max(1,len(rows))
    }
