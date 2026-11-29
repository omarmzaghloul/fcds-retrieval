
from pathlib import Path
from retrieval_app.core.config import Settings 
from retrieval_app.core.sql_store import SQLStore


# Project root:
# fcds-retrieval/
PROJECT_ROOT = Path(__file__).resolve().parents[3]

SCHEMA_PATH = Path(__file__).with_name("schema.sql")
SEED_PATH = Path(__file__).with_name("seed.sql")

DEFAULT_DB_PATH = Settings().database_path or PROJECT_ROOT / "database" / "courses.sqlite3"

REQUIRED_TABLES = {
    "PROGRAMS",
    "COURSES",
    "PROGRAM_CURRICULUM",
    "COURSE_PREREQUISITES",
}


def run_sql_ingestion(
    db_path: str | Path = DEFAULT_DB_PATH,
) -> None:
    """Initialize and populate the academic SQLite database."""

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Schema file not found: {SCHEMA_PATH}")

    if not SEED_PATH.exists():
        raise FileNotFoundError(f"Seed file not found: {SEED_PATH}")

    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    seed_sql = SEED_PATH.read_text(encoding="utf-8")

    with SQLStore(db_path) as store:

        existing_tables = {
            table
            for table in REQUIRED_TABLES
            if store.table_exists(table)
        }

        # Initialize only when the database has no project tables.
        if not existing_tables:
            print("Initializing academic database...")
            store.execute_script(schema_sql)

        # Avoid accidentally running the DROP TABLE statements
        # against an existing or partially initialized database.
        elif existing_tables != REQUIRED_TABLES:
            missing_tables = REQUIRED_TABLES - existing_tables
            raise RuntimeError(
                "The academic database is partially initialized. "
                f"Missing tables: {sorted(missing_tables)}. "
                "Please inspect the database before proceeding."
            )

        print("Checking database schema...")

        # Seed statements should be idempotent, e.g. INSERT OR IGNORE.
        if seed_sql.strip():
            print("Inserting academic data...")
            store.execute_script(seed_sql)

        print("SQL ingestion completed successfully.")
        print(f"Database location: {Path(db_path).resolve()}")
