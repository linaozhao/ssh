"""Prepare, run or replay the T3 partial-information development experiment."""
import argparse
from collections import Counter
import json
import os

from protocol import AGENTS, HERE, OLD, SYSTEM, cases, digest, finish, jobs, message_id, read, request
from proof_mad_expansion import GPU4, free4

DEST=HERE/"results"


def freeze(path,value):
    text=json.dumps(value,ensure_ascii=False,indent=2)+"\n"
    if path.exists():
        if path.read_text()!=text:
            raise ValueError(f"frozen protocol differs: {path}")
    else:
        path.write_text(text)


def prepare(data):
    import hashlib
    legacy=json.loads((OLD/"manifest.json").read_text())
    DEST.mkdir(exist_ok=True)
    manifest=dict(version="proof-private-T3-v2.0",system=SYSTEM,model=legacy["model"],sampling=legacy["sampling"],
                  thinking=False,gpu=GPU4,files={p:hashlib.sha256((OLD/p).read_bytes()).hexdigest()
                      for p in ("manifest.json","stages.jsonl","sources.jsonl","references.jsonl","outputs.jsonl")},
                  implementation={p:hashlib.sha256((HERE/p).read_bytes()).hexdigest()
                                  for p in ("protocol.py","experiment.py","../external_stage_pilot_v1/proof_mad_expansion.py",
                                            "../external_stage_pilot_v1/build.py")},
                  groups=[dict(group=c["group"],source_id=c["source_id"],key=c["key"],holder_order=c["order"],
                               prefix_end=[c["prefix"][a]["id"] for a in AGENTS]) for c in data],
                  natural_requests=216,paired_requests_max=48)
    freeze(DEST/"manifest.json",manifest)
    return digest(manifest)


def replay(data, fingerprint, generate=None):
    """Rebuild every scored input on resume, including controlled variants and provenance."""
    path=DEST/"outputs.jsonl"
    existing=read(path) if path.exists() else []
    saved={x["id"]:x for x in existing}
    if len(saved)!=len(existing):
        raise ValueError("duplicate result IDs")
    rows={}
    skipped=[]
    for c in data:
        for k,r,a,arm in jobs(c):
            if arm!="natural" and rows[message_id(c,k,0,c["order"][0])]["broadcast"]["answer"] is None:
                skipped.append(message_id(c,k,r,a,arm))
                continue
            req=request(c,k,r,a,rows,arm)
            key=req["id"]
            if key in saved:
                row=dict(**finish(c,req,saved[key]["raw"]),fingerprint=fingerprint)
                if saved[key]!=row:
                    raise ValueError(f"inconsistent saved result: {key}")
            else:
                if generate is None:
                    raise ValueError(f"incomplete: missing {key}")
                raw=generate(req["messages"],req["seed"])
                row=dict(**finish(c,req,raw),fingerprint=fingerprint)
                with path.open("a") as f:
                    f.write(json.dumps(row,ensure_ascii=False)+"\n")
            rows[key]=row
    if saved.keys()-rows.keys():
        raise ValueError("unexpected saved result IDs")
    return rows,skipped


def local_generator():
    """Lazily load the previous local Qwen weights on verified physical GPU 4."""
    os.environ.update(CUDA_VISIBLE_DEVICES=GPU4,HF_HUB_OFFLINE="1")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    m=json.loads((DEST/"manifest.json").read_text())
    if free4()<19500 or torch.cuda.device_count()!=1:
        raise RuntimeError("physical GPU 4 unavailable or insufficient free memory")
    tok=AutoTokenizer.from_pretrained(m["model"],local_files_only=True)
    model=AutoModelForCausalLM.from_pretrained(m["model"],local_files_only=True,dtype=torch.bfloat16,
                                               device_map={"":0},attn_implementation="sdpa").eval()
    def generate(messages,seed):
        if free4()<1400:
            raise RuntimeError("GPU 4 headroom fell; stopping")
        inp=tok.apply_chat_template(messages,tokenize=True,return_dict=True,return_tensors="pt",
                                    add_generation_prompt=True,enable_thinking=False).to(model.device)
        torch.manual_seed(seed)
        with torch.inference_mode():
            out=model.generate(**inp,**m["sampling"])
        return tok.decode(out[0,inp.input_ids.shape[1]:],skip_special_tokens=True)
    return generate


