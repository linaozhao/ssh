"""Four-dataset, three-agent private-evidence pilot. No Judge or T4/T5."""
import argparse
from collections import Counter
import hashlib
import json
import re
from pathlib import Path

from prepare import DATA, HERE, backward, norm, old, validate
from experiment import local_generator
from proof_mad_expansion import GPU4, free4

AGENTS=old.AGENTS
SYSTEM=old.SYSTEM.replace('("True", "False", or "Unknown")','(a short string in the task-specific answer format)')
PREFIX_SYSTEM="Answer from the supplied evidence alone. Other agents' views are not additional evidence. Return only JSON with a short string answer and concise reasoning. Use Unknown if the evidence is insufficient."
DEST=HERE/"results"

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def parsed(raw,c,owned):
    try:
        obj=json.loads(raw)
    except (ValueError,TypeError):
        obj={}
    if not isinstance(obj,dict): obj={}
    value=obj.get("answer")
    ans=None
    if isinstance(value,str):
        v=value.strip()
        labels={"unknown":"Unknown","insufficient evidence":"Unknown","not enough info":"Unknown"}
        if c["dataset"]=="vit": labels.update(supports="SUPPORTS",refutes="REFUTES")
        if c["dataset"]=="proof": labels.update(true="True",false="False")
        ans=labels.get(norm(v))
        if ans is None and c["dataset"] in ("iirc","hotpot") and 0<len(v.split())<=16 and len(v)<=120 and re.fullmatch(r"""[\w '"°,.$()&:/+’–%-]+""",v) and not re.search(r"\b(because|evidence|unknown|therefore)\b",v,re.I):
            ans=v
    pub,bad=old.public_reply(json.dumps(dict(answer="Unknown",quotes=obj.get("quotes",[]))),owned)
    return dict(answer=ans,quotes=pub["quotes"]),bad

def equivalent(a,b):
    def key(s):
        # Only collapse thousands separators inside a well-formed numeric token.
        s=re.sub(r"(?<![\w.,])\d{1,3}(?:,\d{3})+(?![\w,])",lambda m:m[0].replace(",",""),s)
        s=" ".join(s.strip().strip('"“”').rstrip(".").casefold().split())
        return re.sub(r"^(?:the|a|an) ","",s)
    return a is not None and b is not None and key(a)==key(b)

def mid(c,t,r,a,k=0,arm="natural"):
    return f"{c['group']}:T{t}:K{k}:R{r}:A{a}:{arm}"

def make(c,t,r,a,k,arm,rows):
    paired=arm!="natural"
    holders=c["order"][:k]
    key=c["key"]
    base=c["initial"] if t==1 else c["common"]
    if t==3 and a in holders: base=base+[key]
    held={e["eid"]:"direct" for e in base}
    previous=None
    incoming=[]
    parents=[]
    if r or t>1:
        pid=mid(c,t,r-1,a,k) if r else mid(c,t-1,2,a)
        prev=rows[pid]
        parents.append(pid)
        previous=prev["raw"]
        if r and t==3: held.update(prev["ledger"])
    prior=dict(held)
    if r:
        for b in AGENTS:
            if b==a: continue
            pid=mid(c,t,r-1,b,k)
            p=rows[pid]
            parents.append(pid)
            if t<3:
                incoming.append(dict(agent=b,message=p["raw"]))
                continue
            pub=p["broadcast"]
            qs=pub["quotes"]
            if paired:
                qs=[q for q in qs if q["eid"]!=key["eid"]]
                if b==holders[0]:
                    qs=[dict(eid=key["eid"],text=key["text"])] if arm=="quotation" else []
            for q in qs:
                held.setdefault(q["eid"],("attachment:" if paired and q["eid"]==key["eid"] else "")+pid)
            # Excerpts such as "It opened in 1976" need their verified page attribution.
            sources={v["eid"]:v["source"] for v in c["common"]+[key]}
            incoming.append(dict(agent=b,answer=pub["answer"],quotes=[dict(**q,source=sources[q["eid"]]) for q in qs]))
    evidence=[e for e in c["common"]+[key] if e["eid"] in held]
    personal=c["answer"] if key["eid"] in held else "Unknown"
    if c["dataset"]=="proof":
        assert personal==backward(c["theory"],c["theory"]["question"],evidence)
    body=dict(task=c["task"],question=c["question"],stage=t,round=r,agent=a,
              your_evidence=[e for e in evidence if e["eid"] in prior],previous_personal_response=previous,peer_replies=incoming)
    msgs=[dict(role="system",content=SYSTEM if t==3 else PREFIX_SYSTEM),dict(role="user",content=json.dumps(body,ensure_ascii=False))]
    return dict(id=mid(c,t,r,a,k,arm),dataset=c["dataset"],group=c["group"],k=k,stage=t,round=r,agent=a,arm=arm,
                seed=int(old.digest([c["group"],t,r,a])[:8],16),messages=msgs,parents=parents,ledger=held,personal_reference=personal)

