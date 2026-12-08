# AI Study Assistant

A Python tool that will turn study notes into a short summary and practice quiz questions using an AI API.

**Author:** Saheli Sarkar | UNAI TECH Virtual Internship 2026

## Problem
Students spend a lot of time summarizing notes and making practice questions.

## Tools
Python 3 (standard library only so far), unittest, Git and GitHub.

## Current Status (Phase 1, Day 7)
| Feature | Status |
|---|---|
| Read TXT notes with error messages | Done |
| Clean text and split it into chunks | Done |
| AI summary | Pending |
| Save results as Markdown | Pending |
| AI quiz questions | Pending |
| PDF support, logging, process all files | Pending |

## Project Structure
```
data/              study notes
docs/              requirements document
src/main.py        connects the finished modules
src/inputs/        reads files
src/processing/    cleans and chunks text
src/ai/            summary and quiz (not built yet)
src/outputs/       saving results (not built yet)
src/automation/    full pipeline (not built yet)
src/utils/         configuration (not built yet)
tests/             unit tests
```

## How to Run
Run from the project folder:
```
python -m src.main data/sample_notes.txt
python -m src.main data/sample_notes.txt 20
python -m unittest discover -s tests -v
```
The optional number sets the maximum words per chunk (default 200).

See [docs/requirements.md](docs/requirements.md) for requirements, priorities and tasks.
