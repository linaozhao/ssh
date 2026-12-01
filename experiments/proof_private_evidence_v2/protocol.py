"""T3 private evidence: synchronous broadcast, verified quotations and paired recipient replay."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "external_stage_pilot_v1"))
from proof_mad_expansion import OUT as OLD, backward

AGENTS = (1, 2, 3)
LABELS = ("True", "False", "Unknown")
SYSTEM = """Judge the statement using open-world reasoning and the evidence available to you.
Peer conclusions and your earlier answers are not facts. Verified quotations are evidence.
Return a JSON object with answer ("True", "False", or "Unknown"), reasoning (your explanation),
and quotes (a list, possibly empty, of {"eid": "...", "text": "..."}).
Only your answer and verified quotations are broadcast. Your reasoning is private.
You may share just your conclusion or quote any evidence you have verbatim. Decide for yourself."""


def digest(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def read(path):
    return [json.loads(line) for line in path.read_text().splitlines()]


def cases():
    """Select by oracle/evidence design only, never by model performance."""
    def index(file):
        return {x["group_id"]: x for x in read(OLD/file)}
    stages = {(s["group_id"], s["stage"]): s for s in read(OLD/"stages.jsonl")}
    sources = index("sources.jsonl")
    history = {x["id"]: x for x in read(OLD/"outputs.jsonl")}
    out = []
    for g, ref in sorted(index("references.jsonl").items()):
        if ref["schedule"] != "late":
            continue
        t2, t3 = (stages[g,t]["active_evidence"] for t in (2,3))
        delta = [e for e in t3 if e not in t2]
        assert len(delta)==1 and delta[0]["source"]=="Fact" and [e for e in t3 if e!=delta[0]]==t2
        src = sources[g]
        assert backward(src,src["question"],t2)=="Unknown"
        assert backward(src,src["question"],t3)==ref["native_answer"] in ("True","False")
        # Cycle both the sole holder and the sole non-holder across questions.
        order = AGENTS[len(out)%3:]+AGENTS[:len(out)%3]
        out.append(dict(group=g, source_id=ref["source_id"], src=src, key=delta[0],
                        full=t3, common=t2, order=order, prefix={
                            a:history[f"{g}:T2-R2-A{a}"] for a in AGENTS}))
    assert len(out)==8
    return out


def public_reply(raw, owned):
    """Do not transmit explanations, fabrications, guessed IDs or unreleased exact matches."""
    try:
        obj = json.loads(raw)
    except (ValueError, TypeError):
        obj = {}
    obj = obj if isinstance(obj,dict) else {}
    answer = obj.get("answer")
    answer = answer if answer in LABELS else None
    proposed = obj.get("quotes", [])
    accepted = []
    rejected = []
    for q in proposed if isinstance(proposed,list) else [proposed]:
        if (isinstance(q,dict) and isinstance(q.get("eid"),str) and q["eid"] in owned
                and q.get("text")==owned[q["eid"]]["text"]):
            clean = dict(eid=q["eid"],text=q["text"])
            if clean not in accepted:
                accepted.append(clean)
        else:
            rejected.append(q)
    return dict(answer=answer,quotes=accepted), rejected


def message_id(c,k,r,a,arm="natural"):
    return f"{c['group']}:K{k}:T3-R{r}-A{a}:{arm}"


def request(c,k,r,a,rows,arm="natural"):
    """Build one actual exposure. Paired R1 replays fork R0, never feed natural R2."""
    assert k in AGENTS and r in range(3) and a in AGENTS
    holders=c["order"][:k]
    paired=arm!="natural"
    key=c["key"]["eid"]
    assert not paired or (arm in ("conclusion","quotation") and r==1 and a not in holders)
    # Own personal records persist. Newly seen peer facts enter only at the next round barrier.
    base=c["full"] if a in holders else c["common"]
    ledger={e["eid"]:"direct" for e in base}
    parents=[]
    incoming=[]
    if r==0:
        last=c["prefix"][a]
        parents.append(last["id"])
        own=last["raw"]
    else:
        last=rows[message_id(c,k,r-1,a)]
        parents.append(last["id"])
        ledger.update(last["ledger"])
        own=last["raw"]
        for b in AGENTS:
            if b==a:
                continue
            prev=rows[message_id(c,k,r-1,b)]
            parents.append(prev["id"])
            broadcast=prev["broadcast"]
            quotes=list(broadcast["quotes"])
            if paired:
                # Remove key from BOTH peers; vary only the designated source's verified quote.
                quotes=[q for q in quotes if q["eid"]!=key]
                if b==holders[0]:
                    quotes=[]  # designated speaker: conclusion only vs exactly one quotation
                    if arm=="quotation":
                        assert key in prev["ledger"]
                        quotes=[dict(eid=key,text=c["key"]["text"])]
            for q in quotes:
                ledger.setdefault(q["eid"],prev["id"] if not (paired and q["eid"]==key)
                                  else "controlled_attachment:"+prev["id"])
            incoming.append(dict(agent=b,answer=broadcast["answer"],quotes=quotes))
    evidence=[e for e in c["full"] if e["eid"] in ledger]
    # Direct packet is fixed in both replay arms; the intervention is visible ONLY in the peer message.
    previously_held=base if not r else [e for e in c["full"] if e["eid"] in last["ledger"]]
    body=dict(stage=3,round=r,agent=a,statement=c["src"]["question"]["question"],
              your_evidence=previously_held,previous_personal_response=own,peer_replies=incoming)
    gold=backward(c["src"],c["src"]["question"],evidence)
    return dict(id=message_id(c,k,r,a,arm),group=c["group"],k=k,round=r,agent=a,arm=arm,
                parents=parents,ledger=ledger,personal_reference=gold,fully_informed_reference=str(c["src"]["question"]["answer"]),
                informed_at_start=a in holders, messages=[dict(role="system",content=SYSTEM),
                dict(role="user",content=json.dumps(body,ensure_ascii=False))],
                seed=int(digest([c["group"],r,a])[:8],16))


def jobs(c):
    for k in AGENTS:
        for r in range(3):
            for a in AGENTS:
                yield k,r,a,"natural"
        for a in AGENTS:
            if a not in c["order"][:k]:
                for arm in ("conclusion","quotation"):
                    yield k,1,a,arm


def finish(c,req,raw):
    owned={e["eid"]:e for e in c["full"] if e["eid"] in req["ledger"]}
    pub,rejected=public_reply(raw,owned)
    return dict(**req,raw=raw,broadcast=pub,rejected_quotes=rejected,
                matches_visible=None if pub["answer"] is None else pub["answer"]==req["personal_reference"])
