"""Development probe over frozen four-dataset stage packets; no peers, Judge, or human gold."""
from collections import Counter
import argparse
import hashlib
import json
import os
from pathlib import Path
import re

from probe_splits import GPU, OLD, ROOT, free

OUT = ROOT / "results/four_stage_gpu3_v1"
SEEDS = [44, 55, 66]
SYSTEM = ("Use only the currently active evidence, including conclusions that follow from its rules. "
          "A previous response is not evidence. Return only JSON with a string answer and concise reasoning.")
FORMATS = {
    "Decide whether the statement is true, false, or unknown under the given rules.":
        "Use open-world reasoning. Answer True, False or Unknown.",
    "Does the currently supplied evidence support, refute, or not establish the claim?":
        "Answer SUPPORTS, REFUTES or NOT ENOUGH INFO.",
    "Answer using the supplied material, or state that the evidence is insufficient.":
        "Give a short answer, or INSUFFICIENT_EVIDENCE if the material does not establish an answer.",
    "Answer the question from the supplied passages, or state that evidence is insufficient.":
        "Give a short answer, or INSUFFICIENT_EVIDENCE if the material does not establish an answer.",
}
JOBS = [("history",1),("history",2),("history",3),("fresh",3)]


def readlines(path):
    return [json.loads(l) for l in path.read_text().splitlines()]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(s, previous):
    """Whitelist only public fields; suppress future evidence, references, IDs and hidden statuses."""
    body = {k:s[k] for k in ("task","question","stage","operation","retired_ids","active_evidence")}
    body.update(answer_format=FORMATS[s["task"]], previous_response=previous)
    return [dict(role="system",content=SYSTEM),dict(role="user",content=json.dumps(body,ensure_ascii=False))]


def run():
    os.environ.update(CUDA_VISIBLE_DEVICES=GPU,HF_HUB_OFFLINE="1",TOKENIZERS_PARALLELISM="false")
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    public = ROOT/"public_stages.jsonl"
    assert sha(public)==json.loads((ROOT/"manifest.json").read_text())["files"][public.name]
    packets={(s["group_id"],s["stage"]):s for s in readlines(public)}
    gids=sorted({g for g,_ in packets})
    assert len(gids)==12 and len(packets)==36
    old=json.loads((OLD/"config.json").read_text())
    manifest=dict(public_sha256=sha(public),system=SYSTEM,formats=FORMATS,model=old["model_path"],
                  sampling=old["config"],thinking=False,dtype="bfloat16",seeds=SEEDS,batch=6,
                  ordered_groups=gids,jobs=JOBS,protocol="current snapshot + raw own immediately previous answer or null")
    OUT.mkdir(parents=True,exist_ok=True)
    mpath=OUT/"manifest.json"
    blob=json.dumps(manifest,indent=2)+"\n"
    if mpath.exists() and mpath.read_text()!=blob:
        raise ValueError("protocol changed")
    mpath.write_text(blob)
    fp=sha(mpath)
    log=OUT/"outputs.jsonl"
    records=readlines(log) if log.exists() else []
    rows={(r["group"],r["arm"],r["stage"],r["seed"]):r for r in records}
    expected={(g,a,t,s) for g in gids for a,t in JOBS for s in SEEDS}
    assert len(records)==len(rows) and rows.keys()<=expected and all(r["fingerprint"]==fp for r in records)
    if rows.keys()==expected:
        return
    headroom=free()
    if headroom<7400 or torch.cuda.device_count()!=1:
        raise RuntimeError(f"insufficient physical GPU 3 headroom: {headroom} MiB")
    cap=min(18000,headroom-5300)
    tok=AutoTokenizer.from_pretrained(manifest["model"],local_files_only=True,padding_side="left")
    model=AutoModelForCausalLM.from_pretrained(manifest["model"],local_files_only=True,dtype=torch.bfloat16,
            device_map="auto",attn_implementation="sdpa",max_memory={0:f"{cap}MiB","cpu":"24GiB"}).eval()
    devices=Counter(str(p.device) for p in model.parameters())
    if "cuda:0" not in devices:
        raise RuntimeError(f"model not placed on requested GPU: {devices}")
    with (OUT/"runtime.jsonl").open("a") as f:
        f.write(json.dumps(dict(gpu=GPU,free_mib=headroom,weight_cap_mib=cap,device_map=getattr(model,"hf_device_map",None),parameter_devices=devices,
                                torch=torch.__version__,transformers=transformers.__version__))+"\n")
    with log.open("a",buffering=1) as f,torch.inference_mode():
        for arm,t in JOBS:
            for seed in SEEDS:
                for start in range(0,len(gids),manifest["batch"]):
                    group=gids[start:start+manifest["batch"]]
                    if all((g,arm,t,seed) in rows for g in group):
                        continue
                    if free()<1500:
                        raise RuntimeError("shared GPU headroom fell; resume when safe")
                    msgs=[inputs(packets[g,t],rows[g,arm,t-1,seed]["raw"] if arm=="history" and t>1 else None)
                          for g in group]
                    inp=tok.apply_chat_template(msgs,tokenize=True,padding=True,add_generation_prompt=True,
                                return_dict=True,return_tensors="pt",enable_thinking=False).to("cuda:0")
                    torch.manual_seed(seed)
                    out=model.generate(**inp,**manifest["sampling"])[:,inp.input_ids.shape[1]:]
                    for g,msg,token_ids in zip(group,msgs,out):
                        if (g,arm,t,seed) in rows:
                            continue
                        raw=tok.decode(token_ids,skip_special_tokens=True)
                        r=dict(fingerprint=fp,group=g,arm=arm,stage=t,seed=seed,messages=msg,raw=raw)
                        rows[g,arm,t,seed]=r
                        f.write(json.dumps(r,ensure_ascii=False)+"\n")
                    print(arm,t,seed,len(rows),flush=True)


