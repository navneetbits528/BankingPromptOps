from pathlib import Path
import argparse, json
try:
    import tiktoken
except ImportError:
    tiktoken = None

ROOT = Path(__file__).resolve().parent
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--encoding", default="cl100k_base")
    args = ap.parse_args()
    if tiktoken is None:
        raise SystemExit("Install tiktoken first: uv add tiktoken")
    enc = tiktoken.get_encoding(args.encoding)
    rows=[]
    for p in sorted((ROOT/"registry/prompts").glob("*.yaml")):
        text=p.read_text(encoding="utf-8")
        count=len(enc.encode(text))
        rows.append({"file":p.name,"tokens":count})
    print(json.dumps({"tokenizer":args.encoding,"prompts":rows,"total_tokens":sum(x["tokens"] for x in rows)},indent=2))
    print("NOTE: cl100k_base is a reproducible proxy tokenizer, not the exact tokenizer for every target model. For final reporting, additionally count with the tokenizer matching your selected model family.")
if __name__=="__main__": main()
