"""Render the frozen ProofWriter GPU4 transcript as a bilingual reader, without inference."""
import json
from pathlib import Path
import re

from build import atoms

NAMES=dict(zip("Anne Bob Charlie Dave Erin Fiona Gary Harry bear cat cow dog mouse rabbit squirrel tiger".split(),
               "安妮 鲍勃 查理 戴夫 埃琳 菲奥娜 加里 哈里 熊 猫 牛 狗 老鼠 兔子 松鼠 老虎".split()))
NAMES.update({"bald eagle":"白头海雕","someone":"对象 X","something":"对象 X"})
ATTR=dict(zip("big blue cold furry green kind nice quiet red rough round smart white young".split(),
              "大的 蓝色的 冷的 有毛的 绿色的 善良的 友善的 安静的 红色的 粗糙的 圆的 聪明的 白色的 年轻的".split()))
VERBS=dict(zip("chases eats likes needs sees visits".split(),"追赶 吃 喜欢 需要 看见 拜访".split()))
LABEL={"True":"真","False":"假","Unknown":"未知"}


def clause(atom):
    s,v,o,sign=atom
    neg="不" if sign=="-" else ""
    if v=="is":
        return NAMES[s]+neg+"是"+ATTR[o]
    return NAMES[s]+neg+VERBS[v]+("自己" if s==o else NAMES[o])


def zh(record):
    chain=atoms(record["representation"])
    if len(chain)==1:
        return clause(chain[0])+"。"
    prefix="对任一对象 X，" if any(x in ("someone","something") for a in chain for x in a) else ""
    return prefix+"如果"+"，并且".join(clause(a) for a in chain[:-1])+"，那么"+clause(chain[-1])+"。"


