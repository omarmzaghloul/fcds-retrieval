from pathlib import Path

from retrieval_app.core.sql_store import SQLStore


class CoursePrerequisiteRepository:
    """Reads a course and its direct prerequisites in one database query."""

    def __init__(self, db_path: str | Path) -> None:
        self.db_path = Path(db_path)

    def get_course_with_prerequisites(
        self,
        course_code: str,
    ) -> tuple[dict[str, str], list[dict[str, str]]] | None:
        query = """
            SELECT
                course.course_code,
                course.course_name,
                prerequisite.course_code AS prerequisite_course_code,
                prerequisite.course_name AS prerequisite_course_name
            FROM COURSES AS course
            LEFT JOIN COURSE_PREREQUISITES AS cp
                ON cp.course_code = course.course_code
            LEFT JOIN COURSES AS prerequisite
                ON prerequisite.course_code = cp.prereq_code
            WHERE course.course_code = ?
            ORDER BY prerequisite.course_code;
        """

        with SQLStore(self.db_path) as store:
            rows = store.fetch_all(query, (course_code,))

        if not rows:
            return None

        course = {
            "course_code": rows[0]["course_code"],
            "course_name": rows[0]["course_name"],
        }
        prerequisites = [
            {
                "course_code": row["prerequisite_course_code"],
                "course_name": row["prerequisite_course_name"],
            }
            for row in rows
            if row["prerequisite_course_code"] is not None
        ]

        return course, prerequisites
