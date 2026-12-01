"""Exercise the handoff without running either GPU workload."""
import json

import pytest

import gpu4_chain as chain


@pytest.mark.parametrize("failure",[None,"run","report","duplicates"])
def test_only_verified_mad_can_start_soak_once(tmp_path,monkeypatch,failure):
    out=tmp_path/"results"
    out.mkdir()
    monkeypatch.setattr(chain,"HERE",tmp_path)
    monkeypatch.setattr(chain,"RESULTS",out)
    (tmp_path/"manifest.json").write_text(json.dumps(dict(datasets={"test":1},new_prefix_requests=1,
                                                          natural_t3=1,paired_t3_max=1)))
    (out/"statistics.json").write_text(json.dumps(dict(counts={"test":{}},skipped=["skip"])))
    (out/"outputs.jsonl").write_text('{"id":"x"}\n'+json.dumps(dict(id="x" if failure=="duplicates" else "y"))+"\n")
    calls=[]
    def fake(cmd,label):
        calls.append(label)
        return int(label=="mad_"+str(failure))
    monkeypatch.setattr(chain,"monitored",fake)
    monkeypatch.setattr(chain,"available",lambda:True)
    clock=iter([0,43200])
    monkeypatch.setattr(chain.time,"monotonic",lambda:next(clock))
    if failure:
        with pytest.raises(RuntimeError):
            chain.main()
        assert "soak" not in calls and not (out/"soak_claimed.json").exists()
    else:
        chain.main()
        assert calls==["mad_run","mad_report","soak"]
        with pytest.raises(RuntimeError,match="claimed"):
            chain.main()
