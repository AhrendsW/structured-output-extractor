"""Event schema for structured extraction."""

from pydantic import BaseModel


class Event(BaseModel):
    """Structured representation of an event."""

    name: str
    date: str | None = None
    location: str | None = None
    organizer: str | None = None
    description: str | None = None
