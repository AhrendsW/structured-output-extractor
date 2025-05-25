"""Invoice schema for structured extraction."""

from pydantic import BaseModel


class InvoiceItem(BaseModel):
    """A single line item in an invoice."""

    amount: float
    description: str


class Invoice(BaseModel):
    """Structured representation of an invoice."""

    invoice_number: str | None = None
    date: str | None = None
    total: float | None = None
    vendor: str | None = None
    items: list[InvoiceItem] = []
