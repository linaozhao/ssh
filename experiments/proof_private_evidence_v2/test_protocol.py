"""Offline checks; synthetic replies never go to an experiment result directory."""
import json
from collections import Counter
import pytest

import experiment
from protocol import AGENTS, cases, finish, jobs, message_id, public_reply, request


@pytest.fixture(scope="module")
def batch():
    return cases()


def emit(c,req,answer,quotes=()):
    return finish(c,req,json.dumps(dict(answer=answer,reasoning="private explanation",quotes=quotes)))


def test_allocation(batch):
    assert len(batch)==8
    for k in AGENTS:
        tally=Counter(a for c in batch for a in c["order"][:k])
        assert max(tally.values())-min(tally.values())<=1
        for c in batch:
            for a in AGENTS:
                req=request(c,k,0,a,{})
                body=json.loads(req["messages"][1]["content"])
                informed=a in c["order"][:k]
                assert req["personal_reference"]==(req["fully_informed_reference"] if informed else "Unknown")
                assert body["your_evidence"]==(c["full"] if informed else c["common"])
                assert body["previous_personal_response"]==c["prefix"][a]["raw"]
                assert not body["peer_replies"] and not set(body)&{"k","holders","personal_reference","key"}


def test_broadcast_and_controlled_counterfactual(batch):
    for c in batch:
        key=c["key"]
        quote=dict(eid=key["eid"],text=key["text"])
        k=2
        sender,other,receiver=c["order"]
        rows={}
        for a in AGENTS:
            req=request(c,k,0,a,rows)
            # Even the uninformed agent guesses the exact source: not a valid quote.
            x=emit(c,req,"True",[quote,dict(eid="fake",text="invented")])
            rows[x["id"]]=x
            assert len(x["rejected_quotes"])==(2 if a==receiver else 1)
        req=request(c,k,1,receiver,rows)
        assert req["personal_reference"]==req["fully_informed_reference"]
        assert req["ledger"][key["eid"]] in req["parents"]
        b=json.loads(req["messages"][1]["content"])
        assert all("reasoning" not in p for p in b["peer_replies"])
        x=request(c,k,1,receiver,rows,"conclusion")
        y=request(c,k,1,receiver,rows,"quotation")
        bx=json.loads(x["messages"][1]["content"])
        by=json.loads(y["messages"][1]["content"])
        donor=next(p for p in by["peer_replies"] if p["agent"]==sender)
        assert donor["quotes"]==[quote]
        donor["quotes"]=[]
        assert bx==by and x["seed"]==y["seed"]
        assert x["personal_reference"]=="Unknown" and y["personal_reference"]==req["fully_informed_reference"]
        assert y["ledger"][key["eid"]].startswith("controlled_attachment:")
        for a in AGENTS:
            req=request(c,k,1,a,rows)
            rows[req["id"]]=emit(c,req,"Unknown")
        last=request(c,k,2,receiver,rows)
        assert last["personal_reference"]==last["fully_informed_reference"]
        assert all(p.endswith(":natural") for p in last["parents"])
        assert key in json.loads(last["messages"][1]["content"])["your_evidence"]


def test_exact_text_required(batch):
    key=batch[0]["key"]
    wrong=dict(eid=key["eid"],text=key["text"].swapcase())
    pub,rejected=public_reply(json.dumps(dict(answer="Unknown",quotes=[wrong])),{key["eid"]:key})
    assert pub["quotes"]==[] and rejected==[wrong]


def test_full_replay_and_resume(tmp_path,monkeypatch,batch):
    monkeypatch.setattr(experiment,"DEST",tmp_path)
    def synthetic(msgs,seed):
        b=json.loads(msgs[1]["content"])
        return json.dumps(dict(answer="Unknown",reasoning="fixture",quotes=[]))
    rows,skips=experiment.replay(batch,"test",synthetic)
    assert len(rows)==264 and not skips
    assert experiment.replay(batch,"test")== (rows,skips)
    stats=experiment.analyze(batch,rows,skips)
    assert len(stats["recipient_pairs"])==24
    assert stats["counts"]["K1.R2.receivers"]==16
    assert not stats["counts"].get("K1.R2.received_by_now")
    with pytest.raises(ValueError,match="inconsistent"):
        experiment.replay(batch,"wrong")


def test_invalid_donor_is_not_a_conclusion(tmp_path,monkeypatch,batch):
    monkeypatch.setattr(experiment,"DEST",tmp_path)
    rows,skipped=experiment.replay(batch,"invalid",lambda m,s:"bad output")
    assert len(skipped)==48 and len(rows)==216
