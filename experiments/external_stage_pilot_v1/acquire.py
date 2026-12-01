"""Fetch bounded public dev prefixes into a local scratch directory (no model calls)."""
import argparse
import json
import struct
import tarfile
import io
import zlib
from pathlib import Path

import requests

PROOF = "https://aristo-data-public.s3.amazonaws.com/proofwriter/proofwriter-dataset-V2020.12.3.zip"
IIRC = "https://iirc-dataset.s3.us-west-2.amazonaws.com/iirc_train_dev.tgz"
VIT = "https://talschuster.github.io/static/vitaminc.zip"


def ranged(url, interval):
    """Reject full-archive downloads or mismatched cached responses."""
    with requests.get(url + "?slice=" + interval, headers={"Range": "bytes=" + interval},
                      stream=True, timeout=45) as r:
        if r.status_code != 206:
            raise ValueError(f"expected HTTP 206, got {r.status_code}")
        start, end = interval.split("-")
        first, last = map(int, r.headers["Content-Range"].split(" ")[1].split("/")[0].split("-"))
        if start and first != int(start) or start and end and last != int(end):
            raise ValueError("incorrect range")
        return r.content


def zip_sample(url, suffix, limit=262144):
    tail = ranged(url, "-65536")
    header = struct.unpack_from("<4s4H2LH", tail, tail.rindex(b"PK\x05\x06"))
    size, offset = header[-3:-1]
    directory = ranged(url, f"{offset}-{offset+size-1}")
    i = 0
    names = []
    while i < len(directory):
        h = struct.unpack_from("<4s6H3L5H2L", directory, i)
        n, e, c = h[10:13]
        name = directory[i+46:i+46+n].decode()
        names.append(name)
        i += 46+n+e+c
        if name.endswith(suffix):
            off = h[-1]
            data = ranged(url, f"{off}-{off+limit-1}")
            n, e = struct.unpack_from("<HH", data, 26)
            chunk = zlib.decompressobj(-15).decompress(data[30+n+e:30+n+e+h[8]])
            return [json.loads(line) for line in chunk.splitlines()[:-1] if line.strip()]
    raise ValueError(names)


def iirc_sample():
    buf = zlib.decompressobj(31).decompress(ranged(IIRC, "0-262143"))
    with tarfile.open(fileobj=io.BytesIO(buf), mode="r:") as tar:
        for member in tar:
            if member.name.endswith("/dev.json"):
                txt = buf[member.offset_data:member.offset_data+member.size].decode(errors="ignore").lstrip()[1:]
                result = []
                while len(result) < 15:
                    try:
                        obj, stop = json.JSONDecoder().raw_decode(txt.lstrip(", \t\r\n"))
                    except ValueError:
                        break
                    result.append(obj)
                    txt = txt.lstrip(", \t\r\n")[stop:]
                return result
    raise ValueError("dev.json missing")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", choices=["proof", "iirc", "vit", "diff"])
    p.add_argument("output", type=Path)
    a = p.parse_args()
    if a.source == "diff":
        rows = []
        for rid in [322052316, 783390990, 880941408]:
            r = requests.get("https://en.wikipedia.org/w/api.php", params={
                "action": "compare", "fromrev": rid, "torelative": "prev", "format": "json"
            }, headers={"User-Agent": "ResearchPilot/0.1 (offline evidence audit)"}, timeout=20)
            r.raise_for_status()
            d = r.json()["compare"]
            rows.append({k: d[k] for k in ("fromrevid", "torevid", "fromtitle", "*")})
    else:
        rows = (zip_sample(PROOF, "OWA/depth-2/meta-dev.jsonl") if a.source == "proof"
                else iirc_sample() if a.source == "iirc" else zip_sample(VIT, "dev.jsonl"))
    a.output.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
    print(a.source, len(rows))
