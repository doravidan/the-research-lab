from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import json, os, subprocess
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
QUEUE = ROOT / 'research-lab' / 'queue.json'
REPORTS = ROOT / 'reports'
LOOP_DIR = REPORTS / 'research-lab'

app = FastAPI(title='The Research Lab')
app.mount('/ui', StaticFiles(directory=str(ROOT / 'web')), name='ui')

class AddBody(BaseModel):
    title: str
    surface: str
    hypothesis: str
    eval: str
    nextAction: str = 'Run first bounded iteration and review evidence.'

class DecideBody(BaseModel):
    id: str
    decision: str
    note: str = ''

def snapshot():
    queue = json.loads(QUEUE.read_text()) if QUEUE.exists() else {'updatedAt': None, 'items': []}
    items = queue.get('items', [])
    latest_council = None
    if REPORTS.exists():
        candidates = sorted([p.name for p in REPORTS.glob('research-lab-council-*.md')])
        latest_council = candidates[-1] if candidates else None
    latest_loop = sorted([p.name for p in LOOP_DIR.glob('*.md')])[-8:] if LOOP_DIR.exists() else []
    return {
        'generatedAt': datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace('+00:00','Z'),
        'queueUpdatedAt': queue.get('updatedAt'),
        'activeCount': sum(1 for i in items if i.get('status') == 'active'),
        'decisionPendingCount': sum(1 for i in items if i.get('decision', 'pending') == 'pending'),
        'completedCount': sum(1 for i in items if i.get('status') == 'done'),
        'archivedCount': sum(1 for i in items if i.get('status') == 'archived'),
        'latestCouncilReport': latest_council,
        'latestLoopEvidence': list(reversed(latest_loop)),
        'items': items,
    }

@app.get('/api/research-lab')
def get_lab():
    return {'ok': True, 'researchLab': snapshot()}

@app.post('/api/research-lab/add')
def add_lab(body: AddBody):
    subprocess.check_call(['python3', str(ROOT / 'scripts' / 'research_lab_add.py'), '--title', body.title, '--surface', body.surface, '--hypothesis', body.hypothesis, '--eval', body.eval, '--next-action', body.nextAction, '--queue', str(QUEUE)])
    return {'ok': True, 'researchLab': snapshot()}

@app.post('/api/research-lab/decide')
def decide_lab(body: DecideBody):
    subprocess.check_call(['python3', str(ROOT / 'scripts' / 'research_lab_decide.py'), '--id', body.id, '--decision', body.decision, '--note', body.note, '--queue', str(QUEUE)])
    return {'ok': True, 'researchLab': snapshot()}

@app.post('/api/research-lab/run-loop')
def run_loop():
    subprocess.check_call(['python3', str(ROOT / 'scripts' / 'research_lab_loop.py'), '--queue', str(QUEUE), '--reports-dir', str(LOOP_DIR)])
    return {'ok': True, 'researchLab': snapshot()}

@app.post('/api/research-lab/run-council')
def run_council():
    subprocess.check_call(['python3', str(ROOT / 'scripts' / 'research_lab_council.py'), '--queue', str(QUEUE), '--reports-dir', str(REPORTS), '--loop-dir', str(LOOP_DIR)])
    return {'ok': True, 'researchLab': snapshot()}

@app.get('/api/research-lab/report')
def get_report(name: str):
    safe = os.path.basename(name)
    path = REPORTS / safe
    if not path.exists():
        raise HTTPException(status_code=404, detail='not found')
    return {'ok': True, 'name': safe, 'content': path.read_text()}

@app.get('/')
def root():
    return FileResponse(ROOT / 'web' / 'index.html')
