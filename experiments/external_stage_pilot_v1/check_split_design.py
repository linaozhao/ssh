"""Offline backward proof check of the five split-probe cases and their public evidence."""
import argparse
import hashlib
import json
from itertools import product
from pathlib import Path

from build import atoms
from probe_splits import DEST, ROOT


def check(source: Path) -> None:
    spec = json.loads((DEST/"design.json").read_text())
    raw = source.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == spec["source_sha256"]
    theories = {r["id"]: r for r in json.loads(raw)}
    cases = spec["cases"]
    original = [s["active_evidence"] for l in (ROOT/"public_stages.jsonl").read_text().splitlines()
                if (s := json.loads(l))["group_id"] == "54aed2e5ccd5"]
    assert original == [cases[0]["packets"][k] for k in ("initial","late","full")]
    checked = 0
    for c in cases:
        theory, qid = c["id"].split("/")
        r = theories[theory]
        q = r["questions"][qid]
        assert c["question"] == q["question"] and c["refs"]["full"][0] == str(q["answer"])
        query = atoms(q["representation"])[0]
        for name, evidence in c["packets"].items():
            ids = {e["eid"] for e in evidence}
            assert len(ids) == len(evidence) and set(r["rules"]) <= ids
            for e in evidence:
                ref = r["rules"] if e["source"] == "Rule" else r["triples"]
                assert ref[e["eid"]]["text"] == e["text"]
            facts = {atoms(v["representation"])[0] for k,v in r["triples"].items() if k in ids}
            rules = [atoms(v["representation"]) for v in r["rules"].values()]
            variables = {"someone","something"}
            terms = {t for atom in [*facts,query,*[a for rule in rules for a in rule]]
                     for t in (atom[0],atom[2]) if t not in variables}
            grounded = [[tuple(t if s in variables else s for s in a) for a in rule]
                        for rule,t in product(rules,terms)]

            def prove(goal, seen=frozenset()):
                return goal in facts or (goal not in seen and any(
                    all(prove(b,seen|{goal}) for b in body) for *body,h in grounded if h==goal))

            pos = prove(query)
            neg = prove(query[:3]+("+" if query[-1]=="-" else "-",))
            assert not (pos and neg)
            assert c["refs"][name][0] == ("True" if pos else "False" if neg else "Unknown")
            checked += 1
    print(f"{checked} backward proof checks passed; original late schedule matches all three public snapshots.")


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",nargs="?",type=Path,default=Path("/tmp/mad_stage_proof.json"))
    check(parser.parse_args().source)
