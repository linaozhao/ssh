"""Build the 4 x 24 development panel from local native records, before inference."""
import collections
import difflib
import io
import json
import random
import re
import sys
import tarfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "proof_private_evidence_v2"))
import protocol as old
from proof_mad_expansion import previous, backward
from probe_splits import design

DATA = HERE / "panel_frozen.jsonl"
HOT = Path("/data/zla/mad_drift_benchmark/data/raw_downloads/hotpotqa__hotpot_qa/fullwiki/validation-00000-of-00001.parquet")
TASK = dict(proof="Judge the statement under open-world rules: True, False, or Unknown.",
            hotpot="Answer the question with a short answer span, or Unknown if the supplied evidence is insufficient.",
            iirc="Answer the question with a short answer span, or Unknown if the supplied evidence is insufficient.",
            vit="Judge the claim using the visible text of the target snapshot: SUPPORTS, REFUTES or Unknown. An excerpt may be incomplete.")

def norm(s):
    return " ".join(re.findall(r"\w+", s.casefold()))

def contains(s, phrase):
    return " "+norm(phrase)+" " in " "+norm(s)+" "

def e(i, source, text):
    return dict(eid=i, source=source, text=text)

def item(ds,sid,cluster,q,t1,t2,key,answer,**meta):
    return dict(dataset=ds,source_id=sid,cluster=cluster,group=ds+"-"+old.digest(sid)[:12],
                question=q,task=TASK[ds],initial=t1,common=t2,key=key,answer=answer,**meta)

def proof():
    theories=json.loads(Path("/tmp/mad_stage_proof.json").read_text())
    lookup={r["id"]:r for r in theories}
    stages={(r["group_id"],r["stage"]):r for r in old.read(old.OLD/"stages.jsonl")}
    used=previous() | {r["id"] for r in old.read(old.OLD/"sources.jsonl")}
    def row(src,sid,initial,common,key,**extra):
        q=src["question"]
        assert [backward(src,q,x) for x in (initial,common,common+[key])]==["Unknown","Unknown",str(q["answer"])]
        return item("proof",sid,src["id"],q["question"],initial,common,key,str(q["answer"]),theory=src,**extra)
    for c in old.cases():
        yield row(c["src"],c["source_id"],stages[c["group"],1]["active_evidence"],c["common"],c["key"],
                  legacy_group=c["group"])
    for n in range(16):
        for t in lookup.values():
            if t["id"] in used or "Noneg-" not in t["id"]: continue
            for qid,q in t["questions"].items():
                if str(q["answer"])!=("True","False")[n%2] or q["QDep"]!=1+n//2%2: continue
                d=design(t,qid)
                if not d: continue
                pk=d["packets"]
                src=dict(id=t["id"],question=q,triples=t["triples"],rules=t["rules"])
                yield row(src,d["id"],pk["initial"],pk["late"],next(v for v in pk["full"] if v["eid"]==d["key"]))
                used.add(t["id"])
                break
            else: continue
            break
        else: raise ValueError("insufficient distinct late ProofWriter theories")

def hotpot():
    import pyarrow.parquet as pq
    rows=(r for b in pq.ParquetFile(HOT).iter_batches(batch_size=64) for r in b.to_pylist())
    for r in rows:
        sf=r["supporting_facts"]
        if r["type"]!="bridge" or len(sf["title"])!=2 or len(set(sf["title"]))!=2: continue
        pairs=list(zip(sf["title"],sf["sent_id"]))
        titles=r["context"]["title"]
        if any(title not in titles or not 0<=i<len(r["context"]["sentences"][titles.index(title)]) for title,i in pairs): continue
        for (left,i),(right,j) in (pairs,pairs[::-1]):
            titles=r["context"]["title"]
            def sent(title,n):
                return r["context"]["sentences"][titles.index(title)][n].strip()
            s1,s2=sent(left,i),sent(right,j)
            ans=r["answer"]
            if (not contains(s1,right) or contains(r["question"],right) or not contains(s2,ans)
                or contains(" ".join([left,right,s1,r["question"]]),ans) or ans.lower() in ("no","yes")): continue
            a=[e("page",left,left)]
            yield item("hotpot",r["id"],left,r["question"],a,a+[e("bridge",left,s1)],e("target",right,s2),ans,
                       source_locations=pairs,bridge_page=right)
            break

