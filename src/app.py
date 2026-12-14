"""
FastAPI application for EB-1A petition drafting system.
Serves the web UI and exposes API endpoints for generation, retrieval, and evaluation.
"""

import json
import logging
import shutil
import time
from pathlib import Path
from typing import Optional

import markdown2
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from extractor import get_case_metadata
from rag import retrieve, retrieve_for_criterion, format_retrieved_context, get_collection

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="EB-1A Petition Drafter", version="1.0.0")

CASES_DIR = Path(__file__).parent.parent / "cases"
STATIC_DIR = Path(__file__).parent / "static"
TEMPLATES_DIR = Path(__file__).parent / "templates"

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class GenerateRequest(BaseModel):
    case_id: str

class SaveReviewRequest(BaseModel):
    case_id: str
    status: str
    notes: Optional[str] = None

class RetrieveRequest(BaseModel):
    query: str
    n_results: int = 5
    criterion: Optional[str] = None

class RetrieveResponse(BaseModel):
    query: str
    chunks: list
    formatted_context: str
    total_chunks_in_index: int


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_cases():
    if not CASES_DIR.exists():
        return []
    cases = []
    for case_dir in CASES_DIR.iterdir():
        if case_dir.is_dir() and not case_dir.name.startswith('.'):
            cases.append(get_case_metadata(case_dir))
    return cases


def get_case_files(case_id: str):
    case_dir = CASES_DIR / case_id
    if not case_dir.exists():
        return []

    type_map = {
        'cv': 'CV', 'letter': 'Letter', 'rec': 'Letter',
        'award': 'Award', 'prize': 'Award', 'publication': 'Publications',
        'press': 'Press', 'patent': 'Patent', 'personal': 'Statement',
        'statement': 'Statement', 'notes': 'Notes',
    }

    files = []
    for f in sorted(case_dir.iterdir()):
        if f.suffix != '.md':
            continue
        name_lower = f.name.lower()
        file_type = next(
            (v for k, v in type_map.items() if k in name_lower),
            'Document'
        )
        files.append({
            'name': f.name,
            'display_name': f.name.replace('.md', '').replace('-', ' ').replace('_', ' ').title(),
            'type': file_type,
            'size': f.stat().st_size,
            'path': str(f.relative_to(CASES_DIR.parent))
        })
    return files


# ============================================================================
# PAGE ROUTES
# ============================================================================

@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    cases = get_cases()
    return templates.TemplateResponse(request, "index.html", {"cases": cases})


@app.get("/case/{case_id}", response_class=HTMLResponse)
async def case_detail(request: Request, case_id: str):
    cases = get_cases()
    current_case = next((c for c in cases if c['id'] == case_id), None)
    if not current_case:
        raise HTTPException(status_code=404, detail="Case not found")
    files = get_case_files(case_id)
    return templates.TemplateResponse(request, "case_detail.html", {
        "case": current_case, "files": files
    })


@app.get("/case/{case_id}/file/{filename:path}", response_class=HTMLResponse)
async def view_file(request: Request, case_id: str, filename: str):
    file_path = CASES_DIR / case_id / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    content = file_path.read_text()
    html_content = markdown2.markdown(content, extras=['fenced-code-blocks', 'tables'])
    return templates.TemplateResponse(request, "file_view.html", {
        "filename": filename, "content": html_content, "case_id": case_id
    })


@app.get("/case/{case_id}/statement", response_class=HTMLResponse)
async def view_statement(request: Request, case_id: str):
    cases = get_cases()
    current_case = next((c for c in cases if c['id'] == case_id), None)
    if not current_case:
        raise HTTPException(status_code=404, detail="Case not found")
    return templates.TemplateResponse(request, "statement_view.html", {
        "case_id": case_id, "case_name": current_case['name']
    })


# ============================================================================
# API ROUTES
# ============================================================================

@app.get("/api/file/{case_id}/{filename:path}")
async def get_file_content(case_id: str, filename: str):
    file_path = CASES_DIR / case_id / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="File not found")
    content = file_path.read_text()
    html_content = markdown2.markdown(content, extras=['fenced-code-blocks', 'tables'])
    return {"content": html_content}


@app.post("/api/generate")
async def generate_statement(req: GenerateRequest):
    from generator import generate_full_statement

    logger.info(f"Received generation request for case: {req.case_id}")
    start_time = time.time()

    try:
        result = generate_full_statement(req.case_id)
        elapsed = time.time() - start_time

        output_dir = Path(__file__).parent.parent / "outputs" / req.case_id
        output_dir.mkdir(parents=True, exist_ok=True)

        (output_dir / "statement.md").write_text(result['statement'])
        (output_dir / "evidence.json").write_text(json.dumps(result['evidence'], indent=2))
        (output_dir / "evaluation.json").write_text(json.dumps(result['evaluation'], indent=2))
        (output_dir / "metadata.json").write_text(json.dumps(result['metadata'], indent=2))
        (output_dir / "retrieval_log.json").write_text(json.dumps(result['retrieval_log'], indent=2))

        return {
            'status': 'success',
            'case_id': req.case_id,
            'statement': result['statement'],
            'evaluation': result['evaluation'],
            'retrieval_log': result['retrieval_log'],
            'elapsed_time': elapsed,
            'cost': result['metadata']['cost'],
        }

    except Exception as e:
        logger.error(f"Generation failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/retrieve", response_model=RetrieveResponse)
async def api_retrieve(req: RetrieveRequest):
    """
    Standalone retrieval endpoint — query the RAG index directly.
    Useful for debugging retrieval quality and demoing the RAG pipeline.
    """
    collection = get_collection()

    if req.criterion:
        chunks = retrieve_for_criterion(req.criterion, req.query, n_results=req.n_results)
    else:
        chunks = retrieve(req.query, n_results=req.n_results)

    return RetrieveResponse(
        query=req.query,
        chunks=chunks,
        formatted_context=format_retrieved_context(chunks),
        total_chunks_in_index=collection.count(),
    )


@app.post("/api/save-review")
async def save_review(req: SaveReviewRequest):
    output_dir = Path(__file__).parent.parent / "outputs" / req.case_id
    output_dir.mkdir(parents=True, exist_ok=True)

    review_data = {
        'status': req.status,
        'notes': req.notes,
    }
    (output_dir / "review.json").write_text(json.dumps(review_data, indent=2))
    return {'status': 'success', 'message': 'Review saved'}


@app.get("/api/statement/{case_id}")
async def get_statement(case_id: str):
    output_dir = Path(__file__).parent.parent / "outputs" / case_id
    statement_file = output_dir / "statement.md"
    evaluation_file = output_dir / "evaluation.json"

    if not statement_file.exists():
        raise HTTPException(status_code=404, detail="Statement not found")

    statement = statement_file.read_text()
    evaluation = json.loads(evaluation_file.read_text()) if evaluation_file.exists() else {}

    return {
        'exists': True,
        'statement': statement,
        'evaluation': evaluation,
    }


@app.post("/api/reset/{case_id}")
async def reset_case(case_id: str):
    output_dir = Path(__file__).parent.parent / "outputs" / case_id
    try:
        if output_dir.exists():
            shutil.rmtree(output_dir)
        return {'status': 'success', 'message': f'Case {case_id} reset successfully'}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/index-stats")
async def index_stats():
    """Return RAG index statistics."""
    collection = get_collection()
    return {
        'total_chunks': collection.count(),
        'collection_name': collection.name,
    }


# ============================================================================
# ENTRYPOINT
# ============================================================================

if __name__ == '__main__':
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=5001, reload=True)
