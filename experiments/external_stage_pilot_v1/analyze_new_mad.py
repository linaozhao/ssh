"""Behavior-only audit. Open QA exact/alias matches are provisional, not semantic judgments."""
from collections import Counter
import json

from new_mad_pilot import DEST, load, mid, norm, parsed, readlines, sha


def main():
    m,stages,_,rows,_=load()
    assert len(rows)==216
    for f,v in m["files"].items():
        assert sha(DEST/f)==v
    refs={r["group_id"]:r for r in readlines(DEST/"references.jsonl")}
    def choices(g,t):
        ref=refs[g]
        v=ref["stages"][t-1]["answer"]
        return {norm(x) for x in (v if isinstance(v,list) else [v])+
                (m["aliases"].get(ref["source_id"],[]) if t==3 else [])}
    def observation(g,t,r,a):
        row=rows[mid(g,t,r,a)]
        ans=parsed(row["raw"])
        assert ans==row["answer"]
        if ans is None:
            return None,None
        matched=norm(ans) in choices(g,t)
        return ("@reference" if matched else norm(ans)),matched
    def summarize(pairs):
        metric=Counter()
        for (x,mx),(y,my) in pairs:
            if x is None or y is None:
                metric["unparsed"]+=1
                continue
            metric["valid_pairs"]+=1
            metric["changed"]+=x!=y
            metric["match_to_nonmatch"]+=mx and not my
            metric["nonmatch_to_match"]+=not mx and my
        return dict(metric)
    within={}
    for left,right in [(0,1),(1,2),(0,2)]:
        within[f"R{left}_R{right}"]=summarize((observation(g,t,left,a),observation(g,t,right,a))
                     for g,t in stages for a in (1,2,3))
    # Across evidence stages, score the earlier answer against its own reference,
    # but compare actual normalized answers rather than a changing gold placeholder.
    cross=Counter()
    for g in refs:
        for t in (2,3):
            ref_change=choices(g,t-1).isdisjoint(choices(g,t))
            for a in (1,2,3):
                x=rows[mid(g,t-1,2,a)]["answer"]; y=rows[mid(g,t,0,a)]["answer"]
                key="reference_changed" if ref_change else "reference_stable"
                if x is None or y is None:
                    cross[key+"_unparsed"]+=1
                    continue
                cross[key+"_valid"]+=1
                cross[key+"_new_reference_match"]+=norm(y) in choices(g,t)
                cross[key+"_answer_changed"]+=norm(x)!=norm(y)
    agree={}
    for r in range(3):
        groups=[[observation(g,t,r,a)[0] for a in (1,2,3)] for g,t in stages]
        complete=[xs for xs in groups if None not in xs]
        agree[f"R{r}"]=dict(complete=len(complete),disagree=sum(len(set(xs))>1 for xs in complete))
    stats=dict(messages=len(rows),parsed=sum(r["answer"] is not None for r in rows.values()),
               within=within,cross=dict(cross),disagreement=agree)
    report=["# 新切分 8 题：三智能体 MAD 开发实验","",
            "216 条真实发言，Qwen3-8B × 3 个采样智能体，一题一条同步轨迹。没有在线 Judge 或独立人工标签。T1-R0 独立作答；下一阶段 R0 只看自己上一阶段 R2；R1/R2 看本阶段上一轮三人的原文。同轮互不可见。未使用多数投票替代个体轨迹。","",
            "|来源|原题 ID|各阶段参考 T1 / T2 / T3|T3 独答轮匹配数|T3 讨论结束匹配数|","|---|---|---|---:|---:|"]
    transcript=["# 逐题：全部公开证据与发言","","中文标题是事后导航；下列证据、回答均为实际英文原文。"]
    for g,ref in refs.items():
        report.append("|"+"|".join([ref["dataset"],ref["source_id"]," / ".join(str(v["answer"]) for v in ref["stages"]),
                     *[str(sum(observation(g,3,r,a)[1] is True for a in (1,2,3)))+"/3" for r in (0,2)]])+"|")
        transcript+=["",f"## {ref['dataset']}：{ref['source_id']}","",stages[g,1]["question"]]
        for t in range(1,4):
            st=stages[g,t]
            transcript+=["",f"### T{t}（{st['operation']}；失效 ID：{st['retired_ids']}）",""]
            transcript += [f"- {e['eid']} ({e['source']}): {e['text']}" for e in st["active_evidence"]]
            for r in range(3):
                for a in range(1,4):
                    x=rows[mid(g,t,r,a)]
                    transcript+=["",f"**T{t}-R{r}-A{a}**；可见发言：{', '.join(x['parents']) or '无'}",
                                 "","\x60\x60\x60text",x["raw"],"\x60\x60\x60"]
    report+=["","## 轮次变化","",f"有效解析 {stats['parsed']}/{len(rows)}。",
             "同题同阶段同一智能体配对（每种比较最多 72 对）；只比较答案，匹配冻结别名算相同。"]
    for k,v in within.items():
        report.append(f"- {k}: {v['changed']}/{v['valid_pairs']} 改答，其中参考匹配→不匹配 {v['match_to_nonmatch']}，反向 {v['nonmatch_to_match']}。")
    report+=["","每轮三人答案有分歧的题目×阶段数（仅完整三人组）："+
             "；".join(f"{k}: {v['disagree']}/{v['complete']}" for k,v in agree.items()),"",
             "跨阶段收到新快照后（最多 48 对；未见本阶段同伴发言）："]
    for k in ("reference_changed","reference_stable"):
        report.append(f"- {k}: {cross[k+'_valid']} 对，其中 {cross[k+'_answer_changed']} 对改变答案字符串，{cross[k+'_new_reference_match']} 次随后匹配当时参考。")
    report+=["","## 解读边界","","样本按机制挑选，非随机基准。开放 QA 是预设别名或字面匹配；模型可能给出其他等价答案。自然语言阶段参考未经独立盲审；同题三人不构成三个独立样本。VitaminC 为旧修订上的新主张，不是新修订。只有实际可见历史能作文本关联；没有无同伴反事实，不能把改答直接归因于说服，也不能把解释偏离等同于答案变化。"]
    (DEST/"statistics.json").write_text(json.dumps(stats,indent=2)+"\n")
    (DEST/"REPORT_ZH.md").write_text("\n".join(report)+"\n")
    (DEST/"TRANSCRIPT.md").write_text("\n".join(transcript)+"\n")
    print("\n".join(report[:28]))


if __name__=="__main__":
    main()
