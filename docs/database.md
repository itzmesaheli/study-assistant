# Database Design

**Database:** SQLite (built into Python, no installation, no password).
The database file `data/study_assistant.db` is created automatically and is not uploaded to GitHub.

## Entities and Relationship
![Database diagram](database_diagram.png)

One note can have many summaries (for example, when the same file is summarized again later).

```mermaid
erDiagram
    NOTES ||--o{ SUMMARIES : has
    NOTES {
        INTEGER id PK
        TEXT filename "unique"
        INTEGER word_count
        TEXT created_at
    }
    SUMMARIES {
        INTEGER id PK
        INTEGER note_id FK
        TEXT model
        TEXT summary
        TEXT created_at
    }
```

## Tables
| Table | Field | Type | Notes |
|---|---|---|---|
| notes | id | INTEGER | Primary key |
| notes | filename | TEXT | Required, unique |
| notes | word_count | INTEGER | Required |
| notes | created_at | TEXT | Date and time added |
| summaries | id | INTEGER | Primary key |
| summaries | note_id | INTEGER | Foreign key to notes.id, deleted with its note |
| summaries | model | TEXT | AI model that wrote the summary |
| summaries | summary | TEXT | The summary text |
| summaries | created_at | TEXT | Date and time saved |

## Operations (src/database/db.py)
| Operation | Function | Command |
|---|---|---|
| Create | add_note, add_summary | `python -m src.main data/sample_notes.txt --summary` |
| Read | list_summaries, get_summary | `python -m src.history list` and `show <id>` |
| Update | update_summary | `python -m src.history edit <id> "new text"` |
| Delete | delete_note | `python -m src.history delete <note_id>` |

All queries use `?` placeholders, so text is never joined into SQL. No secrets are stored in the database or in GitHub.
