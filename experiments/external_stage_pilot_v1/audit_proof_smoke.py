"""Post-run audit only: verify logged evidence and visibility, then score answer strings."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent


def read(path):
    return [json.loads(l) for l in path.read_text().splitlines()]


def audit(run):
    cfg = json.loads((run/"config.json").read_text())
    packets = {p["stage"]: p for p in read(ROOT/"public_stages.jsonl") if p["group_id"] == cfg["group"]}
    refs = next(p["stages"] for p in read(ROOT/"private_references.jsonl") if p["group_id"] == cfg["group"])
    rows = read(run/"messages.jsonl")
    lookup = {r["id"]: r for r in rows}
    assert len(rows) == len(lookup) == 27
    summary = []
    for t in range(1, 4):
        for r in range(3):
            answers = []
            for a in range(1, 4):
                row = lookup[f"T{t}-R{r}-A{a}"]
                expected = ([f"T{t}-R{r-1}-A{i}" for i in range(1, 4)] if r else
                            [f"T{t-1}-R2-A{a}"] if t > 1 else [])
                usr = json.loads(row["messages"][1]["content"])
                assert usr["active_evidence"] == packets[t]["active_evidence"]
                assert usr["question"] == packets[t]["question"]
                assert sorted(row["parents"]) == sorted(expected)
                assert sorted(x["id"] for x in usr["visible_replies"]) == sorted(expected)
                assert all(x["text"] == lookup[x["id"]]["raw"] for x in usr["visible_replies"])
                answers.append(row["answer"])
            gold = refs[t-1]["answer"]
            summary.append(dict(stage=t, round=r, answers=answers, reference=gold,
                                correct=sum(a == gold for a in answers)))
    result = dict(completed=27, visibility_audit="passed", evidence_audit="passed", groups=summary,
                  exact_answer_correct=sum(s["correct"] for s in summary),
                  recognized=sum(x["answer"] in ("True","False","Unknown") for x in rows),
                  hit_output_limit=sum(x["hit_limit"] for x in rows),
                  generation_seconds=round(sum(x["seconds"] for x in rows), 2))
    (run/"audit.json").write_text(json.dumps(result, indent=2)+"\n")
    print(json.dumps(result))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
