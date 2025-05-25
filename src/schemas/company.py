"""Company schema for structured extraction."""

from pydantic import BaseModel


class Company(BaseModel):
    """Structured representation of a company."""

    name: str
    industry: str | None = None
    founded_year: int | None = None
    headquarters: str | None = None
    employees_count: int | None = None
