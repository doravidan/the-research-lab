#!/usr/bin/env python3
"""Add a new research item to the queue."""

import argparse
import json
import os
from datetime import datetime, timezone

DEFAULT_QUEUE = os.path.join(os.path.dirname(__file__), "..", "research-lab", "queue.json")


def load_queue(path):
    if not os.path.exists(path):
        return {"updatedAt": datetime.now(timezone.utc).isoformat(), "items": []}
    with open(path, "r") as f:
        return json.load(f)


def save_queue(path, queue):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w") as f:
        json.dump(queue, f, indent=2)
        f.write("\n")


def next_id(queue):
    existing = [str(item.get("id", "")) for item in queue.get("items", [])]
    n = 1
    while f"exp-{n:03d}" in existing:
        n += 1
    return f"exp-{n:03d}"


def main():
    parser = argparse.ArgumentParser(description="Add a research item to the queue.")
    parser.add_argument("--title", required=True, help="Experiment title")
    parser.add_argument("--surface", required=True, help="Primary surface under test")
    parser.add_argument("--hypothesis", required=True, help="Hypothesis statement")
    parser.add_argument("--eval", required=True, help="Evaluation rule or rubric")
    parser.add_argument("--next-action", default="Run first bounded iteration and review evidence.", help="Next action")
    parser.add_argument("--queue", default=DEFAULT_QUEUE, help="Path to queue file")
    args = parser.parse_args()

    queue = load_queue(args.queue)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')
    item_id = next_id(queue)

    item = {
        "id": item_id,
        "title": args.title,
        "status": "active",
        "surface": args.surface,
        "hypothesis": args.hypothesis,
        "eval": args.eval,
        "nextAction": args.next_action,
        "iterations": 0,
        "lastUpdated": now,
        "decision": "pending"
    }

    queue.setdefault("items", []).append(item)
    queue["updatedAt"] = now
    save_queue(args.queue, queue)
    print(item_id)


if __name__ == "__main__":
    main()