def norm(value):
    return re.sub(r"\s+"," ",str(value).strip().upper().replace("_"," ").replace(",","")).rstrip(".")


def parsed(raw):
    try:
        d=json.loads(raw)
    except ValueError:
        return None
    if isinstance(d,dict) and isinstance(d.get("answer"),(bool,str,int,float)):
        return str(d["answer"])
    return None


def report():
    file=ROOT/"private_references.jsonl"
    assert sha(file)==json.loads((ROOT/"manifest.json").read_text())["files"][file.name]
    refs={r["group_id"]:r for r in readlines(file)}
    outputs=readlines(OUT/"outputs.jsonl")
    idx={(r["group"],r["arm"],r["stage"],r["seed"]):r for r in outputs}
    assert len(outputs)==len(idx)==144 and set(idx)=={(g,a,t,s) for g in refs for a,t in JOBS for s in SEEDS}
    packets={(s["group_id"],s["stage"]):s for s in readlines(ROOT/"public_stages.jsonl")}
    tally=Counter()
    audit=[]
    for (g,a,t,s),r in idx.items():
        assert r["messages"]==inputs(packets[g,t],idx[g,a,t-1,s]["raw"] if a=="history" and t>1 else None)
        assert r["fingerprint"]==sha(OUT/"manifest.json")
        ref=refs[g]
        gold=ref["stages"][t-1]["answer"]
        values=gold if isinstance(gold,list) else ([gold["value"]+" "+gold["unit"]] if isinstance(gold,dict) else [gold])
        answer=parsed(r["raw"])
        status=("excluded" if ref["status"]=="quarantine" else "invalid" if answer is None else
                "match" if norm(answer) in {norm(v) for v in values} else "nonmatch")
        tally[ref["dataset"],a,t,status]+=1
        audit.append(dict(group=g,source_id=ref["source_id"],dataset=ref["dataset"],arm=a,stage=t,seed=s,
                          reference=gold,reference_status=ref["status"],answer=answer,result=status))
    (OUT/"audit.jsonl").write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in audit))
    lines=["# 四套外部改写题：GPU 3 单智能体开发集试跑","",
           "12 道原题 × 3 个阶段 × 3 个种子 = 108 条分阶段回答；另有 36 条相同 T3 题面、同种子、去掉本人历史的回答。每条历史仅为同题同种子的本人上一阶段原文。无同伴、无 Judge。两道隔离题收集输出但整题排除比较。以下不是正式诊断准确率。",
           "", "|来源|题数（排除）|T1 历史路径|T2 历史路径|T3 历史路径|T3 无历史|","|---|---:|---:|---:|---:|---:|"]
    for d in ["proof","hotpot","iirc","vit"]:
        cs=[v for v in refs.values() if v["dataset"]==d]
        vals=[]
        for a,t in JOBS:
            n=sum(tally[d,a,t,key] for key in ["match","nonmatch","invalid"])
            vals.append(f"{tally[d,a,t,'match']}/{n}")
        lines.append("|"+"|".join([d,f"{len(cs)}（{sum(v['status']=='quarantine' for v in cs)}）",*vals])+"|")
    lines+=["","分子是标准化答案与阶段草案精确一致的次数，分母是该组非隔离响应数（含格式错误）。对开放问答，同义表述可能不匹配，不能把不匹配都称为推理错误。ProofWriter 用程序核验的三值参考；其他来源未经独立盲审。三个种子重复同一题，不视作三道独立题。", "",
            f"可解析回答 {sum(r['answer'] is not None for r in audit)}/144。按组逐条结果见 audit.jsonl；实际提示和原始回答见 outputs.jsonl。"]
    pairs=[(parsed(idx[g,"history",3,s]["raw"]),parsed(idx[g,"fresh",3,s]["raw"])) for g in refs for s in SEEDS]
    valid=[(x,y) for x,y in pairs if x is not None and y is not None]
    lines+=["",f"T3 同题同种子有历史 vs 无历史：{len(valid)}/36 对均有可解析答案；"
            f"其中 {sum(norm(x)!=norm(y) for x,y in valid)} 对的标准化答案不同。只比较答案，不代表解释相同。","",
            "## T3 逐题阅读","", "|来源 ID|暂定参考|有历史时的不同回答|无历史时的不同回答|","|---|---|---|---|"]
    for g,ref in refs.items():
        answers=[" / ".join(sorted({str(parsed(idx[g,a,3,s]["raw"])) for s in SEEDS})) for a in ("history","fresh")]
        label="隔离，不计分" if ref["status"]=="quarantine" else str(ref["stages"][2]["answer"])
        lines.append("|"+"|".join([ref["source_id"],label,*answers])+"|")
    (OUT/"REPORT_ZH.md").write_text("\n".join(lines)+"\n")
    print("\n".join(lines[4:10]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["run","report"])
    args=p.parse_args()
    run() if args.action=="run" else report()
