#!/usr/bin/env python3
"""Generate a concise council report from queue state and recent evidence."""

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_QUEUE = os.path.join(os.path.dirname(__file__), "..", "research-lab", "queue.json")
DEFAULT_REPORTS = os.path.join(os.path.dirname(__file__), "..", "reports")
DEFAULT_LOOP = os.path.join(DEFAULT_REPORTS, "research-lab")


def load_queue(path):
    with open(path, "r") as f:
        return json.load(f)


def main():
    parser = argparse.ArgumentParser(description="Generate a council report.")
    parser.add_argument("--queue", default=DEFAULT_QUEUE, help="Path to queue file")
    parser.add_argument("--item", default=None, help="Optional experiment id to validate for decision readiness")
    parser.add_argument("--reports-dir", default=DEFAULT_REPORTS, help="Directory for council reports")
    parser.add_argument("--loop-dir", default=DEFAULT_LOOP, help="Directory for loop evidence")
    args = parser.parse_args()

    queue = load_queue(args.queue)
    items = queue.get("items", [])

    if args.item:
        targets = [i for i in items if i.get("id") == args.item]
        if not targets:
            print(f"Item not found: {args.item}")
            sys.exit(1)
        if targets[0].get("status") != "active":
            print(f"Item {args.item} is in status '{targets[0].get('status')}', expected 'active'.")
            sys.exit(1)

    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00', 'Z')
    active = [i for i in items if i.get("status") == "active"]
    done = [i for i in items if i.get("status") in {"done", "archived"}]
    review = [i for i in active if int(i.get("iterations", 0)) >= 8 or i.get("decision", "pending") == "pending"]

    loop_reports = []
    if os.path.exists(args.loop_dir):
        loop_reports = sorted([p.name for p in Path(args.loop_dir).glob("*.md")])[-6:]

    Path(args.reports_dir).mkdir(parents=True, exist_ok=True)
    out = Path(args.reports_dir) / f"research-lab-council-{now.replace(':','').replace('-','')}.md"
    lines = [
        "# Research Lab Council Report",
        "",
        f"Generated: {now}",
        "",
        "## Active experiments",
    ]
    for item in active:
        lines += [
            f"- **{item['title']}** ({item['id']})",
            f"  - Surface: {item['surface']}",
            f"  - Hypothesis: {item['hypothesis']}",
            f"  - Eval: {item['eval']}",
            f"  - Iterations: {item.get('iterations', 0)}",
            f"  - Next: {item.get('nextAction', '')}",
        ]
    lines += ["", "## Decisions needing review"]
    lines += [f"- {i['id']} — {i['title']} (iterations={i.get('iterations',0)}, decision={i.get('decision','pending')})" for i in review[:10]] or ["- none"]
    lines += ["", "## Completed / archived"]
    lines += [f"- {i['id']} — {i['title']} ({i['status']}, decision={i.get('decision','pending')})" for i in done[:10]] or ["- none"]
    lines += ["", "## Recent evidence files"]
    lines += [f"- {name}" for name in loop_reports] or ["- none"]
    lines += [
        "",
        "## Recommended next actions",
        "1. Keep experiments bounded to one surface each.",
        "2. Promote only durable wins into default workflows.",
        "3. Discard noisy experiments quickly and refresh the queue.",
    ]
    out.write_text("\n".join(lines) + "\n")
    print(out)


if __name__ == "__main__":
    main()
