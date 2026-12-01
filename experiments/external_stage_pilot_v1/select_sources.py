"""Extract only the twelve selected dev records from local sources; no inference."""
import argparse
import json
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent
HOT = ["5ab84bf555429916710eb01f", "5ab2d3df554299194fa9352c", "5abbf698554299114383a0b5"]
PW = {"RelNoneg-OWA-D2-811": "Q5", "RelNoneg-OWA-D2-1874": "Q6", "AttNoneg-OWA-D2-82": "Q8"}
IQ = {"q_10839", "q_10842", "q_10847"}
VC = ["5ea2d97bc9e77c0009cda36d", "5ebe6f31c9e77c0008408e5a", "5ebe6f2ec9e77c0008407bae"]


def select(scratch: Path, parquet: Path) -> list:
    def read(name):
        return json.loads((scratch / f"mad_stage_{name}.json").read_text())

    rows = []
    for batch in pq.ParquetFile(parquet).iter_batches(batch_size=256):
        rows.extend(("hotpot", r["id"], r) for r in batch.to_pylist() if r["id"] in HOT)
        if len(rows) == 3:
            break
    for r in read("proof"):
        if r["id"] in PW:
            q = PW[r["id"]]
            rows.append(("proof", r["id"] + "/" + q, {**{k: r[k] for k in ("id", "triples", "rules")},
                                                      "qid": q, "query": r["questions"][q]}))
    for r in read("iirc"):
        for q in r["questions"]:
            if q["qid"] in IQ:
                rows.append(("iirc", q["qid"], {**{k: r[k] for k in ("pid", "title", "text")}, "query": q}))
    edits = {str(d["torevid"]): d for d in read("diff")}
    for cid in VC:
        pair = sorted((r for r in read("vit") if r["unique_id"] in (cid+"_1", cid+"_2")),
                      key=lambda r: r["unique_id"])
        edit = edits[pair[0]["wiki_revision_id"]]
        rows.append(("vit", cid, {"pair": pair, "edit": edit}))
    if len(rows) != 12 or len(set(i for _, i, _ in rows)) != 12:
        raise ValueError("incomplete selection")
    return [dict(dataset=d, source_id=i, record=r) for d, i, r in sorted(rows)]


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("scratch", type=Path)
    p.add_argument("hotpot_validation_parquet", type=Path)
    a = p.parse_args()
    data = select(a.scratch, a.hotpot_validation_parquet)
    (ROOT / "source_records.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in data))
