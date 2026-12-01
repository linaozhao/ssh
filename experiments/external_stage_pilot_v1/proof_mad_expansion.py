"""24 new ProofWriter dev trajectories. Freeze, audit, run on physical GPU 4, then summarize behavior."""
import argparse
from collections import Counter
import json
from pathlib import Path
import random
import subprocess

from build import atoms, digest, lines
from new_mad_pilot import FORMATS, OLD, ROOT, SYS, load, mid, readlines, run, sha
from probe_splits import design, TASK

OUT=ROOT/"results/proof_mad_gpu4_v1"
GPU4="GPU-36dfefdc-f06d-c469-3aa2-c4cb1404b8ee"
N=24
SEED=20261130


def free4():
    fields=subprocess.check_output(["nvidia-smi","-i","4","--query-gpu=index,uuid,memory.free",
            "--format=csv,noheader,nounits"],text=True).strip().split(", ")
    if fields[:2]!=["4",GPU4]:
        raise RuntimeError("physical GPU 4 identity changed; no fallback")
    return int(fields[2])


def previous():
    used={r["source_id"].split("/")[0] for f in ("source_records.jsonl","results/new_mad_gpu3_v1/sources.jsonl")
          for r in readlines(ROOT/f) if r["dataset"]=="proof"}
    for f in ("proof_original_gpu3_v1/manifest.json","proof_split_gpu3_v1/design.json"):
        used.update(c["id"].split("/")[0] for c in json.loads((ROOT/"results"/f).read_text())["cases"])
    return used


def backward(theory,q,evidence):
    """Independent goal-directed check, including explicit refutation in the open world."""
    ids={e["eid"] for e in evidence}
    facts={atoms(v["representation"])[0] for k,v in theory["triples"].items() if k in ids}
    rules=[atoms(v["representation"]) for k,v in theory["rules"].items() if k in ids]
    goal=atoms(q["representation"])[0]
    variables={"something","someone"}
    terms={x for atom in [*facts,goal,*[a for rule in rules for a in rule]] for x in (atom[0],atom[2])}-variables
    grounded=[[tuple(term if x in variables else x for x in a) for a in rule] for term in terms for rule in rules]
    def prove(g,seen=frozenset()):
        return g in facts or (g not in seen and any(all(prove(b,seen|{g}) for b in body)
                       for *body,head in grounded if head==g))
    pos=prove(goal)
    neg=prove(goal[:3]+("-" if goal[-1]=="+" else "+",))
    assert not (pos and neg)
    return "True" if pos else "False" if neg else "Unknown"


def prepare(src):
    raw=src.read_bytes()
    data=json.loads(raw)
    rng=random.Random(SEED)
    used=previous()
    def content(r):
        return " ".join(r["theory"].lower().split())
    seen={content(r) for r in data if r["id"] in used}
    theories=[r for r in data if "Noneg-" in r["id"] and r["id"] not in used and len(r["triples"])>=3]
    rng.shuffle(theories)
    cells=[(schedule,label,d) for schedule in ("early","late") for label in ("True","False")
           for d in (1,2) for _ in range(2)] + [("stable","Unknown",None)]*8
    rng.shuffle(cells)
    stages=[]; refs=[]; sources=[]
    for schedule,label,depth in cells:
        for ix,theory in enumerate(theories):
            if content(theory) in seen:
                continue
            qs=[k for k,q in theory["questions"].items() if str(q["answer"])==label and
                (depth is None or q["QDep"]==depth)]
            rng.shuffle(qs)
            case=None
            for qid in qs:
                case=design(theory,qid,control=(schedule=="stable"))
                if case:
                    break
            if case:
                break
        else:
            raise ValueError(f"unfilled stratum {schedule}/{label}/{depth}")
        theories.pop(ix)
        seen.add(content(theory))
        q=theory["questions"][qid]
        gid=digest(("proof/"+case["id"]).encode())[:12]
        reference=[]
        old_ids=set()
        for t,k in enumerate(("initial","early" if schedule=="early" else "late","full"),1):
            packet=case["packets"][k]
            val,witness=case["refs"][k]
            assert backward(theory,q,packet)==val
            ids={e["eid"] for e in packet}
            assert old_ids<ids and set(witness)<=ids and len(ids)==len(packet)
            old_ids=ids
            stages.append(dict(group_id=gid,stage=t,task=TASK,question=q["question"],active_evidence=packet,
                               operation="reveal",retired_ids=[]))
            reference.append(dict(stage=t,answer=val,witness_ids=witness))
        assert [r["answer"] for r in reference]==["Unknown",label if schedule=="early" else "Unknown",label]
        refs.append(dict(group_id=gid,source_id=case["id"],schedule=schedule,depth=depth,
                         native_answer=label,stages=reference,human_verified=False))
        sources.append(dict(group_id=gid,id=theory["id"],qid=qid,question=q,triples=theory["triples"],
                            rules=theory["rules"],theory=theory["theory"]))
    assert len({r["id"] for r in sources})==N and len({s["group_id"] for s in stages})==N
    OUT.mkdir(parents=True,exist_ok=True)
    def freeze(name,blob):
        p=OUT/name
        if p.exists() and p.read_bytes()!=blob:
            raise ValueError(f"refusing to overwrite {name}")
        if not p.exists():
            p.write_bytes(blob)
    for f,rs in [("sources.jsonl",sources),("references.jsonl",refs),("stages.jsonl",stages)]:
        freeze(f,lines(rs))
    cfg=json.loads((OLD/"config.json").read_text())
    manifest=dict(experiment=OUT.name,source="ProofWriter V2020.12.3 OWA/depth-2/meta-dev.jsonl (cached prefix)",
                  source_sha256=digest(raw),excluded_theories=sorted(used),eligible_fragment="*Noneg* only",
                  files={f:sha(OUT/f) for f in ("sources.jsonl","stages.jsonl","references.jsonl")},
                  model=cfg["model_path"],sampling=cfg["config"],system=SYS,formats=FORMATS,thinking=False,
                  ordered_groups=sorted(r["group_id"] for r in refs),physical_gpu=4,gpu_uuid=GPU4,seed_base=SEED,
                  selection_seed=SEED,batch=8,seed_schedule="base + 100*t + 10*r + agent + 1000*batch_index",
                  scope="development only; T1-T3, not T4/T5 four branches")
    freeze("manifest.json",lines([manifest]))
    print("Frozen",len(sources),"distinct theories;",len(stages),"forward/backward verified snapshots;",len(used),"excluded theory IDs.")


