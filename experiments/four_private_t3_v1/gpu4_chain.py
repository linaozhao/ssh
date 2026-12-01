"""Run the frozen MAD pilot; only after replay verification, run the 12h GSM8K soak once."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from datetime import datetime
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
TEST = Path("/data/zla/test/run.sh")
UUID = "GPU-36dfefdc-f06d-c469-3aa2-c4cb1404b8ee"
CHECK_SECONDS = 60
SOAK_SECONDS = 12 * 3600


def event(state, **detail):
    row = dict(time=datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(), state=state, **detail)
    with (RESULTS / "chain_events.jsonl").open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(row, flush=True)


def monitored(cmd, label):
    with (RESULTS / (label + ".log")).open("a") as f:
        proc = subprocess.Popen(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=HERE)
        event(label + "_started", pid=proc.pid)
        while True:
            try:
                return proc.wait(timeout=CHECK_SECONDS)
            except subprocess.TimeoutExpired:
                log = RESULTS / "outputs.jsonl"
                with log.open() if log.exists() else open(os.devnull) as records:
                    event(label + "_minute_check", pid=proc.pid, records=sum(1 for _ in records))


def available():
    gpu = subprocess.check_output(["nvidia-smi", "-i", "4", "--query-gpu=uuid,memory.free",
                                   "--format=csv,noheader,nounits"], text=True).strip().split(", ")
    if gpu[0] != UUID:
        raise RuntimeError("physical GPU4 identity mismatch")
    procs = subprocess.check_output(["nvidia-smi", "-i", UUID, "--query-compute-apps=pid",
                                     "--format=csv,noheader"], text=True).strip()
    return not procs and int(gpu[1]) >= 19500


def soak_command():
    # run.py requires a genuinely single-device runtime, not a simulated Slurm allocation.
    cmd = ["/home/share/anaconda/bin/bwrap", "--ro-bind", "/", "/", "--dev", "/dev", "--proc", "/proc",
           "--tmpfs", "/tmp", "--tmpfs", "/dev/shm"]
    for dev in ("nvidiactl", "nvidia-uvm", "nvidia-uvm-tools", "nvidia4"):
        path = "/dev/" + dev
        cmd.extend(["--dev-bind", path, path])
    for key, value in {"SOAK_SECONDS": str(SOAK_SECONDS), "SOAK_SHARED_GPU": "0",
                       "XDG_CACHE_HOME": "/tmp/xdg", "VLLM_CACHE_ROOT": "/tmp/cache",
                       "VLLM_CONFIG_ROOT": "/tmp/config", "TRITON_CACHE_DIR": "/tmp/triton"}.items():
        cmd.extend(["--setenv", key, value])
    return cmd + ["--unsetenv", "CUDA_VISIBLE_DEVICES", "--chdir", "/data/zla", "--", "/bin/bash", "-ec",
                  '[[ "$(nvidia-smi --query-gpu=uuid --format=csv,noheader)" == "$1" ]]; exec bash "$2"',
                  "soak", UUID, str(TEST)]


def start_soak_once(marker):
    try:
        f=marker.open("x")
    except FileExistsError:
        return False
    with f:
        json.dump(dict(gpu=UUID, max_seconds=SOAK_SECONDS), f)
    start=time.monotonic()
    rc=monitored(soak_command(),"soak")
    elapsed=time.monotonic()-start
    if rc not in (0,124) or elapsed < SOAK_SECONDS-5:
        raise RuntimeError(f"soak failed or stopped early: rc={rc}, seconds={elapsed:.1f}")
    event("soak_finished", rc=rc, elapsed_seconds=round(elapsed))
    return True


def main():
    RESULTS.mkdir(exist_ok=True)
    with (RESULTS / "gpu4_chain.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        marker = RESULTS / "soak_claimed.json"
        if marker.exists():
            raise RuntimeError("follow-up already claimed; refusing duplicate run")
        for mode in ("run", "report"):
            rc = monitored([sys.executable, "-u", str(HERE / "run.py"), mode], "mad_" + mode)
            if rc:
                raise RuntimeError(f"MAD {mode} exited {rc}; soak not started")
        stats = json.loads((RESULTS / "statistics.json").read_text())
        manifest = json.loads((HERE / "manifest.json").read_text())
        with (RESULTS / "outputs.jsonl").open() as f:
            ids = [json.loads(line)["id"] for line in f]
        skips = stats["skipped"]
        expected = sum(manifest[k] for k in ("new_prefix_requests","natural_t3","paired_t3_max"))
        if (len(ids)+len(skips)!=expected or len(set(ids+skips))!=expected
                or set(stats["counts"])!=set(manifest["datasets"])):
            raise RuntimeError("incomplete or duplicated MAD coverage")
        event("mad_complete_verified", generated=len(ids), ineligible=len(skips))
        while not available():
            event("waiting_for_gpu4", retry_seconds=CHECK_SECONDS)
            time.sleep(CHECK_SECONDS)
        start_soak_once(marker)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        event("chain_stopped", error=str(exc))
        raise
