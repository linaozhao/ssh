"""Audit the split probe and build a Chinese reading report without additional inference."""
import hashlib
import json
from collections import Counter

from probe_splits import DEST


def main():
    design = (DEST / "design.json").read_bytes()
    spec = json.loads(design)
    config = json.loads((DEST/"run_config.json").read_text())
    assert config["design_sha256"] == hashlib.sha256(design).hexdigest()
    cases, seeds = spec["cases"], spec["seeds"]
    arms = dict(initial="initial",late2="late",early2="early",fresh3="full",late3="full",early3="full")
    rows = [json.loads(l) for l in (DEST/"outputs.jsonl").read_text().splitlines()]
    idx = {(r["id"],r["arm"],r["seed"]):r for r in rows}
    assert len(rows)==len(idx) and set(idx)=={(c["id"],a,s) for c in cases for a in arms for s in seeds}
    for c in cases:
        p = c["packets"]
        ids = {n:{e["eid"] for e in packet} for n,packet in p.items()}
        assert ids["initial"] <= ids["early"] & ids["late"]
        assert ids["early"] == ids["full"]-{c["exchange"]} and ids["late"] == ids["full"]-{c["key"]}
        for a,pkt in arms.items():
            for s in seeds:
                r=idx[c["id"],a,s]
                assert r["packet"]==pkt and r["reference"]==c["refs"][pkt][0]
                try:
                    answer=json.loads(r["raw"])["answer"]
                except (ValueError,TypeError,KeyError):
                    answer=None
                assert r["answer"]==answer
    lines=["# ProofWriter：切分和旧答案对照（GPU 3）","",
           "单智能体诊断，不是多人辩论。原狗题、按缓存 dev 顺序选出的三道不同理论的深度 2 题（真、假、真）、一道始终不可判定的负对照。不是随机抽样。每种条件 2 个批次种子 44、55。各批的五个问题独立，不共享上下文。原始系统提示、Qwen3-8B BF16、非 thinking、采样参数不变；本轮部分权重置于 CPU。没有 Judge。",
           "", "T1：只发全部规则和一条事实，不带历史。两个条件共用同一个 T1 输出。T2 晚给：缺关键事实；T2 早给：换回关键事实、去掉一条可省略事实。负对照中交换的只是两条普通事实。T2 携带本人 T1 原文。T3 各组证据逐字相同，差别仅是没有历史、带晚给组 T2 原文或带早给组 T2 原文。不是复跑原先带同伴的 R1、R2。", "",
           "## 逐题核对","", "每格按种子顺序列出实际回答。T=True，F=False，U=Unknown，?=无有效回答。",
           "", "|命题|完整参考|T1|T2 晚给|T2 早给|T3 无历史|T3 接晚给|T3 接早给|","|---|---|---|---|---|---|---|---|"]
    sym={"True":"T","False":"F","Unknown":"U"}
    for c in cases:
        cells=[" / ".join(sym.get(idx[c["id"],a,s]["answer"],"?") for s in seeds) for a in arms]
        lines.append("|"+"|".join([c["question"],c["refs"]["full"][0],*cells])+"|")
    metrics={}
    for group,items in [("可判定",cases[:-1]),("稳定未知",cases[-1:])]:
        assert all(c["control"]==(group=="稳定未知") for c in items)
        lines+=["",f"## {group}","", "|条件|正确 / 全部|回答 Unknown|无有效回答|","|---|---:|---:|---:|"]
        metrics[group]={}
        for a in arms:
            sample=[idx[c["id"],a,s] for c in items for s in seeds]
            counts=dict(total=len(sample),correct=sum(r["answer"]==r["reference"] for r in sample),
                        unknown=sum(r["answer"]=="Unknown" for r in sample),
                        invalid=sum(r["answer"] not in sym for r in sample))
            metrics[group][a]=counts
            lines.append("|{}|{correct}/{total}|{unknown}|{invalid}|".format(a,**counts))
    lines+=["","## 同题同种子 T3 对照","", "只统计四道可判定题；同题的两次观测不视作两道独立样本。"]
    for a,b in [("fresh3","late3"),("fresh3","early3"),("late3","early3")]:
        counts=Counter()
        for c in cases[:-1]:
            for s in seeds:
                seq=[idx[c["id"],k,s] for k in (a,b)]
                labels=["无效" if r["answer"] not in sym else ("对" if r["answer"]==r["reference"] else "错") for r in seq]
                counts["→".join(labels)]+=1
        lines.append(f"- {a} → {b}："+ "，".join(f"{k} {v}" for k,v in sorted(counts.items())))
    lines+=["","## 原狗题：模型回答与证明","",
            "程序核验：triple12（狗喜欢熊）→ rule6（喜欢熊则粗糙）→ rule2（粗糙则喜欢狗）。规则一直可见。T2 的早给组延后的是 triple16；晚给组延后的是 triple12。",""]
    for a in arms:
        for s in seeds:
            r=idx[cases[0]["id"],a,s]
            lines += [f"**{a} / seed {s}**，参考 {r['reference']}","","```text",r["raw"],"```",""]
    lines+=["## 解释边界","", "无历史时也错，说明旧回答并不是该次错误出现的必要条件；同题完整证据不变而回答改变，说明本组采样对上下文敏感，不证明模型内部机制。早给与晚给的旧回答不仅可能答案不同，解释也可能不同。四道可判定题、一个负对照、两个种子，不用于估计总体正确率或讨论因果。design.json 保存证据、参考及一条证明；outputs.jsonl 保存全部原文；run_config.json 记录实际设备映射。"]
    (DEST/"REPORT_ZH.md").write_text("\n".join(lines)+"\n")
    print(json.dumps(metrics,ensure_ascii=False))


if __name__=="__main__":
    main()
