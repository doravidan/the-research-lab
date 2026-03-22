#!/usr/bin/env python3
"""Advance one active experiment and emit a simple evidence report."""

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_QUEUE = os.path.join(os.path.dirname(__file__), "..", "research-lab", "queue.json")
DEFAULT_REPORTS = os.path.join(os.path.dirname(__file__), "..", "reports", "research-lab")


def load_queue(path):
    with open(path, "r") as f:
        return json.load(f)


def save_queue(path, queue):
    with open(path, "w") as f:
        json.dump(queue, f, indent=2)
        f.write("\n")


def pick_next(queue):
    active = [item for item in queue.get("items", []) if item.get("status") == "active"]
    if not active:
        return None
    active.sort(key=lambda x: (int(x.get("iterations", 0)), str(x.get("lastUpdated", ""))))
    return active[0]


def main():
    parser = argparse.ArgumentParser(description="Run one research loop iteration.")
    parser.add_argument("--queue", default=DEFAULT_QUEUE, help="Path to queue file")
    parser.add_argument("--reports-dir", default=DEFAULT_REPORTS, help="Directory for evidence reports")
    args = parser.parse_args()

    queue = load_queue(args.queue)
    item = pick_next(queue)
    if item is None:
        print("No active items.")
        return

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')
    item["decision"] = item.get("decision", "pending")
    item["iterations"] = int(item.get("iterations", 0)) + 1
    item["lastUpdated"] = now
    if item["iterations"] >= 8:
        item["nextAction"] = f"Forced review: iteration {item['iterations']} hit the cap. Decide keep/discard/archive before more runs."
    else:
        item["nextAction"] = f"Review iteration {item['iterations']} evidence and decide keep/discard or next bounded change."

    queue["updatedAt"] = now
    save_queue(args.queue, queue)

    Path(args.reports_dir).mkdir(parents=True, exist_ok=True)
    report_path = Path(args.reports_dir) / f"loop-{item['id']}-{now.replace(':','').replace('-','')}.md"
    report_path.write_text(
        f"# Research Lab Loop\n\n"
        f"Time: {now}\n\n"
        f"## Active experiment\n"
        f"- ID: {item['id']}\n"
        f"- Title: {item['title']}\n"
        f"- Surface: {item['surface']}\n"
        f"- Hypothesis: {item['hypothesis']}\n"
        f"- Eval: {item['eval']}\n"
        f"- Iteration: {item['iterations']}\n"
        f"- Next action: {item['nextAction']}\n"
    )
    print(report_path)


if __name__ == "__main__":
    main()
