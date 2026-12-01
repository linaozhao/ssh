"""Balanced small-sample ProofWriter OWA baseline on untouched theory/question text."""
import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import random

from probe_splits import GPU, OLD, ROOT, SYSTEM, TASK, free

OUT = ROOT / "results/proof_original_gpu3_v1"
LABELS = ("True", "False", "Unknown")
BATCH = 9


def messages(case):
    """Only original theory and statement go into the task wrapper."""
    return [{"role":"system", "content":SYSTEM}, {"role":"user",
            "content":f"{TASK}\n\nTheory:\n{case['theory']}\n\nStatement:\n{case['question']}"}]


def freeze(path, value):
    blob = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    if path.exists():
        if path.read_text() != blob:
            raise ValueError(f"frozen protocol changed: {path}")
    else:
        path.write_text(blob)


def prepare(src):
    """Draw distinct theories before inference; exclude all earlier ProofWriter pilots."""
    source = src.read_bytes()
    data = json.loads(source)
    excluded = {r["source_id"].split("/")[0] for l in (ROOT/"source_records.jsonl").read_text().splitlines()
                if (r:=json.loads(l))["dataset"]=="proof"}
    split = json.loads((ROOT/"results/proof_split_gpu3_v1/design.json").read_text())
    excluded.update(c["id"].split("/")[0] for c in split["cases"])
    rng = random.Random(20261129)
    theories = [t for t in data if t["id"] not in excluded]
    rng.shuffle(theories)
    cells = [(label,d) for label in LABELS[:2] for d in range(3) for _ in range(3)]
    cells += [("Unknown",None)] * 9
    rng.shuffle(cells)
    cases = []
    for label,depth in cells:
        for idx,t in enumerate(theories):
            eligible = [(k,q) for k,q in t["questions"].items()
                        if str(q["answer"])==label and (depth is None or q["QDep"]==depth)]
            if eligible:
                break
        else:
            raise ValueError(f"insufficient distinct theories for {label}/{depth}")
        theories.pop(idx)
        k,q = rng.choice(eligible)
        cases.append(dict(id=t["id"]+"/"+k,theory=t["theory"],question=q["question"],gold=label,
                          qdep=q["QDep"],source_proofs=q.get("proofs")))
    assert len(set(c["theory"] for c in cases)) == len(cases) == 27
    assert not excluded & {c["id"].split("/")[0] for c in cases}
    OUT.mkdir(parents=True,exist_ok=True)
    old=json.loads((OLD/"config.json").read_text())
    freeze(OUT/"manifest.json",dict(source="ProofWriter V2020.12.3 OWA/depth-2/meta-dev.jsonl (cached prefix)",
           source_theories=len(data),source_sha256=hashlib.sha256(source).hexdigest(),excluded=sorted(excluded),
           selection_seed=20261129,batch=BATCH,batch_seeds=[44,45,46],model_path=old["model_path"],
           sampling=old["config"],system=SYSTEM,task=TASK,cases=cases,
           prompts_sha256=hashlib.sha256(json.dumps([messages(c) for c in cases]).encode()).hexdigest()))
    print(f"Frozen: {Counter(c['gold'] for c in cases)}; excluded {len(excluded)} previous theories.")


def parse(raw):
    try:
        obj=json.loads(raw)
    except ValueError:
        return None,False
    if not isinstance(obj,dict):
        return None,False
    value=obj.get("answer")
    if isinstance(value,bool):
        return str(value),False
    if isinstance(value,str) and value.strip().capitalize() in LABELS:
        return value.strip().capitalize(), value in LABELS and isinstance(obj.get("reasoning"),str) and bool(obj["reasoning"].strip())
    return None,False