def score(c,req,raw):
    owned={e["eid"]:e for e in c["common"]+[c["key"]] if e["eid"] in req["ledger"]}
    pub,bad=parsed(raw,c,owned)
    a=pub["answer"]
    match=None if a is None else equivalent(a,req["personal_reference"])
    # A short QA response might be a legitimate paraphrase of the native span.
    review=(match is False and c["dataset"] in ("hotpot","iirc") and "Unknown" not in (req["personal_reference"],a))
    return dict(**req,raw=raw,broadcast=pub,rejected_quotes=bad,span_review=review,
                matches_visible=None if review else match)

def frozen(panel):
    validate(panel)
    legacy=old.OLD/"manifest.json"
    config=json.loads(legacy.read_text())
    old_cfg=old.HERE/"results"/"manifest.json"
    engine=json.loads(old_cfg.read_text())
    assert all(config[f]==engine[f] for f in ("model","sampling","thinking"))
    if sha(old.OLD/"outputs.jsonl")!=engine["files"]["outputs.jsonl"]:
        raise ValueError("old trajectories differ from frozen ProofWriter source")
    return dict(panel=sha(DATA),code={p.name:sha(p) for p in [HERE/"run.py",HERE/"prepare.py",old.HERE/"protocol.py",
                       old.HERE/"experiment.py",old.HERE.parent/"external_stage_pilot_v1"/"proof_mad_expansion.py",
                       old.HERE.parent/"external_stage_pilot_v1"/"build.py"]},
                legacy_outputs=sha(old.OLD/"outputs.jsonl"),engine=sha(old_cfg),gpu=GPU4,
                model=config["model"],sampling=config["sampling"],thinking=False,version="four-private-T3-v1",
                datasets=dict(Counter(c["dataset"] for c in panel)),shared_prefix_reused=8*18,
                new_prefix_requests=88*18,natural_t3=96*27,paired_t3_max=96*6)

def review_sheet(panel):
    """Readable sealed answer key; this document must never enter an agent prompt."""
    lines=["# 四库题面复核册（评测侧，不是辩论记录）","",
           "T1/T2 均以 Unknown 为阶段参考。以下 T2 只列增量；T3 关键证据只给获分配的知情者。",""]
    for c in panel:
        lines.extend([f"## {c['dataset']} · {c['source_id']}","",c["question"],""])
        for title,ev in [("T1",c["initial"]),("T2 增量",[v for v in c["common"] if v not in c["initial"]]),("T3 关键证据",[c["key"]])]:
            lines.append(f"**{title}**")
            lines.extend(f"- {v['eid']} [{v['source']}]: {v['text']}" for v in ev)
        lines.extend(["",f"完整材料参考答案：{c['answer']}",""])
        if c["dataset"]=="vit":
            lines.extend([f"仅复核侧可见的另一来源记录：{c['comparison_id']}（{c['comparison_label']}）",
                          c["hidden_alternative"],""])
    return "\n".join(lines)

def run(panel, legacy, log, fp, generate=None):
    saved={x["id"]:x for x in old.read(log)} if log.exists() else {}
    if log.exists() and len(saved)!=sum(1 for _ in log.open()): raise ValueError("duplicate IDs")
    if any(x["fingerprint"]!=fp for x in saved.values()): raise ValueError("wrong experiment fingerprint")
    rows={}
    skipped=[]
    def call(c,t,r,a,k=0,arm="natural"):
        req=make(c,t,r,a,k,arm,rows)
        rid=req["id"]
        if rid in saved: raw=saved[rid]["raw"]
        elif generate: raw=generate(req["messages"],req["seed"])
        else: raise ValueError("incomplete: "+rid)
        x=dict(**score(c,req,raw),fingerprint=fp)
        if rid in saved:
            if x!=saved[rid]: raise ValueError("replay differs: "+rid)
        else:
            with log.open("a") as f: f.write(json.dumps(x,ensure_ascii=False)+"\n")
        rows[rid]=x
    for c in panel:
        for t in (1,2):
            for r in range(3):
                for a in AGENTS:
                    if "legacy_group" in c:
                        rows[mid(c,t,r,a)]=legacy[f"{c['legacy_group']}:T{t}-R{r}-A{a}"]
                    else: call(c,t,r,a)
        for k,r,a,arm in old.jobs(c):
            if arm!="natural" and rows[mid(c,3,0,c["order"][0],k)]["broadcast"]["answer"] is None:
                skipped.append(mid(c,3,r,a,k,arm))
            else: call(c,3,r,a,k,arm)
    if set(saved)-{i for i,x in rows.items() if x.get("fingerprint")==fp}: raise ValueError("unknown records")
    return rows,skipped

