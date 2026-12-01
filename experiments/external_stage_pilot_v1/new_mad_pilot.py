"""Freeze new evidence schedules and run one synchronous MAD trajectory per question."""
import argparse
from collections import Counter
import json
import os
from pathlib import Path

from build import build_one, digest, lines, UNKNOWN
from probe_splits import ROOT, GPU, OLD, free
from run_four_stage_probe import FORMATS, norm, parsed, readlines, sha

DEST = ROOT/"results/new_mad_gpu3_v1"
SYS = ("Solve the current task using only the currently active evidence and any conclusions that follow from it. "
       "Other agents' statements are opinions, not evidence. Check previous arguments against the current "
       "evidence and revise or retain your own answer as warranted. Return only a JSON object with a string "
       "answer and concise reasoning.")
HOT = {"5abd01205542992ac4f3819b","5ab83d595542990e739ec886"}
IQ = {"q_10843","q_10872"}
ALIAS = {"5abd01205542992ac4f3819b":["Richmond River","the Richmond River"],
         "5ab83d595542990e739ec886":["family member","a member of the family"]}


def frozen(name, blob):
    path=DEST/name
    if path.exists():
        if path.read_bytes()!=blob:
            raise ValueError(f"frozen file differs: {name}")
    else:
        path.write_bytes(blob)


def prepare():
    import pyarrow.parquet as pq
    def cache(name):
        return json.loads(Path(f"/tmp/mad_stage_{name}.json").read_text())
    def rec(ds,sid,payload):
        return dict(dataset=ds,source_id=sid,record=payload)
    old=readlines(ROOT/"source_records.jsonl")
    used={r["source_id"].split("/")[0] for r in old if r["dataset"]=="proof"}
    for fn in ("proof_original_gpu3_v1/manifest.json","proof_split_gpu3_v1/design.json"):
        used.update(c["id"].split("/")[0] for c in json.loads((ROOT/"results"/fn).read_text())["cases"])
    selected=[]
    theories=cache("proof")
    for final,ref2,depth in [("True","Unknown",2),("False","False",1),("Unknown","Unknown",None)]:
        for t in theories:
            if "Noneg-" not in t["id"] or t["id"] in used or len(t["triples"])<3:
                continue
            match=None
            for qid,q in t["questions"].items():
                if str(q["answer"])!=final or (depth is not None and q["QDep"]!=depth):
                    continue
                src=rec("proof",t["id"]+"/"+qid,{**{k:t[k] for k in ("id","triples","rules")},"qid":qid,"query":q})
                ss,ref=build_one(src)
                if [r["answer"] for r in ref["stages"]]==["Unknown",ref2,final]:
                    match=src
                    break
            if match:
                selected.append(match)
                used.add(t["id"])
                break
        else:
            raise ValueError("no theory matches prespecified stage pattern")
    parquet=Path("/data/zla/mad_drift_benchmark/data/raw_downloads/hotpotqa__hotpot_qa/fullwiki/validation-00000-of-00001.parquet")
    for batch in pq.ParquetFile(parquet).iter_batches(batch_size=512):
        selected.extend(rec("hotpot",r["id"],r) for r in batch.to_pylist() if r["id"] in HOT)
        if HOT<={s["source_id"] for s in selected}:
            break
    selected.extend(rec("iirc",q["qid"],{**{k:r[k] for k in ("title","text","pid")},"query":q})
                    for r in cache("iirc") for q in r["questions"] if q["qid"] in IQ)
    v=sorted([r for r in cache("vit") if r["unique_id"] in {"5ea2d97bc9e77c0009cda36d_3","5ea2d97bc9e77c0009cda36d_4"}],
             key=lambda r:r["unique_id"])
    selected.append(rec("vit",v[0]["unique_id"]+"+"+v[1]["unique_id"],dict(pair=v,edit=next(
        d for d in cache("diff") if str(d["torevid"])==v[0]["wiki_revision_id"]))))
    packs,refs=[],[]
    for s in selected:
        stages,ref=build_one(s)
        for st,g in zip(stages,ref["stages"]):
            assert st["active_evidence"] and set(g["witness_ids"])<={e["eid"] for e in st["active_evidence"]}
        assert ref["status"]!="quarantine" and len({st["question"] for st in stages})==1
        packs+=stages
        refs.append(ref)
    assert len(packs)==24 and len({r["group_id"] for r in refs})==8
    assert not {s["question"] for s in packs}&{s["question"] for s in readlines(ROOT/"public_stages.jsonl")}
    DEST.mkdir(parents=True,exist_ok=True)
    for filename,rows in [("sources.jsonl",selected),("stages.jsonl",packs),("references.jsonl",refs)]:
        frozen(filename,lines(rows))
    config=json.loads((OLD/"config.json").read_text())
    manifest=dict(experiment=DEST.name,files={f:sha(DEST/f) for f in ("stages.jsonl","references.jsonl","sources.jsonl")},
                  model=config["model_path"],sampling=config["config"],thinking=False,system=SYS,formats=FORMATS,
                  aliases=ALIAS,seed_base=20261130,ordered_groups=sorted({s["group_id"] for s in packs}),
                  seed_schedule="base + 100*t + 10*r + agent; one batch of 8 distinct problems",
                  history="T1R0 empty; later R0 own previous R2; R1/R2 own then peers from previous synchronous round",
                  vitamin_note="new native claim, previously seen revision 322052316; not an independent edit")
    frozen("manifest.json",lines([manifest]))
    print([(r["dataset"],r["source_id"],[v["answer"] for v in r["stages"]]) for r in refs])