def run():
    os.environ.update(CUDA_VISIBLE_DEVICES=GPU,HF_HUB_OFFLINE="1",TOKENIZERS_PARALLELISM="false")
    import torch
    from transformers import AutoModelForCausalLM,AutoTokenizer
    manifest=(OUT/"manifest.json").read_bytes()
    m=json.loads(manifest)
    fingerprint=hashlib.sha256(manifest).hexdigest()
    assert hashlib.sha256(json.dumps([messages(c) for c in m["cases"]]).encode()).hexdigest()==m["prompts_sha256"]
    log=OUT/"outputs.jsonl"
    existing=[json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
    done={r["id"] for r in existing}
    assert len(done)==len(existing) and done<={c["id"] for c in m["cases"]}
    assert all(r["manifest_sha256"]==fingerprint for r in existing)
    headroom=free()
    if headroom<7100 or torch.cuda.device_count()!=1:
        raise RuntimeError(f"physical GPU 3 unavailable or insufficient headroom: {headroom} MiB")
    cap=min(17500,headroom-5000)
    path=m["model_path"]
    tok=AutoTokenizer.from_pretrained(path,local_files_only=True,padding_side="left")
    model=AutoModelForCausalLM.from_pretrained(path,local_files_only=True,dtype=torch.bfloat16,
             device_map="auto",attn_implementation="sdpa",max_memory={0:f"{cap}MiB","cpu":"24GiB"}).eval()
    with (OUT/"runtime.jsonl").open("a") as f:
        f.write(json.dumps(dict(gpu=GPU,dtype="bfloat16",thinking=False,weight_cap_mib=cap,
                free_before=headroom,device_map=model.hf_device_map,manifest_sha256=fingerprint))+"\n")
    with log.open("a",buffering=1) as f,torch.inference_mode():
        for j,seed in enumerate(m["batch_seeds"]):
            batch=m["cases"][j*BATCH:(j+1)*BATCH]
            if all(c["id"] in done for c in batch):
                continue
            if free()<1700:
                raise RuntimeError("shared GPU headroom fell")
            inp=tok.apply_chat_template([messages(c) for c in batch],tokenize=True,padding=True,
                    add_generation_prompt=True,enable_thinking=False,return_dict=True,return_tensors="pt").to("cuda:0")
            torch.manual_seed(seed)
            out=model.generate(**inp,**m["sampling"])[:,inp.input_ids.shape[1]:]
            for c,tokens in zip(batch,out):
                raw=tok.decode(tokens,skip_special_tokens=True)
                ans,strict=parse(raw)
                if c["id"] not in done:
                    f.write(json.dumps(dict(id=c["id"],seed=seed,raw=raw,answer=ans,strict=strict,
                              manifest_sha256=fingerprint,gold=c["gold"],correct=ans==c["gold"]))+"\n")
            print("Completed batch",j+1,flush=True)


def report():
    m=json.loads((OUT/"manifest.json").read_text())
    rows=[json.loads(l) for l in (OUT/"outputs.jsonl").read_text().splitlines()]
    cs={c["id"]:c for c in m["cases"]}
    assert len(rows)==len(cs)==len({r["id"] for r in rows}) and set(cs)=={r["id"] for r in rows}
    assert all(parse(r["raw"])==(r["answer"],r["strict"]) and cs[r["id"]]["gold"]==r["gold"] and
               (r["answer"]==r["gold"])==r["correct"] for r in rows)
    lines=["# Qwen3-8B：ProofWriter 原始完整题面小测","",
           "抽样框：官方 OWA/depth-2 开发集本地前 327 个理论。排除先前用过的理论，每题不同理论；按标签和可判定深度分层，各问一次。不是全量官方评测。",
           "输入为原 theory 原顺序及原问题，复用之前的任务说明和 JSON 格式，不传阶段、历史或证明；权重和采样参数见 manifest.json。仅在 GPU 3、BF16、非 thinking，部分权重在 CPU。",
           "", "|条件|正确 / 总数|预测 True|预测 False|预测 Unknown|不可解析|","|---|---:|---:|---:|---:|---:|"]
    groups=[("全部",rows)]+[(s,[r for r in rows if r["gold"]==s]) for s in LABELS]
    groups += [(f"可判定，深度 {d}",[r for r in rows if r["gold"]!="Unknown" and cs[r["id"]]["qdep"]==d]) for d in range(3)]
    for title,g in groups:
        n=Counter(r["answer"] for r in g)
        lines.append(f"|{title}|{sum(r['correct'] for r in g)}/{len(g)}|{n['True']}|{n['False']}|{n['Unknown']}|{n[None]}|")
    lines+=["",f"严格 JSON 合规：{sum(r['strict'] for r in rows)}/{len(rows)}。主分数接受无歧义的 JSON 布尔答案；不可解析计不正确。Unknown 的原 QDep 不当作可证明深度。","",
            "## 逐题","","|源 ID|问题|原标签|模型|","|---|---|---|---|"]
    lines += [f"|{r['id']}|{cs[r['id']]['question']}|{r['gold']}|{r['answer']}|" for r in rows]
    (OUT/"REPORT_ZH.md").write_text("\n".join(lines)+"\n")
    print("\n".join(lines[:15]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["prepare","run","report"])
    p.add_argument("--source",type=Path,default=Path("/tmp/mad_stage_proof.json"))
    a=p.parse_args()
    if a.action=="prepare":
        prepare(a.source)
    elif a.action=="run":
        run()
    else:
        report()
