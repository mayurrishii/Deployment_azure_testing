"""
Database setup for the NimbusTech Ticket API.

Single responsibility of this file: create the SQLAlchemy "engine"
(the thing that actually talks to the SQLite file), the "SessionLocal"
factory (used to create a new database session per request), and the
declarative `Base` class that our models inherit from.

It also defines `get_db()`, a small generator function used as a
FastAPI dependency. This is the standard "Dependency Injection"
pattern in FastAPI:
    - Each request gets its OWN database session.
    - The session is guaranteed to be closed afterwards (even if the
      request raises an error), because of the `finally` block.
    - Routes never create sessions themselves - they just declare
      `db: Session = Depends(get_db)` and FastAPI wires it up for them.
"""

import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Environment variable for database connection (defaults to local SQLite)
SQLALCHEMY_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")

# Convert postgres:// to postgresql:// if needed for SQLAlchemy 2.0 compatibility
if SQLALCHEMY_DATABASE_URL.startswith("postgres://"):
    SQLALCHEMY_DATABASE_URL = SQLALCHEMY_DATABASE_URL.replace("postgres://", "postgresql://", 1)

# Configure engine parameters depending on DB dialect
if SQLALCHEMY_DATABASE_URL.startswith("sqlite"):
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
    )
else:
    engine = create_engine(SQLALCHEMY_DATABASE_URL, pool_pre_ping=True)


# SessionLocal is a *factory* for database sessions. Every time we call
# SessionLocal() we get a brand new session/transaction to work with.
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base is the parent class that all our ORM models (see db_models.py)
# inherit from. SQLAlchemy uses it to keep track of every table we define.
Base = declarative_base()


def get_db():
    """
    FastAPI dependency that yields a database session for a single
    request, and always closes it afterwards.

    Usage in a route:
        @router.get("/tickets")
        def list_tickets(db: Session = Depends(get_db)):
            ...

    Why a generator with `yield` instead of just `return`ing a session?
    FastAPI treats this special "yield dependency" as having two parts:
    everything BEFORE the `yield` runs before the request is handled,
    and everything AFTER the `yield` (here, closing the session) runs
    after the response has been sent - even if the route raised an
    exception. This guarantees we never leak open database connections.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()