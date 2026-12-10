"""Request shapes for the API. Pydantic checks every request automatically."""
from pydantic import BaseModel, Field


class SummaryCreate(BaseModel):
    filename: str = Field(min_length=1, max_length=200, examples=["os_notes.txt"])
    summary: str = Field(min_length=1, examples=["- A process is a program in execution."])
    word_count: int = Field(default=0, ge=0)
    model: str = Field(default="manual", min_length=1, max_length=100)


class SummaryUpdate(BaseModel):
    summary: str = Field(min_length=1)


class SummarizeRequest(BaseModel):
    filename: str = Field(min_length=1, max_length=200, examples=["os_notes.txt"])
    text: str = Field(min_length=1, examples=["A process is a program in execution."])
