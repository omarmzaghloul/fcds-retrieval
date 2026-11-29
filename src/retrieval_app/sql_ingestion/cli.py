
import argparse
from pathlib import Path

from retrieval_app.sql_ingestion.pipeline import (
    DEFAULT_DB_PATH,
    run_sql_ingestion,
)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Initialize and populate the FCDS academic SQL database."
    )

    parser.add_argument(
        "--db-path",
        type=Path,
        default=DEFAULT_DB_PATH,
        help="Path to the academic SQLite database.",
    )

    args = parser.parse_args()

    run_sql_ingestion(args.db_path)


if __name__ == "__main__":
    main()
