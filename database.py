
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    # Vercel's function filesystem is read-only except for /tmp. This SQLite
    # fallback keeps a preview deployable, but it is ephemeral. Production
    # deployments should set DATABASE_URL to a durable database.
    "sqlite:////tmp/tourism.db" if os.getenv("VERCEL")
    else f"sqlite:///{(BASE_DIR / 'tourism.db').as_posix()}",
)

# Render and many hosted Postgres providers supply ``postgres://`` or
# ``postgresql://`` URLs. Use psycopg 3 explicitly so no implicit driver is
# required, and keep SQLite-only connection arguments off Postgres engines.
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL[len("postgres://"):]
elif DATABASE_URL.startswith("postgresql://"):
    DATABASE_URL = "postgresql+psycopg://" + DATABASE_URL[len("postgresql://"):]

IS_SQLITE = DATABASE_URL.startswith("sqlite:")
connect_args = {"check_same_thread": False} if IS_SQLITE else {}

engine = create_engine(
    DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# Database connection function
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
