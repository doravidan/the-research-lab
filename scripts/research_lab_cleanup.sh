#!/usr/bin/env bash
set -euo pipefail

# Archive completed/graduated/archived items from the queue.
# Usage: bash scripts/research_lab_cleanup.sh [queue_file]

QUEUE="${1:-research-lab/queue.json}"
QUEUE_DIR="$(cd "$(dirname "$QUEUE")" && pwd)"
ARCHIVE_DIR="$QUEUE_DIR/archive"

if [ ! -f "$QUEUE" ]; then
    echo "Queue not found: $QUEUE"
    exit 1
fi

mkdir -p "$ARCHIVE_DIR"

TIMESTAMP=$(date -u +"%Y%m%dT%H%M%SZ")
ARCHIVE_FILE="$ARCHIVE_DIR/archive-$TIMESTAMP.json"

# Extract archived/done items and save them
QUEUE_PATH="$QUEUE" ARCHIVE_PATH="$ARCHIVE_FILE" TIMESTAMP_VALUE="$TIMESTAMP" python3 - <<'PY'
import json, os, sys
queue_path = os.environ['QUEUE_PATH']
archive_path = os.environ['ARCHIVE_PATH']
timestamp = os.environ['TIMESTAMP_VALUE']
with open(queue_path, 'r') as f:
    queue = json.load(f)

done_statuses = {'done', 'archived', 'graduated'}
done_items = [i for i in queue['items'] if i['status'] in done_statuses]
active_items = [i for i in queue['items'] if i['status'] not in done_statuses]

if not done_items:
    print('No items to archive.')
    sys.exit(0)

archive = {'archived_at': timestamp, 'items': done_items}
with open(archive_path, 'w') as f:
    json.dump(archive, f, indent=2)
    f.write('\n')

queue['items'] = active_items
with open(queue_path, 'w') as f:
    json.dump(queue, f, indent=2)
    f.write('\n')

print(f'Archived {len(done_items)} item(s) to {archive_path}')
print(f'Queue now has {len(active_items)} active item(s).')
PY
