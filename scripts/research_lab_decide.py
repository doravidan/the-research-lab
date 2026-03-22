#!/usr/bin/env python3
"""Resolve a research item with keep/discard/archive."""

import argparse
import json
import os
import sys
from datetime import datetime, timezone

DEFAULT_QUEUE = os.path.join(os.path.dirname(__file__), "..", "research-lab", "queue.json")


def load_queue(path):
    with open(path, "r") as f:
        return json.load(f)


def save_queue(path, queue):
    with open(path, "w") as f:
        json.dump(queue, f, indent=2)
        f.write("\n")


def main():
    parser = argparse.ArgumentParser(description="Resolve a research item.")
    parser.add_argument("--id", required=True, help="Experiment id")
    parser.add_argument("--decision", required=True, choices=["keep", "discard", "archive"], help="Decision")
    parser.add_argument("--note", default="", help="Optional note / next action")
    parser.add_argument("--queue", default=DEFAULT_QUEUE, help="Path to queue file")
    args = parser.parse_args()

    if not os.path.exists(args.queue):
        print(f"Queue not found: {args.queue}")
        sys.exit(1)

    queue = load_queue(args.queue)
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')

    for item in queue["items"]:
        if item["id"] == args.id:
            item["decision"] = args.decision
            item["status"] = "done" if args.decision in {"keep", "discard"} else "archived"
            item["lastUpdated"] = now
            if args.note:
                item["nextAction"] = args.note
            queue["updatedAt"] = now
            save_queue(args.queue, queue)
            print(f"{args.id} {args.decision}")
            return

    print(f"Item not found: {args.id}")
    sys.exit(1)
