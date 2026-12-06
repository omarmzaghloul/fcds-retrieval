from pathlib import Path

from retrieval_app.core.sql_store import SQLStore


class CourseRepository:
    """Provides read-only access to academic course data."""

    REQUIRED_TABLES = {
        "COURSES",
        "COURSE_PREREQUISITES",
    }

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    def validate_database(self) -> None:
        """Validate that the configured database exists and has its tables."""

        if not self.db_path.is_file():
            raise FileNotFoundError(
                f"Academic database not found: {self.db_path}"
            )

        with SQLStore(self.db_path) as store:
            existing_tables = {
                table
                for table in self.REQUIRED_TABLES
                if store.table_exists(table)
            }

        missing_tables = self.REQUIRED_TABLES - existing_tables

        if missing_tables:
            raise RuntimeError(
                f"Academic database is missing tables: {sorted(missing_tables)}"
            )

    def get_course_catalog(self) -> list[dict]:
        """Return every available course and its official code."""

        query = """
            SELECT
                course_code,
                course_name
            FROM COURSES
            ORDER BY course_name;
        """

        with SQLStore(self.db_path) as store:
            rows = store.fetch_all(query)

        return [dict(row) for row in rows]

    def get_prerequisites(
        self,
        course_code: str,
    ) -> list[dict]:
        """Retrieve direct prerequisites for a specific course."""

        query = """
            SELECT
                prerequisite.course_code,
                prerequisite.course_name
            FROM COURSE_PREREQUISITES AS cp
            JOIN COURSES AS prerequisite
                ON prerequisite.course_code = cp.prereq_code
            WHERE cp.course_code = ?
            ORDER BY prerequisite.course_code;
        """

        with SQLStore(self.db_path) as store:
            rows = store.fetch_all(query, (course_code,))

        return [dict(row) for row in rows]