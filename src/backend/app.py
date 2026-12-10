"""Backend: a FastAPI server that exposes the notes database and the AI summary."""
import sqlite3
from contextlib import contextmanager

from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

from src.ai.summarizer import SummaryError, summarize
from src.backend.schemas import SummarizeRequest, SummaryCreate, SummaryUpdate
from src.database import db
from src.processing.cleaner import clean_text, split_into_chunks
from src.utils.config import load_settings

app = FastAPI(title="AI Study Assistant API", version="1.0")

DB_PATH = db.DEFAULT_DB  # the tests replace this with a temporary file


@contextmanager
def open_db():
    """Open one database connection per request and always close it."""
    conn = db.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()



@app.exception_handler(sqlite3.Error)
def database_error(request, error):
    return JSONResponse(status_code=500, content={"detail": f"Database error: {error}"})


@app.get("/health")
def health():
    """Check that the server is running."""
    return {"status": "ok"}


@app.get("/notes")
def get_notes():
    """List all notes."""
    with open_db() as conn:
        return [dict(row) for row in db.list_notes(conn)]


@app.get("/summaries")
def get_summaries():
    """List all saved summaries."""
    with open_db() as conn:
        return [dict(row) for row in db.list_summaries(conn)]


@app.get("/summaries/{summary_id}")
def get_summary(summary_id: int):
    """Get one summary."""
    with open_db() as conn:
        row = db.get_summary(conn, summary_id)
    if row is None:
        raise HTTPException(status_code=404, detail=f"No summary with id {summary_id}.")
    return dict(row)


@app.post("/summaries", status_code=201)
def create_summary(body: SummaryCreate):
    """Save a summary that was written by hand (no AI needed)."""
    with open_db() as conn:
        note_id = db.add_note(conn, body.filename.strip(), body.word_count)
        summary_id = db.add_summary(conn, note_id, body.model, body.summary.strip())
        return dict(db.get_summary(conn, summary_id))


@app.put("/summaries/{summary_id}")
def update_summary(summary_id: int, body: SummaryUpdate):
    """Change the text of a summary."""
    with open_db() as conn:
        if not db.update_summary(conn, summary_id, body.summary.strip()):
            raise HTTPException(status_code=404, detail=f"No summary with id {summary_id}.")
        return dict(db.get_summary(conn, summary_id))


@app.delete("/notes/{note_id}")
def delete_note(note_id: int):
    """Delete a note and all of its summaries."""
    with open_db() as conn:
        if not db.delete_note(conn, note_id):
            raise HTTPException(status_code=404, detail=f"No note with id {note_id}.")
    return {"message": f"Deleted note {note_id} and its summaries."}


@app.post("/summarize", status_code=201)
def create_ai_summary(body: SummarizeRequest):
    """Clean the text, ask the AI for a summary and save it."""
    api_key, model = load_settings()
    if not api_key:
        raise HTTPException(status_code=503, detail="API key missing. Add AI_API_KEY to the .env file.")

    cleaned = clean_text(body.text)
    chunks = split_into_chunks(cleaned, 1500)
    if not chunks:
        raise HTTPException(status_code=422, detail="No text left after cleaning.")

    try:
        summary = summarize(chunks, api_key, model)
    except SummaryError as error:
        raise HTTPException(status_code=502, detail=str(error))

    with open_db() as conn:
        note_id = db.add_note(conn, body.filename.strip(), len(body.text.split()))
        summary_id = db.add_summary(conn, note_id, model, summary)
        return dict(db.get_summary(conn, summary_id))
