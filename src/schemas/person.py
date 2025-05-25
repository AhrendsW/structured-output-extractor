"""Person schema for structured extraction."""

from pydantic import BaseModel


class Person(BaseModel):
    """Structured representation of a person."""

    name: str
    age: int | None = None
    email: str | None = None
    occupation: str | None = None
    location: str | None = None