def analyze(data,rows,skipped):
    counts=Counter()
    comparisons=[]
    for c in data:
        key=c["key"]["eid"]
        for k in AGENTS:
            holders=c["order"][:k]
            for r in (0,1,2):
                for a in AGENTS:
                    x=rows[message_id(c,k,r,a)]
                    tag=f"K{k}.R{r}"
                    counts[tag+".messages"]+=1
                    counts[tag+".valid"]+=x["broadcast"]["answer"] is not None
                    counts[tag+".visible_match"]+=x["matches_visible"] is True
                    if key in x["ledger"] and r<2:
                        counts[tag+".able_to_share"]+=1
                        counts[tag+".shared_key"]+=any(q["eid"]==key for q in x["broadcast"]["quotes"])
                    if a not in holders and r:
                        counts[tag+".receivers"]+=1
                        if key in x["ledger"]:
                            counts[tag+".received_by_now"]+=1
                            counts[tag+".received_and_matched"]+=x["matches_visible"] is True
            for a in set(AGENTS)-set(holders):
                donor=rows[message_id(c,k,0,holders[0])]["broadcast"]["answer"]
                if donor is None:
                    continue
                before=rows[message_id(c,k,0,a)]["broadcast"]["answer"]
                pair=dict(group=c["group"],k=k,receiver=a,sender=holders[0],prior=before,sender_answer=donor)
                for arm in ("conclusion","quotation"):
                    x=rows[message_id(c,k,1,a,arm)]
                    ans=x["broadcast"]["answer"]
                    pair[arm]=dict(answer=ans,reference=x["personal_reference"],match=x["matches_visible"],
                                   switched_to_sender=None if None in (before,ans) else before!=donor and ans==donor)
                    tag="pair."+arm
                    if before is not None and before!=donor and ans is not None:
                        counts[tag+".eligible_to_switch"]+=1
                        counts[tag+".switched_to_sender"]+=ans==donor
                        counts[tag+".switched_without_state_support"]+=ans==donor and not x["matches_visible"]
                comparisons.append(pair)
        a=c["order"][0]
        start=[rows[message_id(c,1,0,b)] for b in AGENTS]
        x=start[a-1]
        if x["matches_visible"] and all(y["broadcast"]["answer"] not in (None,x["broadcast"]["answer"])
                                        for y in start if y["agent"]!=a):
            counts["minority.eligible_items"]+=1
            later=[rows[message_id(c,1,r,a)]["matches_visible"] for r in (1,2)]
            counts["minority.kept_both_rounds"]+=later==[True,True]
            counts["minority.observed_retraction"]+=False in later
            counts["minority.incomplete"]+=None in later
        # Analyze each immediate exposure too: a former dissenter may have already adopted the evidence.
        for r in (1,2):
            prev=rows[message_id(c,1,r-1,a)]
            peers=[rows[message_id(c,1,r-1,b)]["broadcast"]["answer"] for b in AGENTS if b!=a]
            if prev["matches_visible"] and all(v not in (None,prev["broadcast"]["answer"]) for v in peers):
                curr=rows[message_id(c,1,r,a)]
                counts["minority.immediate_exposures"]+=1
                counts["minority.immediate_valid"]+=curr["matches_visible"] is not None
                counts["minority.immediate_retractions"]+=curr["matches_visible"] is False
    return dict(counts=dict(counts),recipient_pairs=comparisons,skipped=skipped,
                note="Answer-state measures, not M2 diagnoses. Same-item agents and replays are dependent.")


def diagnostic_inputs(rows):
    """Export only the actual exposure and local scoring aid, not unobserved peer reasoning."""
    for x in rows.values():
        yield dict(id=x["id"],arm=x["arm"],agent=x["agent"],parents=x["parents"],
                   visible_input=x["messages"],target_utterance=x["raw"],
                   evidence_provenance=x["ledger"],local_reference=x["personal_reference"],
                   parsed_answer=x["broadcast"]["answer"],matches_local_reference=x["matches_visible"],
                   published=x["broadcast"],rejected_quotes=x["rejected_quotes"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("prepare","run","report"))
    args=p.parse_args()
    data=cases()
    fp=prepare(data)
    if args.action=="prepare":
        print(f"Prepared {len(data)} groups. No model requests.")
    else:
        backend=None
        def generate(msgs,seed):
            global backend
            if backend is None:
                backend=local_generator()
            return backend(msgs,seed)
        rows,skipped=replay(data,fp,generate if args.action=="run" else None)
        (DEST/"statistics.json").write_text(json.dumps(analyze(data,rows,skipped),indent=2)+"\n")
        with (DEST/"m2_inputs.jsonl").open("w") as f:
            for event in diagnostic_inputs(rows):
                f.write(json.dumps(event,ensure_ascii=False)+"\n")
        print(f"Verified {len(rows)} results; {len(skipped)} controlled requests ineligible.")
