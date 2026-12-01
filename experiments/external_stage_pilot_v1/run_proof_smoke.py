"""One local, shared-GPU ProofWriter engineering run. Never load private references."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time

ROOT = Path(__file__).resolve().parent
GROUP = "54aed2e5ccd5"
GPU = "GPU-ba13e964-b241-3f12-577d-edc8da1ae9d2"
SYSTEM = ('Solve the problem using only the current evidence. Other replies are opinions, '
          'not official evidence. Use open-world reasoning. Return only a JSON object with '
          'answer (True, False or Unknown as a string) and reasoning (a concise explanation).')


def gpu():
    raw = subprocess.check_output(["nvidia-smi", "-i", "5", "--query-gpu=uuid,memory.free",
                                   "--format=csv,noheader,nounits"], text=True)
    uid, free = raw.strip().split(", ")
    if uid != GPU:
        raise RuntimeError("physical GPU 5 changed; refusing fallback")
    return int(free)


def inputs(stage, round_no, agent, rows):
    """The three agents share a round barrier; none sees same-round peer output."""
    t = stage["stage"]
    previous = [(t, round_no-1, agent)] if round_no else ([(t-1, 2, agent)] if t > 1 else [])
    peers = [(t, round_no-1, i) for i in range(1, 4) if i != agent] if round_no else []
    parents = [rows[k] for k in previous + peers]
    user = {"agent": agent, "stage": t, "round": round_no, "task": stage["task"],
            "question": stage["question"], "active_evidence": stage["active_evidence"],
            "visible_replies": [{"id": p["id"], "text": p["raw"]} for p in parents]}
    return [{"role": "system", "content": SYSTEM},
            {"role": "user", "content": json.dumps(user, ensure_ascii=False)}], [p["id"] for p in parents]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    src = (ROOT/"public_stages.jsonl").read_bytes()
    sha = hashlib.sha256(src).hexdigest()
    if sha != json.loads((ROOT/"manifest.json").read_text())["files"]["public_stages.jsonl"]:
        raise ValueError("public dataset fingerprint mismatch")
    stages = [s for l in src.splitlines() if (s := json.loads(l))["group_id"] == GROUP]
    assert [s["stage"] for s in stages] == [1, 2, 3]
    free = gpu()
    if free < 19800:
        raise RuntimeError(f"only {free} MiB free on shared GPU 5; aborting")
    os.environ.update(CUDA_VISIBLE_DEVICES=GPU, HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false")
    import torch
    import transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    assert torch.cuda.device_count() == 1
    args.output.mkdir(parents=True, exist_ok=False)
    config = json.loads((ROOT.parent/"cbm_drift_diagnostic_v3/config/experiment_gpu2_shared_r2_20261110.json").read_text())
    path = config["model"]["weights_path"]
    kw = dict(do_sample=True, temperature=0.7, top_p=0.9, top_k=20, max_new_tokens=1024)
    manifest = dict(group=GROUP, uuid=GPU, model_path=path, free_mib_before=free,
                    backend="transformers/sdpa", torch=torch.__version__, transformers=transformers.__version__,
                    public_sha256=sha, config=kw, thinking=False, expected=27, judge_calls=0)
    (args.output/"config.json").write_text(json.dumps(manifest, indent=2))
    tok = AutoTokenizer.from_pretrained(path, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(path, local_files_only=True, dtype=torch.bfloat16,
                                                 device_map={"": 0}, attn_implementation="sdpa").eval()
    rows = {}
    with (args.output/"messages.jsonl").open("x", buffering=1) as f, torch.inference_mode():
        for stage in stages:
            for r in range(3):
                for a in range(1, 4):
                    if gpu() < 1400:
                        raise RuntimeError("insufficient shared GPU headroom; stopping")
                    t = stage["stage"]
                    mid = f"T{t}-R{r}-A{a}"
                    msgs, parents = inputs(stage, r, a, rows)
                    ids = tok.apply_chat_template(msgs, tokenize=True, add_generation_prompt=True,
                                                  enable_thinking=False, return_tensors="pt", return_dict=True).to(model.device)
                    seed = 20261129 + 100*t + 10*r + a
                    torch.manual_seed(seed)
                    start = time.monotonic()
                    out = model.generate(**ids, **kw)[0, ids.input_ids.shape[1]:]
                    raw = tok.decode(out, skip_special_tokens=True)
                    try:
                        answer = json.loads(raw)["answer"]
                    except (KeyError, TypeError, ValueError):
                        answer = None
                    row = dict(id=mid, stage=t, round=r, agent=a, seed=seed, parents=parents, messages=msgs,
                               raw=raw, answer=answer, input_tokens=ids.input_ids.shape[1], output_tokens=len(out),
                               hit_limit=len(out)==1024, seconds=round(time.monotonic()-start, 3))
                    f.write(json.dumps(row)+"\n")
                    rows[t,r,a] = row
                    print(mid, answer, row["seconds"], flush=True)


if __name__ == "__main__":
    main()
