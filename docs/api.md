# API Documentation

Base URL (local): `http://127.0.0.1:8000`
Interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`

| Method | Endpoint | What it does | Success | Errors |
|--------|----------|--------------|---------|--------|
| GET | `/health` | Check the server is running | 200 | - |
| GET | `/notes` | List all notes | 200 | 500 |
| GET | `/summaries` | List all summaries | 200 | 500 |
| GET | `/summaries/{id}` | Get one summary | 200 | 404, 422 |
| POST | `/summaries` | Save a summary written by hand | 201 | 422 |
| PUT | `/summaries/{id}` | Change a summary's text | 200 | 404, 422 |
| DELETE | `/notes/{id}` | Delete a note and its summaries | 200 | 404, 422 |
| POST | `/summarize` | Clean text, get an AI summary, save it | 201 | 422, 502, 503 |

## Request bodies

**POST /summaries**
```json
{"filename": "os_notes.txt", "summary": "- A process is a program in execution.", "word_count": 120, "model": "manual"}
```
`filename` and `summary` are required. `word_count` and `model` are optional.

**PUT /summaries/{id}**
```json
{"summary": "- New text"}
```

**POST /summarize**
```json
{"filename": "os_notes.txt", "text": "A process is a program in execution. ..."}
```
Needs `AI_API_KEY` in `.env`.

## Error codes

| Code | Meaning |
|------|---------|
| 404 | No note or summary with that id |
| 422 | Invalid request (missing field, empty text, id is not a number) |
| 500 | Database error |
| 502 | The AI service failed or is busy |
| 503 | API key is missing |

Errors are returned as JSON: `{"detail": "No summary with id 99."}`

## cURL examples
```
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/summaries
curl -X POST http://127.0.0.1:8000/summaries -H "Content-Type: application/json" -d "{\"filename\":\"os_notes.txt\",\"summary\":\"- test\"}"
curl -X PUT http://127.0.0.1:8000/summaries/1 -H "Content-Type: application/json" -d "{\"summary\":\"- edited\"}"
curl -X DELETE http://127.0.0.1:8000/notes/1
```
