"""Add minute checks to the already running legacy supervisor without restarting MAD."""
import fcntl
import json
import time
from datetime import datetime
from zoneinfo import ZoneInfo

import gpu4_chain as chain


def watch():
    root=chain.RESULTS
    offset=records=0
    marker=root/"soak_claimed.json"
    with (root/"minute_watch.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX | fcntl.LOCK_NB)
        while True:
            started=time.monotonic()
            # Ignore a trailing partial append; consume it on the next tick.
            events=[json.loads(s) for s in (root/"chain_events.jsonl").read_bytes().split(b"\n")[:-1]]
            states=[e["state"] for e in events]
            output=root/"outputs.jsonl"
            if output.exists():
                with output.open("rb") as f:
                    f.seek(offset)
                    while chunk:=f.read(1024*1024):
                        records+=chunk.count(b"\n")
                    offset=f.tell()
            status=dict(time=datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(),records=records,
                        phase=states[-1] if states else "starting",verified="mad_complete_verified" in states)
            with (root/"minute_watch.jsonl").open("a") as f:
                f.write(json.dumps(status)+"\n")
            if marker.exists() or "chain_stopped" in states:
                return
            # Normally the old supervisor reacts immediately on child exit. Only help if it
            # explicitly went to sleep waiting for the GPU after successful full replay.
            if status["verified"] and status["phase"]=="waiting_for_gpu4" and chain.available():
                chain.start_soak_once(marker)
                return
            with (root/"gpu4_chain.lock").open("a") as owner:
                try:
                    fcntl.flock(owner,fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    pass
                else:
                    raise RuntimeError("MAD supervisor exited without a verified handoff")
            time.sleep(max(0,chain.CHECK_SECONDS-(time.monotonic()-started)))


if __name__=="__main__":
    watch()