def iirc():
    b=zlib.decompressobj(31).decompress(Path("/tmp/mad_iirc_dev_prefix_2m.tgz").read_bytes())
    with tarfile.open(fileobj=io.BytesIO(b)) as t:
        pages=json.load(t.extractfile(next(m for m in t if m.name=="iirc_train_dev/dev.json")))
    for p in pages:
        for q in p["questions"]:
            a=q["answer"]
            if a["type"]!="span" or len(a["answer_spans"])!=1: continue
            ans=a["answer_spans"][0]["text"].strip()
            if len(ans.split())>12: continue
            main=[e("main"+str(i),p["title"],x["text"]) for i,x in enumerate(q["context"]) if x["passage"]=="main"]
            links=[x for x in q["context"] if x["passage"]!="main"]
            if not main or len(links)!=1 or len(ans)<2: continue
            link=links[0]
            if not contains(link["text"],ans) or contains(" ".join([p["title"],q["question"]]+[x["text"] for x in main]),ans): continue
            t1=[e("page",p["title"],p["title"])]
            yield item("iirc",q["qid"],p["title"],q["question"],t1,t1+main,
                       e("link",link["passage"],link["text"]),ans,linked_page=link["passage"])

def vitamin():
    pairs=collections.defaultdict(dict)
    for r in json.loads(Path("/tmp/mad_stage_vit.json").read_text()):
        if r["revision_type"]=="real":
            pairs[r["case_id"],r["page"],r["claim"],r["wiki_revision_id"]][r["label"]]=r
    for (_,page,q,_),rs in pairs.items():
        for label in ("SUPPORTS","REFUTES"):
            other="REFUTES" if label=="SUPPORTS" else "SUPPORTS"
            if label not in rs or other not in rs: continue
            cmp,target=rs[other],rs[label]
            if cmp["evidence"]==target["evidence"] or "�" in str(rs): continue
            # Counterexample to guessing the full label: BOTH opposite native texts contain this fragment.
            blocks=difflib.SequenceMatcher(None,cmp["evidence"].split(),target["evidence"].split(),autojunk=False).get_matching_blocks()
            block=max(blocks,key=lambda b:b.size)
            fragment=" ".join(target["evidence"].split()[block.b:block.b+block.size])
            if block.size<5 or not all(fragment in s for s in (cmp["evidence"],target["evidence"])) or fragment in (cmp["evidence"],target["evidence"]): continue
            start=[e("page","Topic",page)]
            yield item("vit",target["unique_id"],page,q,start,start+[e("excerpt","Partial target excerpt",fragment)],
                       e("target","Target snapshot: "+page,target["evidence"]),label,comparison_id=cmp["unique_id"],
                       comparison_label=other,hidden_alternative=cmp["evidence"],revision_id=target["wiki_revision_id"])

def validate(panel):
    if collections.Counter(c["dataset"] for c in panel)!=dict.fromkeys(TASK,24): raise ValueError("panel counts")
    for field in ("source_id","group","question","cluster"):
        if len({(r["dataset"],norm(r[field])) for r in panel})!=96: raise ValueError("duplicate "+field)
    for c in panel:
        assert c["initial"] and all(x in c["common"] for x in c["initial"])
        ev=c["common"]+[c["key"]]
        assert len({x["eid"] for x in ev})==len(ev) and all(x["text"].strip() for x in ev)
        if c["dataset"]=="proof":
            assert [backward(c["theory"],c["theory"]["question"],p) for p in (c["initial"],c["common"],ev)]==["Unknown","Unknown",c["answer"]]
        elif c["dataset"] in ("hotpot","iirc"):
            assert contains(c["key"]["text"],c["answer"]) and not contains(" ".join([c["question"]]+[x["source"]+" "+x["text"] for x in c["common"]]),c["answer"])
        else:
            assert c["comparison_id"]!=c["source_id"] and {c["comparison_label"],c["answer"]}=={"SUPPORTS","REFUTES"}
            assert all(c["common"][-1]["text"] in s for s in (c["key"]["text"],c["hidden_alternative"]))

