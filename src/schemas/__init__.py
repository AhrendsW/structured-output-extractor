"""Schema registry for structured extraction."""

from pydantic import BaseModel

from src.schemas.company import Company
from src.schemas.event import Event
from src.schemas.invoice import Invoice
from src.schemas.person import Person

SCHEMA_REGISTRY: dict[str, type[BaseModel]] = {
    "person": Person,
    "company": Company,
    "invoice": Invoice,
    "event": Event,
}

__all__ = [
    "SCHEMA_REGISTRY",
    "Company",
    "Event",
    "Invoice",
    "Person",
]