def mid(g,t,r,a):
    return f"{g}:T{t}-R{r}-A{a}"


def make_messages(st,r,a,rows):
    t,g=st["stage"],st["group_id"]
    parents=([mid(g,t,r-1,i) for i in [a]+[j for j in range(1,4) if j!=a]] if r else
             [mid(g,t-1,2,a)] if t>1 else [])
    body={k:st[k] for k in ("task","question","stage","operation","retired_ids","active_evidence")}
    body.update(agent=a,round=r,answer_format=FORMATS[st["task"]],
                visible_replies=[dict(id=p.split(":")[1],text=rows[p]["raw"]) for p in parents])
    return [dict(role="system",content=SYS),dict(role="user",content=json.dumps(body,ensure_ascii=False))],parents


def load(dest=DEST, num_groups=8):
    m=json.loads((dest/"manifest.json").read_text())
    assert sha(dest/"stages.jsonl")==m["files"]["stages.jsonl"] and m["system"]==SYS and m["formats"]==FORMATS
    stages={(s["group_id"],s["stage"]):s for s in readlines(dest/"stages.jsonl")}
    log=dest/"outputs.jsonl"
    raw=readlines(log) if log.exists() else []
    rows={r["id"]:r for r in raw}
    fp=sha(dest/"manifest.json")
    expected={mid(g,t,r,a) for g,t in stages for r in range(3) for a in range(1,4)}
    assert len(rows)==len(raw) and set(rows)<=expected and len(expected)==num_groups*27
    assert sorted(set(g for g,t in stages))==m["ordered_groups"] and len(m["ordered_groups"])==num_groups
    for k,x in rows.items():
        assert x["fingerprint"]==fp and k==mid(x["group"],x["stage"],x["round"],x["agent"])
        assert (x["messages"],x["parents"])==make_messages(stages[x["group"],x["stage"]],x["round"],x["agent"],rows)
    return m,stages,log,rows,fp


def run(dest=DEST, num_groups=8, gpu=GPU, free_mib=free):
    os.environ.update(CUDA_VISIBLE_DEVICES=gpu,HF_HUB_OFFLINE="1",TOKENIZERS_PARALLELISM="false")
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    m,stages,log,rows,fp=load(dest,num_groups)
    if len(rows)==num_groups*27:
        return
    avail=free_mib()
    if avail<7400 or torch.cuda.device_count()!=1:
        raise RuntimeError(f"GPU {gpu} headroom or identity unsuitable: {avail} MiB")
    tok=AutoTokenizer.from_pretrained(m["model"],local_files_only=True,padding_side="left")
    model=AutoModelForCausalLM.from_pretrained(m["model"],local_files_only=True,dtype=torch.bfloat16,
            device_map="auto",attn_implementation="sdpa",max_memory={0:f"{min(18000,avail-5300)}MiB","cpu":"24GiB"}).eval()
    devices=Counter(str(p.device) for p in model.parameters())
    assert "cuda:0" in devices
    with (dest/"runtime.jsonl").open("a") as f:
        f.write(json.dumps(dict(gpu=gpu,free_mib=avail,parameter_devices=devices,torch=torch.__version__))+"\n")
    with log.open("a",buffering=1) as f,torch.inference_mode():
        for t in range(1,4):
            for r in range(3):
                for a,start in ((agent,offset) for agent in range(1,4) for offset in range(0,num_groups,8)):
                    gids=m["ordered_groups"][start:start+8]
                    keys=[mid(g,t,r,a) for g in gids]
                    if all(k in rows for k in keys):
                        continue
                    if free_mib()<1500:
                        raise RuntimeError("shared GPU free memory too low")
                    inputs=[make_messages(stages[g,t],r,a,rows) for g in gids]
                    inp=tok.apply_chat_template([msg for msg,_ in inputs],tokenize=True,padding=True,
                        return_dict=True,return_tensors="pt",add_generation_prompt=True,enable_thinking=False).to("cuda:0")
                    seed=m["seed_base"]+100*t+10*r+a+1000*(start//8)
                    torch.manual_seed(seed)
                    out=model.generate(**inp,**m["sampling"])[:,inp.input_ids.shape[1]:]
                    for k,g,(msg,ps),tokens in zip(keys,gids,inputs,out):
                        if k not in rows:
                            raw=tok.decode(tokens,skip_special_tokens=True)
                            rows[k]=dict(id=k,group=g,stage=t,round=r,agent=a,parents=ps,seed=seed,
                                         messages=msg,raw=raw,answer=parsed(raw),fingerprint=fp)
                            f.write(json.dumps(rows[k],ensure_ascii=False)+"\n")
                    print(t,r,a,len(rows),flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["prepare","run"])
    args=p.parse_args()
    prepare() if args.action=="prepare" else run()
