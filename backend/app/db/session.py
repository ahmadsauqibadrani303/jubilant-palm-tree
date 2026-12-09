import os
from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import NullPool

from app.core.config import settings

db_url = settings.database_url
is_sqlite = db_url.startswith("sqlite")

if is_sqlite:
    engine = create_engine(
        db_url,
        pool_pre_ping=True,
        connect_args={"check_same_thread": False},
    )
else:
    # Automatically use Supabase Transaction Pooler (port 6543) to avoid Session Pooler
    # 15-connection limit (EMAXCONNSESSION) on serverless & concurrent requests.
    if "pooler.supabase.com:5432" in db_url:
        db_url = db_url.replace("pooler.supabase.com:5432", "pooler.supabase.com:6543")

    pg_connect_args: dict[str, object] = {}
    if ":6543" in db_url or "pooler.supabase.com" in db_url:
        pg_connect_args["prepare_threshold"] = None

    use_null_pool = bool(os.environ.get("VERCEL")) or "pooler.supabase.com" in db_url
    if use_null_pool:
        engine = create_engine(
            db_url,
            poolclass=NullPool,
            connect_args=pg_connect_args,
        )
    else:
        engine = create_engine(
            db_url,
            pool_pre_ping=True,
            pool_size=3,
            max_overflow=2,
            connect_args=pg_connect_args,
        )

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
