import pytest
from sqlalchemy.orm import Session

from app.core.database import engine, SessionLocal
from app.models import Base, Business, Service, Customer


@pytest.fixture(scope="session", autouse=True)
def setup_test_schema():
    """Ensure tables exist (uses the same DB as dev, since this is a simple MVP setup)."""
    Base.metadata.create_all(bind=engine)
    yield


@pytest.fixture
def db():
    """Provide a DB session wrapped in a transaction that's rolled back after each test,
    so tests never leave junk data behind."""
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection)

    yield session

    session.close()
    transaction.rollback()
    connection.close()


@pytest.fixture
def business(db):
    """Create a throwaway business for this test only (rolled back after)."""
    b = Business(
        name="Test Clinic",
        address="123 Test St",
        phone="+234-000-0000",
        opening_hours="Monday-Friday 8:00 AM-5:00 PM",
    )
    db.add(b)
    db.flush()  # push to DB within the transaction, without committing
    return b


@pytest.fixture
def service(db, business):
    """Create a throwaway service tied to the test business."""
    s = Service(
        business_id=business.id,
        name="Test Consultation",
        description="A test service",
        price=10000.00,
        duration_minutes=30,
        active=True,
    )
    db.add(s)
    db.flush()
    return s


@pytest.fixture
def customer(db, business):
    """Create a throwaway customer for this test only (rolled back after)."""
    c = Customer(
        business_id=business.id,
        full_name="Test Customer",
        phone="+234-000-1111",
    )
    db.add(c)
    db.flush()
    return c