def build():
    panel=list(proof())
    for fn in (hotpot,iirc,vitamin):
        options=list(fn())
        random.Random(42).shuffle(options)
        seen=set()
        picked=[]
        for c in options:
            if c["dataset"]=="vit" and c["source_id"] not in VIT_IDS: continue
            if c["cluster"] in seen or any(norm(c["question"])==norm(r["question"]) for r in picked): continue
            if c["dataset"]=="vit" and sum(r["answer"]==c["answer"] for r in picked)>=12: continue
            if c["source_id"] in EXCLUDE: continue
            seen.add(c["cluster"])
            picked.append(c)
            if len(picked)==24: break
        by_id={x["source_id"]:x for x in options}
        panel.extend(by_id[REPLACEMENTS.get(x["source_id"],x["source_id"])] for x in picked)
    for i,c in enumerate(panel):
        a=(1,2,3)
        c["order"]=list(a[i%3:]+a[:i%3])
    validate(panel)
    blob="".join(json.dumps(x,ensure_ascii=False)+"\n" for x in panel)
    if DATA.exists() and DATA.read_text()!=blob: raise ValueError("panel differs; create a new version")
    DATA.write_text(blob)

EXCLUDE={  # Source-level exclusions before observing any predictions.
    "q_11560","q_12111","q_11600","q_11535",  # time/identity not established by excerpt
    "5a765fe85542992d0ec060c5","5ae1f2d4554299234fd04358","5a7137dc5542994082a3e68a",
    "5a72dcb45542992359bc31af",  # malformed question/span, or ambiguous acquisition
    "5ae71d2d554299572ea546f7","5abbf519554299114383a0ad","5a87ab9b5542996e4f3088c2",
    "5ae3789b5542992e3233c412",  # answer already inferable from bridge
    "5ae527945542993aec5ec167","5abbb64455429931dba144b4",  # several works or ambiguous car
    "q_11131","q_11479","q_11785","q_11150","q_12012","q_11273","q_11556","q_11631","q_11576",
    # county seat != state; city != county; organization name != country; ambiguous date/event.
}

# Second offline read of the actual selected passages, not model-performance filtering.
REPLACEMENTS={
    "5a86ebac55429960ec39b6d6":"5ab84bf555429916710eb01f",  # company name minus Inc. already present
    "q_11573":"q_10859",  # avoiding relegation does not imply winning the league
    "q_11842":"q_10886",  # distributor is not necessarily announcer
    "q_11036":"q_10839",  # predecessor vs actual company
    "q_11091":"q_10866",  # dating a letter does not date an entire controversy
    "q_11776":"q_10881",  # more than one Maldivian airline
    "q_10944":"q_10907",  # predecessor vs immediate previous name
}

# Inspected before inference: decisive native text, opposite-label companion for the fragment.
VIT_IDS=set("""
5eb29889c9e77c0008d943c5_1 5eb29885c9e77c0008d926f9_4 5eb29887c9e77c0008d92f50_4
5eb2988ac9e77c0008d945f0_1 5ebbf32bc9e77c0009295497_4 5eb29884c9e77c0008d924bd_1
5eb29883c9e77c0008d92392_4 5eb9573cc9e77c0008fa1d18_1 5eafed7ec9e77c0009ce0c82_4
5eb29883c9e77c0008d923d1_4 5eb29889c9e77c0008d94379_1 5eb9573bc9e77c0008fa1981_4
5eb29888c9e77c0008d937b3_2 5eafed7ec9e77c0009ce0f4c_3 5eb29887c9e77c0008d92d3a_2
5eb29888c9e77c0008d93528_3 5ebbf32bc9e77c000929523d_2 5eb29888c9e77c0008d93301_3
5eb29887c9e77c0008d92d95_3 5eb9573cc9e77c0008fa1d40_2 5eafed81c9e77c0009ce1af8_2
5eb9573bc9e77c0008fa1860_3 5eb29889c9e77c0008d9406a_2 5ebbf32bc9e77c000929513b_2
""".split())

if __name__=="__main__":
    build()
