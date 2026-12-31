"""Verify a local copy of the Tsukimi archive without running the logged commands."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LM = ROOT / "LM"


def require(condition, description):
    if not condition:
        raise SystemExit(f"Verification failed for {description}")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def verify():
    manifest = {}
    for line in (LM / "project.sha256").read_text(encoding="utf-8").splitlines():
        expected, name = line.split("  ", 1)
        path = ROOT / name
        require(ROOT in path.resolve().parents and name not in manifest, name)
        require(path.is_file() and digest(path) == expected, name)
        manifest[name] = expected

    run = json.loads((LM / "run.json").read_bytes())
    events = [json.loads(line) for line in (LM / "trajectory.jsonl").read_bytes().splitlines()]
    require(len(events) == run["events"] == len({e["id"] for e in events}), "event IDs")
    require(Counter(e["type"] for e in events) == run["event_counts"], "event totals")
    require(sum(e.get("exit_code", 0) != 0 for e in events) == run["unsuccessful_commands"],
            "command results")
    for flag, field in [("environment_filtered", "filtered_outputs"),
                        ("output_truncated", "truncated_outputs")]:
        require(sum(bool(e.get(flag)) for e in events) == run[field], field)

    threads = {t["actor"]: t for t in run["threads"]}
    targets = {t["thread_id"] for t in threads.values()}
    counts = Counter()
    images = Counter()
    turns = defaultdict(set)
    snapshots = set()
    last = ""
    for e in events:
        actor = e["actor"]
        counts[actor] += 1
        require(actor in threads and counts[actor] == e["sequence"], e["id"])
        require(last <= e["completed"] and e["started"] <= e["completed"], e["id"])
        last = e["completed"]
        turns[actor].add(e["turn_id"])
        if e["type"] == "SubAgentActivity":
            require(e["agent_thread_id"] in targets, e["id"])
        if e["type"] == "ImageView":
            name = e["snapshot"]
            require(name not in snapshots and manifest.get(name) == e["sha256"], name)
            images[actor] += 1
            snapshots.add(name)
        if e.get("output_truncated"):
            require(e["inventory"] in manifest, e["id"])
    for actor, thread in threads.items():
        require(counts[actor] == thread["events"] and images[actor] == thread["images"], actor)
        require(turns[actor] == {t["turn_id"] for t in thread["turns"]}, actor)
    require(snapshots == {p for p in manifest if p.startswith("LM/images/")}, "snapshot list")
    glb = json.loads((ROOT / "核对/GLB.json").read_bytes())
    require(glb["ok"] and manifest[glb["file"]] == glb["sha256"], "GLB")
    print(f"Verified {len(manifest)} files, {len(events)} events, "
          f"{len(threads)} threads, and {len(snapshots)} snapshots.")


if __name__ == "__main__":
    verify()
