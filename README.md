# AI Study Assistant

A Python tool that turns study notes into a short summary and practice quiz questions using an AI API.

**Author:** Saheli Sarkar | UNAI TECH Virtual Internship 2026

## Problem
Students spend a lot of time summarizing notes and making practice questions.

## Planned Features
- Read TXT and PDF notes
- Clean and split long text
- Generate a summary and 5 quiz questions with answers
- Save results as Markdown
- Process all files in `data/` in one run

## Project Structure
```
data/              study notes
docs/              requirements document
src/inputs/        reads files
src/processing/    cleans and chunks text
src/ai/            summary and quiz generation
src/outputs/       saves results
src/automation/    runs the full pipeline
src/utils/         configuration
tests/             tests
```

## Status
Phase 1: the Input and Preprocessing modules work together. Summary and quiz features are not built yet.

## How to Run
```
python -m src.main data/sample_notes.txt
python -m src.main data/sample_notes.txt 20
python -m unittest discover -s tests -v
```

See [docs/requirements.md](docs/requirements.md) for requirements, modules, priorities and tasks.
