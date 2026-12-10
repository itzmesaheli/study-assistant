# AI Study Assistant

A Python tool that will turn study notes into a short summary and practice quiz questions using an AI API.

**Author:** Saheli Sarkar | UNAI TECH Virtual Internship 2026

## Problem
Students spend a lot of time summarizing notes and making practice questions.

## Tools
Python 3, FastAPI + Uvicorn (backend API), SQLite, unittest, Git and GitHub.

## Current Status (Phase 1, Day 10)
| Feature | Status |
|---|---|
| Read TXT notes with error messages | Done |
| Clean text and split it into chunks | Done |
| AI summary (Google Gemini API) | Done |
| Save summaries in a SQLite database, view, edit, delete | Done |
| Backend REST API (GET, POST, PUT, DELETE) with error handling | Done |
| Save results as Markdown | Pending |
| AI quiz questions | Pending |
| PDF support, logging, process all files | Pending |

## Project Structure
```
data/              study notes
docs/              requirements, database design, API docs
src/main.py        connects the finished modules
src/inputs/        reads files
src/processing/    cleans and chunks text
src/ai/            summary (quiz not built yet)
src/database/      SQLite database (notes and summaries)
src/history.py     view and manage saved summaries
src/backend/       FastAPI server (app.py, schemas.py)
src/outputs/       saving results as Markdown (not built yet)
src/automation/    full pipeline (not built yet)
src/utils/         loads settings from .env
tests/             unit tests
```

## Setup for AI Summary
Create a free API key at https://aistudio.google.com/apikey, then create a file named `.env` in the project folder:
```
AI_API_KEY=your_key_here
```
Never upload `.env`. Do not put private information in notes sent to the AI service.

## Install
```
pip install -r requirements.txt
```

## How to Run
Run from the project folder:
```
python -m src.main data/sample_notes.txt
python -m src.main data/sample_notes.txt 20
python -m src.main data/sample_notes.txt --summary
python -m src.history list
python -m src.history show 1
python -m unittest discover -s tests -v
```

### Run the backend API
```
python -m uvicorn src.backend.app:app
```
Then open http://127.0.0.1:8000/docs to try every endpoint in the browser.

The optional number sets the maximum words per chunk (default 200).

Database design: [docs/database.md](docs/database.md)

API documentation: [docs/api.md](docs/api.md)

See [docs/requirements.md](docs/requirements.md) for requirements, priorities and tasks.
