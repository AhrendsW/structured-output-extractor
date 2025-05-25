"""Tests for schema models and registry."""

from pydantic import BaseModel

from src.schemas import SCHEMA_REGISTRY
from src.schemas.company import Company
from src.schemas.event import Event
from src.schemas.invoice import Invoice, InvoiceItem
from src.schemas.person import Person


class TestSchemaRegistry:
    """Tests for the SCHEMA_REGISTRY."""

    def test_registry_contains_all_schemas(self) -> None:
        """All expected schemas are in the registry."""
        assert "person" in SCHEMA_REGISTRY
        assert "company" in SCHEMA_REGISTRY
        assert "invoice" in SCHEMA_REGISTRY
        assert "event" in SCHEMA_REGISTRY

    def test_registry_has_correct_count(self) -> None:
        """Registry contains exactly four schemas."""
        assert len(SCHEMA_REGISTRY) == 4

    def test_registry_values_are_basemodel_subclasses(self) -> None:
        """All registry values are Pydantic BaseModel subclasses."""
        for name, schema_class in SCHEMA_REGISTRY.items():
            assert issubclass(schema_class, BaseModel), f"{name} is not a BaseModel subclass"


class TestPerson:
    """Tests for the Person schema."""

    def test_person_with_all_fields(self) -> None:
        """Person can be instantiated with all fields."""
        person = Person(
            name="Alice Johnson",
            age=30,
            email="alice@example.com",
            occupation="Engineer",
            location="New York",
        )
        assert person.name == "Alice Johnson"
        assert person.age == 30
        assert person.email == "alice@example.com"
        assert person.occupation == "Engineer"
        assert person.location == "New York"

    def test_person_with_required_only(self) -> None:
        """Person can be instantiated with only required fields."""
        person = Person(name="Bob")
        assert person.name == "Bob"
        assert person.age is None
        assert person.email is None
        assert person.occupation is None
        assert person.location is None

    def test_person_with_invalid_email_string(self) -> None:
        """Person accepts any string as email since it's just a str field."""
        person = Person(name="Test", email="not-an-email")
        assert person.email == "not-an-email"

    def test_person_field_types(self) -> None:
        """Person has correct field types."""
        fields = Person.model_fields
        assert fields["name"].annotation is str
        assert fields["age"].annotation == int | None
        assert fields["email"].annotation == str | None
        assert fields["occupation"].annotation == str | None
        assert fields["location"].annotation == str | None


class TestCompany:
    """Tests for the Company schema."""

    def test_company_with_all_fields(self) -> None:
        """Company can be instantiated with all fields."""
        company = Company(
            name="Acme Corp",
            industry="Technology",
            founded_year=2000,
            headquarters="San Francisco",
            employees_count=500,
        )
        assert company.name == "Acme Corp"
        assert company.industry == "Technology"
        assert company.founded_year == 2000
        assert company.headquarters == "San Francisco"
        assert company.employees_count == 500

    def test_company_with_required_only(self) -> None:
        """Company can be instantiated with only required fields."""
        company = Company(name="Startup Inc")
        assert company.name == "Startup Inc"
        assert company.industry is None

    def test_company_field_types(self) -> None:
        """Company has correct field types."""
        fields = Company.model_fields
        assert fields["name"].annotation is str
        assert fields["industry"].annotation == str | None
        assert fields["founded_year"].annotation == int | None
        assert fields["headquarters"].annotation == str | None
        assert fields["employees_count"].annotation == int | None


class TestInvoice:
    """Tests for the Invoice and InvoiceItem schemas."""

    def test_invoice_item(self) -> None:
        """InvoiceItem can be instantiated."""
        item = InvoiceItem(amount=99.99, description="Widget")
        assert item.amount == 99.99
        assert item.description == "Widget"

    def test_invoice_with_items(self) -> None:
        """Invoice can be instantiated with items."""
        invoice = Invoice(
            invoice_number="INV-001",
            date="2024-01-15",
            total=199.98,
            vendor="Widgets Ltd",
            items=[
                InvoiceItem(amount=99.99, description="Widget A"),
                InvoiceItem(amount=99.99, description="Widget B"),
            ],
        )
        assert invoice.invoice_number == "INV-001"
        assert len(invoice.items) == 2
        assert invoice.total == 199.98

    def test_invoice_empty_items(self) -> None:
        """Invoice defaults to empty items list."""
        invoice = Invoice()
        assert invoice.items == []
        assert invoice.invoice_number is None

    def test_invoice_with_explicit_empty_items(self) -> None:
        """Invoice can be created with explicit empty items list."""
        invoice = Invoice(items=[])
        assert invoice.items == []

    def test_invoice_field_types(self) -> None:
        """Invoice has correct field types."""
        fields = Invoice.model_fields
        assert fields["invoice_number"].annotation == str | None
        assert fields["date"].annotation == str | None
        assert fields["total"].annotation == float | None
        assert fields["vendor"].annotation == str | None


class TestEvent:
    """Tests for the Event schema."""

    def test_event_with_all_fields(self) -> None:
        """Event can be instantiated with all fields."""
        event = Event(
            name="PyCon 2024",
            date="2024-05-15",
            location="Pittsburgh, PA",
            organizer="PSF",
            description="Annual Python conference",
        )
        assert event.name == "PyCon 2024"
        assert event.date == "2024-05-15"
        assert event.location == "Pittsburgh, PA"

    def test_event_with_required_only(self) -> None:
        """Event can be instantiated with only required fields."""
        event = Event(name="Meetup")
        assert event.name == "Meetup"
        assert event.date is None

    def test_event_field_types(self) -> None:
        """Event has correct field types."""
        fields = Event.model_fields
        assert fields["name"].annotation is str
        assert fields["date"].annotation == str | None
        assert fields["location"].annotation == str | None
        assert fields["organizer"].annotation == str | None
        assert fields["description"].annotation == str | None
