"""
Initialize and seed a PostgreSQL database (Local or Cloud like Neon/Supabase)
with all SAFRONS tables, 191 Hara Bogor polygons, K-Means zone clusters,
seed users, and dynamic crop criteria for DBeaver & web deployment.

Usage:
    uv run python scripts/init_postgres.py --url "postgresql+psycopg://USER:PASS@HOST:5432/DBNAME"
"""

import argparse
import glob
import os
import sys
from pathlib import Path

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.api.admin import ensure_admin_tables
from app.api.expert import ensure_expert_tables
from app.api.glossaries import ensure_glossary_tables
from app.api.saved_regions import ensure_saved_region_tables
from app.core.config import settings
from app.core.security import hash_password
from app.models.user import User
from app.models.zone_cluster import ensure_zone_cluster_tables
from app.services.crop_service import ensure_crop_tables


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialize PostgreSQL database for SAFRONS")
    parser.add_argument(
        "--url",
        type=str,
        default=settings.database_url,
        help="PostgreSQL connection URL (postgresql+psycopg://...)",
    )
    args = parser.parse_args()

    db_url = args.url
    if db_url.startswith("postgresql://"):
        db_url = db_url.replace("postgresql://", "postgresql+psycopg://", 1)

    if not db_url.startswith("postgresql"):
        print("ERROR: Please provide a valid PostgreSQL URL (postgresql+psycopg://...)")
        sys.exit(1)

    print("Connecting to PostgreSQL...")
    engine = create_engine(db_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    base_dir = Path(__file__).resolve().parent.parent
    migrations_dir = base_dir / "database" / "migrations"
    sql_files = sorted(glob.glob(str(migrations_dir / "*.sql")))

    with SessionLocal() as db:
        has_hara = False
        try:
            db.execute(text("SELECT 1 FROM hara_bogor LIMIT 1"))
            has_hara = True
        except Exception:
            db.rollback()

        if not has_hara:
            print("Running SQL migrations (001 through 009)...")
            for file_path in sql_files:
                fname = os.path.basename(file_path)
                print(f"  -> Executing {fname}...")
                with open(file_path, "r", encoding="utf-8") as f:
                    sql_content = f.read()
                db.execute(text(sql_content))
                db.commit()
        else:
            print("hara_bogor already exists; ensuring 009_crop_criteria.sql...")
            mig_009 = migrations_dir / "009_crop_criteria.sql"
            if mig_009.exists():
                with open(mig_009, "r", encoding="utf-8") as f:
                    db.execute(text(f.read()))
                db.commit()

        ensure_saved_region_tables(db)
        ensure_expert_tables(db)
        ensure_admin_tables(db)
        ensure_glossary_tables(db)
        ensure_zone_cluster_tables(db)
        ensure_crop_tables(db)

        # Ensure .local test accounts exist alongside .com accounts
        for email, name, pwd, role in [
            ("admin@safrons.local", "Admin SAFRONS", "admin123", "admin"),
            ("expert@safrons.local", "Pakar SAFRONS", "expert123", "expert"),
            ("user@safrons.local", "Petani SAFRONS", "user123", "user"),
        ]:
            existing = db.query(User).filter_by(email=email).first()
            if existing is None:
                db.add(
                    User(
                        email=email,
                        full_name=name,
                        hashed_password=hash_password(pwd),
                        role=role,
                        is_active=True,
                    )
                )
        db.commit()

    print("PostgreSQL initialization complete! Ready for DBeaver and web deployment.")


if __name__ == "__main__":
    main()
