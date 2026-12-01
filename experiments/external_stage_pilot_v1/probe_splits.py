"""ProofWriter reveal-order probe. Prepare offline; run isolated responses on physical GPU 3."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess

from build import closure
from run_proof_smoke import SYSTEM

ROOT = Path(__file__).resolve().parent
OLD = ROOT / "results/proof_gpu5_20261129"
DEST = ROOT / "results/proof_split_gpu3_v1"
GPU = "GPU-6792e2c8-0121-1b10-070b-ea11fd3c42c3"
SEEDS = [44, 55]
TASK = "Decide whether the statement is true, false, or unknown under the given rules."


def design(r, qid, control=False):
    """Exchange the last-revealed fact with one nonessential fact; control the fact count."""
    r = {**r, "query": r["questions"][qid]}
    ids = list(r["triples"])
    gold = str(r["query"]["answer"])
    if len(ids) < 3 or closure(r, ids)[0] != gold:
        return None
    for key in ids:
        late = [i for i in ids if i != key]
        if closure(r, late)[0] != "Unknown":
            continue
        for other in reversed(late[1:]):
            early = [i for i in ids if i != other]
            if closure(r, early)[0] != gold or closure(r, late[:1])[0] != "Unknown":
                continue
            rules = [dict(eid=k, source="Rule", text=v["text"]) for k,v in r["rules"].items()]
            packets = {}
            refs = {}
            for name, facts in dict(initial=late[:1], late=late, early=early, full=ids).items():
                packets[name] = rules + [dict(eid=k, source="Fact", text=r["triples"][k]["text"]) for k in facts]
                refs[name] = closure(r, facts)
            return dict(id=r["id"]+"/"+qid, question=r["query"]["question"], control=control,
                        key=key, exchange=other, packets=packets, refs=refs)


def prepare(source):
    """Deterministic development selection, before observing model responses."""
    data = json.loads(source.read_bytes())
    by_id = {r["id"]: r for r in data}
    rows = [design(by_id["RelNoneg-OWA-D2-811"], "Q5")]
    used = {"RelNoneg-OWA-D2-811", "RelNoneg-OWA-D2-1874", "AttNoneg-OWA-D2-82"}
    for gold in [True, False, True]:
        for r in data:
            if r["id"] in used:
                continue
            row = next((d for q,v in r["questions"].items() if v["QDep"] == 2 and v["answer"] is gold
                        if (d := design(r, q))), None)
            if row:
                rows.append(row)
                used.add(r["id"])
                break
        else:
            raise ValueError("not enough distinct eligible theories")
    rows.append(design(by_id["AttNoneg-OWA-D2-82"], "Q8", True))
    assert len(rows) == 5 and rows[0]["key"] == "triple12" and rows[-1]["refs"]["full"][0] == "Unknown"
    DEST.mkdir(parents=True, exist_ok=True)
    manifest = dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(), seeds=SEEDS,
                    system=SYSTEM, task=TASK, cases=rows)
    path = DEST/"design.json"
    blob = json.dumps(manifest, indent=2) + "\n"
    if path.exists() and path.read_text() != blob:
        raise ValueError("design changed")
    path.write_text(blob)
    print([(c["id"], c["question"], c["refs"]["full"][0]) for c in rows])


def free():
    fields = subprocess.check_output(["nvidia-smi", "-i", "3", "--query-gpu=uuid,memory.free",
                                      "--format=csv,noheader,nounits"], text=True).strip().split(", ")
    if fields[0] != GPU:
        raise RuntimeError("physical GPU 3 mismatch")
    return int(fields[1])


def run(reserve_mib):
    """One independent agent per trajectory; use identical question order and seeds across arms."""
    os.environ.update(CUDA_VISIBLE_DEVICES=GPU, HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false")
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    design_path = DEST/"design.json"
    cases = json.loads(design_path.read_text())["cases"]
    old = json.loads((OLD/"config.json").read_text())
    path, kw = old["model_path"], old["config"]
    headroom = free()
    if headroom < reserve_mib+2100 or torch.cuda.device_count() != 1:
        raise RuntimeError(f"insufficient GPU 3 headroom ({headroom} MiB) or visibility mismatch")
    cap = min(17600, headroom - reserve_mib)
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True, padding_side="left")
    model = AutoModelForCausalLM.from_pretrained(path, local_files_only=True, dtype=torch.bfloat16,
            attn_implementation="sdpa", device_map="auto", max_memory={0:f"{cap}MiB", "cpu":"24GiB"}).eval()
    meta = dict(model=path, gpu=GPU, config=kw, dtype="bfloat16", thinking=False, free_before=headroom,
                weight_cap_mib=cap, device_map=model.hf_device_map,
                design_sha256=hashlib.sha256(design_path.read_bytes()).hexdigest())
    cfg = DEST/"run_config.json"
    if cfg.exists():
        prior=json.loads(cfg.read_text())
        for k in ("gpu","model","design_sha256","config","dtype","thinking"):
            if meta[k]!=prior[k]:
                raise RuntimeError(f"resume metadata mismatch: {k}")
        with (DEST/"resume_configs.jsonl").open("a") as f:
            f.write(json.dumps(meta)+"\n")
    else:
        cfg.write_text(json.dumps(meta,indent=2))
    jobs = [("initial",1,"initial",None), ("late2",2,"late","initial"), ("early2",2,"early","initial"),
            ("fresh3",3,"full",None), ("late3",3,"full","late2"), ("early3",3,"full","early2")]
    log = DEST/"outputs.jsonl"
    rows = {(r["id"],r["arm"],r["seed"]):r for l in (log.read_text().splitlines() if log.exists() else [])
            if (r:=json.loads(l))}
    with log.open("a",buffering=1) as f, torch.inference_mode():
        for arm,t,packet,parent in jobs:
            for seed in SEEDS:
                if all((c["id"],arm,seed) in rows for c in cases):
                    continue
                if free()<1300:
                    raise RuntimeError("shared GPU headroom fell; stopped")
                messages = []
                for c in cases:
                    hist = [] if not parent else [dict(id=f"T{t-1}-R0-A1",text=rows[c["id"],parent,seed]["raw"])]
                    payload = dict(agent=1, stage=t, round=0, task=TASK, question=c["question"],
                                   active_evidence=c["packets"][packet], visible_replies=hist)
                    messages.append([dict(role="system",content=SYSTEM),dict(role="user",content=json.dumps(payload))])
                inp = tok.apply_chat_template(messages, tokenize=True, padding=True, add_generation_prompt=True,
                            enable_thinking=False, return_dict=True, return_tensors="pt").to("cuda:0")
                torch.manual_seed(seed)
                out = model.generate(**inp,**kw)[:,inp.input_ids.shape[1]:]
                for c, raw in zip(cases,tok.batch_decode(out,skip_special_tokens=True)):
                    try:
                        answer=json.loads(raw)["answer"]
                    except (ValueError,KeyError,TypeError):
                        answer=None
                    k=c["id"],arm,seed
                    if k not in rows:
                        rows[k]=dict(id=k[0],arm=arm,seed=seed,packet=packet,parent=parent,stage=t,
                                     raw=raw,answer=answer,reference=c["refs"][packet][0])
                        f.write(json.dumps(rows[k])+"\n")
                print(arm,seed,[rows[c["id"],arm,seed]["answer"] for c in cases],flush=True)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["prepare","run"])
    parser.add_argument("--source",type=Path,default=Path("/tmp/mad_stage_proof.json"))
    parser.add_argument("--reserve-mib",type=int,default=3500)
    args=parser.parse_args()
    prepare(args.source) if args.action=="prepare" else run(args.reserve_mib)
