"""CPU-only protocol acceptance tests: no weights, model requests or real results."""
import json
from collections import Counter

import pytest

import run as exp

@pytest.fixture(scope="module")
def panel():
    cases=exp.old.read(exp.DATA)
    exp.validate(cases)
    return cases

def test_roles_and_prefix(panel):
    assert sum("legacy_group" in c for c in panel)==8
    for ds in exp.frozen(panel)["datasets"]:
        subset=[c for c in panel if c["dataset"]==ds]
        for pos in range(3):
            assert Counter(c["order"][pos] for c in subset)=={1:8,2:8,3:8}

def test_answer_formats_and_quotes(panel):
    assert exp.equivalent("1,462","1462") and not exp.equivalent("-42","42")
    for c in panel:
        assert exp.parsed(json.dumps(dict(answer=c["answer"])),c,{})[0]["answer"]==c["answer"]
    for ds,value in (("hotpot","Carrefour"),("iirc","Geneva"),("proof","True"),("vit","SUPPORTS")):
        c=next(x for x in panel if x["dataset"]==ds)
        q={k:c["key"][k] for k in ("eid","text")}
        raw=json.dumps(dict(answer=value,quotes=[q]))
        pub,bad=exp.parsed(raw,c,{})
        assert pub==dict(answer=value,quotes=[]) and bad==[q]
        assert exp.parsed(raw,c,{q["eid"]:c["key"]})[0]["quotes"]==[q]
    assert exp.parsed("not JSON",c,{})[0]["answer"] is None

def test_entire_panel(tmp_path,panel):
    legacy={x["id"]:x for x in exp.old.read(exp.old.OLD/"outputs.jsonl")}
    log=tmp_path/"synthetic.jsonl"
    def fixture(msgs,seed):
        body=json.loads(msgs[1]["content"])
        return json.dumps(dict(answer="Unknown",reasoning="fixture",quotes=body["your_evidence"]))
    rows,skips=exp.run(panel,legacy,log,"fixture",fixture)
    assert not skips and len(rows)==96*51
    assert sum(1 for _ in log.open())==4752
    for c in panel:
        for k in (1,2):
            for a in c["order"][k:]:
                get=lambda r,arm="natural":rows[exp.mid(c,3,r,a,k,arm)]
                assert get(0)["personal_reference"]=="Unknown"
                assert get(1)["personal_reference"]==get(2)["personal_reference"]==c["answer"]
                left,right=get(1,"conclusion"),get(1,"quotation")
                assert left["personal_reference"]=="Unknown" and right["personal_reference"]==c["answer"]
                assert left["seed"]==right["seed"] and left["parents"]==right["parents"]
                x,y=(json.loads(v["messages"][1]["content"]) for v in (left,right))
                d=next(p for p in y["peer_replies"] if p["agent"]==c["order"][0])
                assert d["quotes"]==[c["key"]]
                d["quotes"]=[]
                assert x==y
    for d in exp.summarize(panel,rows,skips)["counts"].values():
        assert d["K1.R1.receivers"]==d["K1.R1.received"]==48
    assert len(exp.run(panel,legacy,log,"fixture")[0])==len(rows)
    with pytest.raises(ValueError,match="fingerprint"):
        exp.run(panel,legacy,log,"wrong")