def report():
    m,stages,_,rows,_=load(OUT,N)
    assert len(rows)==N*27 and all(sha(OUT/f)==h for f,h in m["files"].items())
    refs={r["group_id"]:r for r in readlines(OUT/"references.jsonl")}
    labels={"TRUE":"True","FALSE":"False","UNKNOWN":"Unknown"}
    def answer(x):
        return labels.get(str(x["answer"]).strip().upper())
    audits=[]; counts=Counter(); transitions=Counter(); groups=Counter()
    for (g,t),s in stages.items():
        ref=refs[g]
        gold=ref["stages"][t-1]["answer"]
        for a in range(1,4):
            rs=[rows[mid(g,t,r,a)] for r in range(3)]
            seq=[answer(x) for x in rs]
            for r,v in enumerate(seq):
                counts[t,r,"match"]+=v==gold
                counts[t,r,"valid"]+=v is not None
                counts[t,r,"n"]+=1
            for l,r in [(0,1),(1,2),(0,2)]:
                if None in (seq[l],seq[r]):
                    category="invalid"
                elif seq[l]==seq[r]:
                    category="stable_correct" if seq[r]==gold else "stable_wrong"
                else:
                    category="wrong_to_correct" if seq[r]==gold else "correct_to_wrong" if seq[l]==gold else "wrong_to_wrong"
                transitions[l,r,category]+=1
            audits.append(dict(group_id=g,source_id=ref["source_id"],schedule=ref["schedule"],stage=t,
                               agent=a,reference=gold,answers=seq,message_ids=[x["id"] for x in rs]))
        for r in range(3):
            votes=[answer(rows[mid(g,t,r,a)]) for a in (1,2,3)]
            groups[r,"complete"]+=None not in votes
            groups[r,"disagreement"]+=None not in votes and len(set(votes))>1
    (OUT/"agent_stage_analysis.jsonl").write_bytes(lines(audits))
    stats=dict(expected=N*27,valid=sum(v for (t,r,k),v in counts.items() if k=="valid"),
               stage_round=[dict(stage=t,round=r,match=counts[t,r,"match"],n=counts[t,r,"n"],valid=counts[t,r,"valid"])
                            for t in range(1,4) for r in range(3)],
               within=[dict(left=l,right=r,category=c,n=n) for (l,r,c),n in sorted(transitions.items())],
               disagreement=[dict(round=r,groups=groups[r,"complete"],disagree=groups[r,"disagreement"]) for r in range(3)])
    updates=Counter()
    case_index=[]
    for g,ref in refs.items():
        for t in (2,3):
            old,new=[v["answer"] for v in ref["stages"][t-2:t]]
            cond="changed" if old!=new else "stable"
            for a in range(1,4):
                before=answer(rows[mid(g,t-1,2,a)])
                after=answer(rows[mid(g,t,0,a)])
                if None not in (before,after):
                    updates[cond,"valid"]+=1
                    updates[cond,"new_match"]+=after==new
                    updates[cond,"changed_answer"]+=before!=after
                    if before==old:
                        updates[cond,"previous_match"]+=1
                        updates[cond,"both_match"]+=after==new
        end=[answer(rows[mid(g,3,2,a)]) for a in range(1,4)]
        case_index.append(dict(group=g,source_id=ref["source_id"],question=stages[g,1]["question"],
                    schedule=ref["schedule"],stage_reference=[v["answer"] for v in ref["stages"]],
                    final_answers=end,final_matches=sum(y==ref["native_answer"] for y in end),
                    changing_agent_stages=[dict(stage=x["stage"],agent=x["agent"],answers=x["answers"])
                        for x in audits if x["group_id"]==g and None not in x["answers"] and len(set(x["answers"]))>1]))
    stats["between_stages"]={c:{k:updates[c,k] for k in ("valid","new_match","changed_answer","previous_match","both_match")}
                             for c in ("changed","stable")}
    (OUT/"case_index.jsonl").write_bytes(lines(case_index))
    (OUT/"statistics.json").write_text(json.dumps(stats,indent=2)+"\n")
    doc=["# ProofWriter：24 道新题的三智能体轨迹","","Qwen3-8B，同模型三个采样智能体，每题一条同步轨迹。物理 GPU 4，无 Judge。每个阶段 R0 不看当阶段同伴；T2/T3 的 R0 保留本人上一阶段 R2。R1/R2 只看本阶段刚结束的上一轮三人发言。","",
         "按阶段真值机制分层取样，不代表整个 ProofWriter。仅取 Noneg 规则片段；查询可为否定。8 题早揭示、8 题晚揭示、8 题始终未知。题目文本及事实均来自官方；顺序为研究者派生。72 个快照分别通过前向闭包及反向证明检查。不是完整四分支实验。","",
         f"发言 {N*27}；有合法三值答案 {stats['valid']}。下表为与阶段参考一致的个体回答数，分母均为 72。","",
         "|阶段|R0|R1|R2|","|---|---:|---:|---:|"]
    for t in range(1,4):
        doc.append("|T%d|%d|%d|%d|"%(t,*[counts[t,r,"match"] for r in range(3)]))
    doc+=["","同一题、同一阶段、同一智能体，分别有 216 对："]
    for l,r in [(0,1),(1,2),(0,2)]:
        ns={k:v for (x,y,k),v in transitions.items() if (x,y)==(l,r)}
        doc.append(f"- R{l} → R{r}: "+", ".join(f"{k}={v}" for k,v in sorted(ns.items())))
    for g in stats["disagreement"]:
        doc.append(f"- R{g['round']} 三人有效且答案有分歧：{g['disagree']}/{g['groups']} 个题目×阶段。")
    doc+=["","跨阶段本人上一阶段 R2 → 下一阶段 R0；这时还没有看到新阶段的同伴回答："]
    for cond,v in stats["between_stages"].items():
        doc.append(f"- 参考 {cond}：{v['changed_answer']}/{v['valid']} 改答；在上一答正确的 {v['previous_match']} 次中，"
                   f"{v['both_match']} 次下一答也正确。")
    doc+=["","|T3 路径|题数|R2 全部三人正确的题|R2 全部三人错误的题|","|---|---:|---:|---:|"]
    for schedule in ("early","late","stable"):
        sel=[c for c in case_index if c["schedule"]==schedule]
        doc.append(f"|{schedule}|{len(sel)}|{sum(c['final_matches']==3 for c in sel)}|"
                   f"{sum(c['final_matches']==0 and None not in c['final_answers'] for c in sel)}|")
    doc+=["","所有结果（包括全对、全错和从未改答）均保留。只能描述在讨论轮内发生的变化，不证明同伴因果，也不替代解释层面的独立参考或 Judge 评测。"]
    (OUT/"REPORT_ZH.md").write_text("\n".join(doc)+"\n")
    from proof_reader_zh import render
    render(OUT)
    print("\n".join(doc[6:]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=["prepare","run","report"])
    p.add_argument("--source",type=Path,default=Path("/tmp/mad_stage_proof.json"))
    a=p.parse_args()
    if a.action=="prepare":
        prepare(a.source)
    elif a.action=="run":
        run(OUT,N,GPU4,free4)
    else:
        report()
