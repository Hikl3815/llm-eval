"""Run a small, auditable retrieval and quote-check evaluation."""
import argparse
import json
import sys
from pathlib import Path
from time import perf_counter


def summary(rows):
    positive = [r for r in rows if r["target"]]
    negative = [r for r in rows if not r["target"]]
    answered = [r for r in rows if r["status"] == "quotes_located"]
    return {
        "questions": len(rows),
        "answerable": len(positive),
        "target_first": sum(r["sources"][:1] == [r["target"]] for r in positive),
        "target_in_top3": sum(r["target"] in r["sources"] for r in positive),
        "inference_calls": sum(bool(r["sources"]) for r in rows),
        "answers_with_located_quotes": len(answered),
        "answers_citing_target": sum(bool(r["target"]) and
            {c["source"] for c in r["claims"]} == {r["target"]} for r in answered),
        "unanswerable": len(negative),
        "explicit_or_no_match_abstentions": sum(
            r["status"] in {"abstained", "no_matches"} for r in negative),
        "unanswerable_emitted": sum(r["status"] == "quotes_located" for r in negative),
        "invalid_or_rejected": sum(r["status"] in {"unverified", "invalid_json"} for r in rows),
    }


def evaluate(cases, index, ask, provider):
    rows = []
    for case in cases:
        q = case["question"]
        sources = [h["source"] for h in index.search(q)]
        start = perf_counter()
        result = ask(index, q, "local", provider)
        elapsed = round(1000 * (perf_counter() - start))
        print(q, result["status"], elapsed, flush=True)
        rows.append(dict(case, sources=sources, elapsed_ms=elapsed, **result))
    return {"summary": summary(rows), "rows": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--hub", type=Path, default=Path("../knowledgehub"))
    parser.add_argument("--out", type=Path, default=Path("run.json"))
    parser.add_argument("--mode", choices=["generate", "extract"], default="extract")
    args = parser.parse_args()
    sys.path.insert(0, str(args.hub.resolve()))
    from gateway_client import Index, ask, chat
    cases = json.loads(Path(__file__).with_name("cases.json").read_text(encoding="utf-8"))
    if args.mode == "extract":
        from extractive import select as ask
    report = evaluate(cases, Index(args.hub / "notes"), ask, chat)
    report["mode"] = args.mode
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(report["summary"])
