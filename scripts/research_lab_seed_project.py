#!/usr/bin/env python3
import argparse, json, os
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(__file__))
DEFAULT_QUEUE = os.path.join(ROOT, 'research-lab', 'queue.json')
DEFAULT_PROJECT = os.path.join(ROOT, 'research-lab', 'projects', 'autoresearch.json')

def load_json(path, default=None):
    if not os.path.exists(path):
        return default if default is not None else {}
    with open(path, 'r') as f:
        return json.load(f)

def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w') as f:
        json.dump(data, f, indent=2)
        f.write('\n')

def next_id(items):
    used = {str(i.get('id','')) for i in items}
    n = 1
    while f'exp-{n:03d}' in used:
        n += 1
    return f'exp-{n:03d}'

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--project', default=DEFAULT_PROJECT)
    ap.add_argument('--queue', default=DEFAULT_QUEUE)
    args = ap.parse_args()

    project = load_json(args.project, {})
    queue = load_json(args.queue, {'updatedAt': None, 'items': []})
    now = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z')
    titles = {i.get('title') for i in queue['items']}
    added = 0
    for seed in project.get('seedHypotheses', []):
        if seed['title'] in titles:
            continue
        queue['items'].append({
            'id': next_id(queue['items']),
            'title': seed['title'],
            'status': 'active',
            'surface': seed['surface'],
            'hypothesis': seed['hypothesis'],
            'eval': seed['eval'],
            'nextAction': seed['nextAction'],
            'iterations': 0,
            'lastUpdated': now,
            'decision': 'pending',
            'project': project.get('id', 'autoresearch')
        })
        added += 1
    queue['updatedAt'] = now
    save_json(args.queue, queue)
    print(f'added {added} items from {project.get("name", "project")}')

if __name__ == '__main__':
    main()
