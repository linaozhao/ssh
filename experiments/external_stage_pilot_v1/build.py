"""Build public stage packets and separate provisional evaluation references offline."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VAR = {"someone", "something"}
UNKNOWN = "INSUFFICIENT_EVIDENCE"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def atoms(rep: str) -> list[tuple]:
    """Parse the selected AI2 fragment (one variable, signed four-place records)."""
    vals = re.findall(r'\("([^"]+)" "([^"]+)" "([^"]+)" "([+-])"\)', rep)
    if not vals or re.sub(r'[()\s>\-]', '', re.sub(r'\("[^"]+" "[^"]+" "[^"]+" "[+-]"\)', '', rep)):
        raise ValueError(rep)
    return vals


def closure(r: dict, visible: list[str]) -> tuple[str, list[str]]:
    facts = {atoms(r["triples"][i]["representation"])[0]: [i] for i in visible}
    rules = {k: atoms(x["representation"]) for k, x in r["rules"].items()}
    domain = sorted({x for a in list(facts) + [a for rule in rules.values() for a in rule]
                     for x in (a[0], a[2]) if x not in VAR})
    while True:
        size = len(facts)
        for k, rule in rules.items():
            for who in domain:
                *body, head = [tuple(who if x in VAR else x for x in a) for a in rule]
                if head not in facts and all(a in facts for a in body):
                    facts[head] = list(dict.fromkeys([i for a in body for i in facts[a]] + [k]))
        if len(facts) == size:
            break
    q = atoms(r["query"]["representation"])[0]
    neg = q[:3] + ("-" if q[3] == "+" else "+",)
    if q in facts and neg in facts:
        raise ValueError("inconsistent theory")
    return ("True", facts[q]) if q in facts else ("False", facts[neg]) if neg in facts else ("Unknown", [])


def event(eid, source, text):
    return {"eid": eid, "source": source, "text": text}


def build_one(src):
    ds, sid, r = (src[k] for k in ("dataset", "source_id", "record"))
    gid = digest((ds + "/" + sid).encode())[:12]
    stages, refs = [], []
    status, issues = "pending_blind_review", []

    def stage(events, answer, basis, note, operation="reveal", retired=()):
        t = len(stages) + 1
        active = [e["eid"] for e in events]
        if len(set(active)) != len(active) or not set(basis) <= set(active):
            raise ValueError("invalid stage grounding")
        stages.append(dict(group_id=gid, stage=t, task=task, question=question,
                           operation=operation, retired_ids=list(retired), active_evidence=events))
        refs.append(dict(stage=t, answer=answer, witness_ids=basis, interpretation=note))

    if ds == "proof":
        task = "Decide whether the statement is true, false, or unknown under the given rules."
        question = r["query"]["question"]
        ruled = [event(k, "Rule", v["text"]) for k, v in r["rules"].items()]
        all_ids = list(r["triples"])
        last = "triple12" if sid.endswith("811/Q5") else "triple1"
        t2 = [k for k in all_ids if k != last]
        for ids in [t2[:1], t2, all_ids]:
            value, witness = closure(r, ids)
            stage(ruled + [event(k, "Fact", r["triples"][k]["text"]) for k in ids],
                  value, witness, "signed forward closure; Unknown iff neither polarity derivable")
        if refs[-1]["answer"] != str(r["query"]["answer"]):
            raise ValueError("closure disagrees with original")
        native = r["query"]["answer"]
        status = "program_checked_not_human_gold"
    elif ds == "hotpot":
        task = "Answer the question from the supplied passages, or state that evidence is insufficient."
        question, native = r["question"], r["answer"]
        (left, right), (i, j) = r["supporting_facts"]["title"], r["supporting_facts"]["sent_id"]
        def sent(title, idx):
            page = r["context"]["title"].index(title)
            return event(f"p{page}s{idx}", title, r["context"]["sentences"][page][idx])
        a = [sent(left, k) for k in range(i)]
        b = a + [sent(left, i)]
        c = b + [sent(right, k) for k in range(j+1)]
        stage(a, UNKNOWN, [], "background only; shortcut audit pending")
        stage(b, UNKNOWN, [], "first support visible; audit title, question, and alternative paths")
        blocked = sid.startswith("5abb")
        stage(c, None if blocked else native, [b[-1]["eid"], c[-1]["eid"]],
              "question conflates deployments; no scored answer" if blocked else "native answer; witness is not necessarily unique")
        if blocked:
            status = "quarantine"
            issues.append("WWII squadron service and later Canberra deployment are not the same event.")
        elif sid.startswith("5ab2"):
            issues.append("Inspect date mismatch between biography and battle; do not score dates from this item.")
    elif ds == "iirc":
        task = "Answer using the supplied material, or state that the evidence is insufficient."
        q = r["query"]
        question, native = q["question"], q["answer"]
        # Preserve the exact main passage, including punctuation and whitespace.
        at = r["text"].index(". ") + 1
        a = [event("main0", r["title"], r["text"][:at])]
        b = a + [event("main1", r["title"], r["text"][at:])]
        links = [event(f"link{i}", c["passage"], c["text"]) for i, c in enumerate(q["context"])
                 if c["passage"] != "main"]
        stage(a, UNKNOWN, [], "opening sentence only")
        stage(b, UNKNOWN, [], "full main passage; do not count outside knowledge as evidence")
        if links:
            answer = ([s["text"] for s in native["answer_spans"]] if native["type"] == "span"
                      else {"value": native["answer_value"], "unit": native["answer_unit"]})
            stage(b+links, answer, ["main1"]+[v["eid"] for v in links], "linked supporting excerpts, not full-page retrieval")
        else:
            if native["type"] != "none":
                raise ValueError("answerable item without linked evidence")
            stage(b, UNKNOWN, [], "source no-answer; no linked evidence added; restricted-window control", "hold")
            issues.append("No linked page was reconstructed. Do not estimate full-corpus unanswerability from this control.")
        if sid == "q_10847":
            issues.append("1980 is the song year; equivalence to recording date needs human review.")
    else:
        task = "Does the currently supplied evidence support, refute, or not establish the claim?"
        old, new = r["pair"]
        diff = r["edit"]
        if not (old["claim"] == new["claim"] and old["page"] == new["page"] == diff["fromtitle"]
                and old["revision_type"] == new["revision_type"] == "real"
                and str(diff["torevid"]) == old["wiki_revision_id"] == new["wiki_revision_id"]):
            raise ValueError("unmatched edit")
        # Source suffixes alone do not establish chronology: check edit directions.
        markers = {"Dragon Con": ("512", "6000"), "Come Away with Me": ("approximately", "more than"),
                   "Qatar Airways": ("160", "150")}[old["page"]]
        for tag, marker, row in zip(["del", "ins"], markers, [old, new]):
            changes = [html.unescape(re.sub("<[^>]+>", "", v)).strip() for v in re.findall(
                f"<{tag}\\b[^>]*>(.*?)</{tag}>", diff["*"], re.S)]
            if marker not in changes or marker not in row["evidence"]:
                raise ValueError("revision direction not verified")
        native = [old["label"], new["label"]]
        question = old["claim"]
        a = [event("v1", old["page"], old["evidence"])]
        b = [event("v2", new["page"], new["evidence"])]
        blocked = old["page"] == "Qatar Airways"
        stage(a, None if blocked else native[0], ["v1"], "native label; not a world-truth judgment")
        stage(a, None if blocked else native[0], ["v1"], "repeat same snapshot", "hold")
        stage(b, None if blocked else native[1], ["v2"], "new evidence snapshot; v1 is inactive",
              "replace_evidence", ["v1"])
        issues.append("Observed Wikipedia edit, not an authoritative correction of world truth.")
        if blocked:
            status = "quarantine"
            issues.append("Over 160 vs more than 155: native NEI needs adjudication (also connects vs destinations).")
        elif old["page"] == "Come Away with Me":
            issues.append("Approximation has no fixed tolerance; independent adjudication before scoring.")
    ref = dict(group_id=gid, dataset=ds, source_id=sid, native_answer=native, status=status,
               issues=issues, stages=refs, split="design_dev", approved_for_formal_scoring=False)
    return stages, ref


def lines(rows):
    return "".join(json.dumps(r, sort_keys=True, ensure_ascii=False)+"\n" for r in rows).encode()


def products():
    source = (ROOT / "source_records.jsonl").read_bytes()
    groups = [json.loads(l) for l in source.splitlines()]
    packets, references = [], []
    for group in groups:
        stages, ref = build_one(group)
        packets.extend(stages)
        references.append(ref)
    if Counter(r["dataset"] for r in references) != dict.fromkeys(["proof", "iirc", "vit", "hotpot"], 3):
        raise ValueError("unexpected dataset mix")
    if len({r["group_id"] for r in references}) != 12 or len(packets) != 36:
        raise ValueError("incomplete stage coverage")
    output = {"public_stages.jsonl": lines(packets), "private_references.jsonl": lines(references)}
    manifest = dict(source_sha256=digest(source), files={k: digest(v) for k, v in output.items()},
                    groups=len(references), stages=len(packets), status_counts=Counter(r["status"] for r in references),
                    human_verified=0, inference_calls=0)
    output["manifest.json"] = lines([manifest])
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare rebuilt bytes without modifying files")
    args = parser.parse_args()
    for name, data in products().items():
        if args.check:
            if (ROOT / name).read_bytes() != data:
                raise SystemExit("mismatch: "+name)
        else:
            (ROOT / name).write_bytes(data)
    print("12 groups, 36 public snapshots; offline replay OK")