def render(root):
    def read(name):
        return [json.loads(l) for l in (root/name).read_text().splitlines()]
    src={x["group_id"]:x for x in read("sources.jsonl")}
    stages={(x["group_id"],x["stage"]):x for x in read("stages.jsonl")}
    refs=read("references.jsonl")
    rows={x["id"]:x for x in read("outputs.jsonl")}
    translations=json.loads((root/"reasoning_zh.json").read_text())
    seen=set()
    doc=["# ProofWriter 分阶段辩论：24 道题的中英对照逐字稿","",
         "**先看题，再看发言。** 每题只问一个命题。T1、T2、T3 并不是三道不同的问题，而是同一问题的三份材料：所有规则从 T1 起可见，事实分批加入，前面给出的证据不撤回，到 T3 才给齐原题材料。原数据只有完整理论和最终答案；分批的顺序及阶段参考是本实验新增的。","",
         "**怎样判真、假、未知？** 只按题内规则推理。能推出所问命题，答真；能推出其否定，答假；两者都推不出，答未知。“不能证明为真”不等于“已证明为假”。","",
         "**谁看到了什么？** 每阶段先看该页的有效材料。T1-R0 无历史；T2、T3 的 R0 只看到自己上一阶段的 R2。R1 和 R2 看同阶段上一轮三人的回答，同轮发言互不可见。A1–A3 是三个智能体。中文译文、完整原材料总览、未来阶段及事后参考不是当轮提示。译文保留模型的错误推论，不是标准解释。","",
         "## 目录",""]
    for i,ref in enumerate(refs,1):
        g=ref["group_id"]
        doc.append(f"{i}. [{zh(src[g]['question'])}（{ref['source_id']}）](#item-{i:02})")
    for i,ref in enumerate(refs,1):
        g=ref["group_id"]; s=src[g]; q=s["question"]; qzh=zh(q).rstrip("。")
        materials={**s["triples"],**s["rules"]}
        order=sorted(s["triples"],key=lambda k:int(k[6:]))+sorted(s["rules"],key=lambda k:int(k[4:]))
        assert " ".join(materials[k]["text"] for k in order).split()==s["theory"].split()
        snapshots=[[e["eid"] for e in stages[g,t]["active_evidence"]] for t in (1,2,3)]
        assert set(snapshots[-1])==set(order)
        facts=set(s["triples"])
        ids=lambda seq:"、".join(seq) or "无"
        doc+=["",f'<a id="item-{i:02}"></a>',f"## 第 {i} 题：{qzh}（{ref['source_id']}）","",
              f"**原题**：{q['question']}　**中文任务**：根据题内材料，判断「{qzh}」是真、假还是未知。","",
              "### 原材料怎样切成三份？","",
              "下面按原始 theory 的句序列出全部事实与规则。末列是本实验添加的发放时间；从该阶段起，这条材料在后续阶段一直可见。","",
              "|证据 ID|原材料英文原句|中文全译|首次可见|","|---|---|---|---|"]
        for k in order:
            first=next(t for t,pack in enumerate(snapshots,1) if k in pack)
            doc.append(f"|{k}|{materials[k]['text']}|{zh(materials[k])}|T{first}|")
        doc+=["","|阶段|本次首次给出的事实|尚未给出的原题事实|阶段参考（事后）|","|---|---|---|---|"]
        prev=set()
        for t,pack in enumerate(snapshots,1):
            doc.append(f"|T{t}|{ids(k for k in pack if k in facts-prev)}|{ids(k for k in order if k in facts-set(pack))}|{LABEL[ref['stages'][t-1]['answer']]}|")
            prev=set(pack)
        for t,pack in enumerate(snapshots,1):
            st=stages[g,t]; gold=ref["stages"][t-1]; earlier=set(snapshots[t-2]) if t>1 else set()
            doc+=["",f"### T{t}｜阶段问题：能否判定「{qzh}」？","",
                  f"**智能体收到的任务**：{st['task']}  **待判断命题**：{st['question']}","",
                  f"**中文**：只用下面当前可见的规则与事实，判断「{qzh}」是真、假还是未知。R0、R1、R2 都回答这个问题，轮间不再加材料。","",
                  "|本阶段可见材料（实际输入顺序）|状态|英文原句|中文全译|","|---|---|---|---|"]
            for e in st["active_evidence"]:
                k=e["eid"]; assert materials[k]["text"]==e["text"]
                doc.append(f"|{k}|{'沿用' if k in earlier else '首次公开'}|{e['text']}|{zh(materials[k])}|")
            basis=gold["witness_ids"]
            why=("一条可复核的证明用到："+"；".join(f"{k}：{zh(materials[k]).rstrip('。')}" for k in basis)+"。"
                 if basis else "按当前规则反复推导，既得不到该命题，也得不到它的否定。")
            doc+=["",f"**事后对照，不给智能体**：{LABEL[gold['answer']]}（{gold['answer']}）。{why}"]
            for r in range(3):
                doc+=["",f"#### T{t}-R{r}｜"+("本阶段首次判断" if not r else "阅读上一轮发言后再次判断"),""]
                for a in range(1,4):
                    mid=f"{g}:T{t}-R{r}-A{a}"; x=rows[mid]; raw=x["raw"]; reply=json.loads(raw)
                    parts=re.split(r'(?<=[.!?])\s+(?=[A-Z])',reply["reasoning"]); seen.update(parts)
                    ans=str(reply["answer"])
                    doc += [f"**{mid}**（可见：{', '.join(x['parents']) or '无'}）","",
                            "```text",raw,"```","",f"**回答中译**：{LABEL[ans]}（{ans}）。","",
                            "**解释全译**："+"".join(translations[k] for k in parts),""]
    assert seen==set(translations) and len(rows)==648 and len(stages)==72
    result="\n".join(doc)
    blocks=re.findall(r'^\*\*([a-f0-9]{12}:T\d-R\d-A\d)\*\*[^\n]*\n\n```text\n(.*?)\n```',result,re.M|re.S)
    assert len(blocks)==len(rows) and dict(blocks)=={k:v["raw"] for k,v in rows.items()}
    (root/"TRANSCRIPT.md").write_text(result)


if __name__=="__main__":
    render(Path(__file__).resolve().parent/"results/proof_mad_gpu4_v1")
