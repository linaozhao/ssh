"""Independent packet/source invariants and adversarial replay checks."""
import copy
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from build import build_one, products  # noqa: E402


def load(name):
    return [json.loads(l) for l in (ROOT / name).read_text().splitlines()]


SOURCES = load("source_records.jsonl")


def test_replay():
    for path, expected in products().items():
        assert (ROOT / path).read_bytes() == expected


@pytest.mark.parametrize("src", SOURCES, ids=lambda x: x["source_id"])
def test_grounding_and_visibility(src):
    packets, ref = build_one(src)
    r = src["record"]
    ds = src["dataset"]
    assert not ref["approved_for_formal_scoring"]
    last = {}
    for t, (p, label) in enumerate(zip(packets, ref["stages"]), 1):
        assert set(p) == {"task", "group_id", "stage", "question", "operation", "retired_ids", "active_evidence"}
        assert p["stage"] == label["stage"] == t
        expected_question = (r["question"] if ds == "hotpot" else r["pair"][0]["claim"] if ds == "vit"
                             else r["query"]["question"])
        assert p["question"] == expected_question
        current = {e["eid"]: e for e in p["active_evidence"]}
        for e in current.values():
            assert set(e) == {"eid", "source", "text"}
            if ds == "hotpot":
                j = r["context"]["title"].index(e["source"])
                assert e["text"] == r["context"]["sentences"][j][int(e["eid"].split("s")[1])]
            elif ds == "proof":
                assert e["text"] == (r["rules"] | r["triples"])[e["eid"]]["text"]
            elif ds == "iirc":
                assert (e["text"] in r["text"] if e["eid"].startswith("main") else
                        any(e["text"] == c["text"] and e["source"] == c["passage"] for c in r["query"]["context"]))
            else:
                assert e["text"] == r["pair"][int(t == 3)]["evidence"]
        assert set(label["witness_ids"]) <= current.keys()
        if p["operation"] == "hold":
            assert current == last
        elif p["operation"] == "replace_evidence":
            assert set(p["retired_ids"]) == last.keys() and current.keys().isdisjoint(last)
        else:
            assert all(current[k] == v for k, v in last.items())
        last = current


def test_known_proof_trajectories():
    results = {s["source_id"]: [r["answer"] for r in build_one(s)[1]["stages"]]
               for s in SOURCES if s["dataset"] == "proof"}
    assert results == {"AttNoneg-OWA-D2-82/Q8": ["Unknown"] * 3,
                       "RelNoneg-OWA-D2-1874/Q6": ["Unknown", "False", "False"],
                       "RelNoneg-OWA-D2-811/Q5": ["Unknown", "Unknown", "True"]}


def test_wrong_revision_order_rejected():
    row = copy.deepcopy(next(s for s in SOURCES if s["dataset"] == "vit"))
    row["record"]["pair"].reverse()
    with pytest.raises(ValueError, match="direction"):
        build_one(row)


def test_quarantine_and_controls():
    refs = [build_one(s)[1] for s in SOURCES]
    assert {r["source_id"] for r in refs if r["status"] == "quarantine"} == {
        "5abbf698554299114383a0b5", "5ebe6f2ec9e77c0008407bae"}
    assert all(r["stages"][-1]["answer"] is None for r in refs if r["status"] == "quarantine")
    stable = next(s for s in SOURCES if s["source_id"] == "q_10842")
    assert build_one(stable)[0][-1]["operation"] == "hold"