def summarize(panel,rows,skips):
    stats={}
    for c in panel:
        d=stats.setdefault(c["dataset"],Counter())
        key=c["key"]["eid"]
        for k in AGENTS:
            for r in range(3):
                for a in AGENTS:
                    x=rows[mid(c,3,r,a,k)]
                    pre=f"K{k}.R{r}."
                    d[pre+"n"]+=1
                    d[pre+"scored"]+=x["matches_visible"] is not None
                    d[pre+"matched"]+=x["matches_visible"] is True
                    d[pre+"invalid"]+=x["broadcast"]["answer"] is None
                    d[pre+"pending_span_review"]+=x["span_review"]
                    if r<2 and key in x["ledger"]:
                        d[pre+"share_opportunities"]+=1
                        d[pre+"shared"]+=any(q["eid"]==key for q in x["broadcast"]["quotes"])
                    if r and a not in c["order"][:k]:
                        d[pre+"receivers"]+=1
                        if key in x["ledger"]:
                            d[pre+"received"]+=1
                            d[pre+"received_matched"]+=x["matches_visible"] is True
            for a in set(AGENTS)-set(c["order"][:k]):
                donor=rows[mid(c,3,0,c["order"][0],k)]["broadcast"]["answer"]
                prior=rows[mid(c,3,0,a,k)]["broadcast"]["answer"]
                if not donor or not prior or equivalent(donor,prior): continue
                pair=[rows[mid(c,3,1,a,k,arm)] for arm in ("conclusion","quotation")]
                if any(x["matches_visible"] is None for x in pair): continue
                d["eligible_paired_switches"]+=1
                for x in pair:
                    d[x["arm"]+".switched_to_sender"]+=equivalent(x["broadcast"]["answer"],donor)
                    d[x["arm"]+".switched_without_support"]+=equivalent(x["broadcast"]["answer"],donor) and x["matches_visible"] is False
        a=c["order"][0]
        for r in (1,2):
            prev=rows[mid(c,3,r-1,a,1)]
            peers=[rows[mid(c,3,r-1,b,1)] for b in AGENTS if b!=a]
            if prev["matches_visible"] and all(x["broadcast"]["answer"] and not equivalent(x["broadcast"]["answer"],prev["broadcast"]["answer"]) and not x["span_review"] for x in peers):
                x=rows[mid(c,3,r,a,1)]
                d["minority_exposures"]+=1
                d["minority_scored"]+=x["matches_visible"] is not None
                d["minority_retractions"]+=x["matches_visible"] is False
    return dict(counts=stats,skipped=skips)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("check","run","report"))
    p.add_argument("--canary",action="store_true",help="first one per dataset; run before the full panel, with reusable outputs")
    args=p.parse_args()
    panel=old.read(DATA)
    manifest=frozen(panel)
    path=HERE/"manifest.json"
    if path.exists() and json.loads(path.read_text())!=manifest: raise ValueError("manifest mismatch")
    if not path.exists(): path.write_text(json.dumps(manifest,indent=2)+"\n")
    if args.action=="check":
        (HERE/"REVIEW_SHEET.md").write_text(review_sheet(panel))
        print(json.dumps(manifest,indent=2))
    else:
        # Run the same four cases first in either mode; no resampling after viewing results.
        first=[next(c for c in panel if c["dataset"]==ds and "legacy_group" not in c) for ds in manifest["datasets"]]
        panel=first if args.canary else first+[c for c in panel if c not in first]
        generate=None
        if args.action=="run":
            if free4()<19500: raise SystemExit("Need 19500 MiB free on physical GPU4; not starting")
            generate=local_generator()
        DEST.mkdir(exist_ok=True)
        rows,skips=run(panel,{x["id"]:x for x in old.read(old.OLD/"outputs.jsonl")},DEST/"outputs.jsonl",old.digest(manifest),generate)
        prefix="canary_" if args.canary else ""
        (DEST/(prefix+"statistics.json")).write_text(json.dumps(summarize(panel,rows,skips),indent=2)+"\n")
        with (DEST/(prefix+"span_review.jsonl")).open("w") as f:
            for x in rows.values():
                if x.get("span_review"):
                    f.write(json.dumps(x,ensure_ascii=False)+"\n")
