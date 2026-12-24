import sqlite3
import tempfile
import unittest
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from retrieval_app.course_retrieval_nollm.dependencies import (
    get_course_prerequisite_service,
)
from retrieval_app.course_retrieval_nollm.repository import (
    CoursePrerequisiteRepository,
)
from retrieval_app.course_retrieval_nollm.router import router
from retrieval_app.course_retrieval_nollm.service import (
    CoursePrerequisiteService,
)


class CoursePrerequisiteEndpointTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        database_path = Path(self.temp_directory.name) / "courses.sqlite3"
        connection = sqlite3.connect(database_path)
        connection.executescript(
            """
            CREATE TABLE COURSES (
                course_code TEXT PRIMARY KEY,
                course_name TEXT NOT NULL
            );
            CREATE TABLE COURSE_PREREQUISITES (
                course_code TEXT NOT NULL,
                prereq_code TEXT NOT NULL,
                PRIMARY KEY (course_code, prereq_code)
            );

            INSERT INTO COURSES VALUES
                ('02-24-01405', 'Social Data Analytics'),
                ('02-24-03305', 'Computer Vision'),
                ('02-24-00101', 'Linear Algebra'),
                ('02-24-00201', 'Probability and Statistics II'),
                ('02-24-00205', 'Machine Learning'),
                ('02-24-01402', 'Introduction to Social Networks'),
                ('02-24-00109', 'Introduction to Artificial Intelligence'),
                ('02-00-00001', 'Critical Thinking');

            INSERT INTO COURSE_PREREQUISITES VALUES
                ('02-24-01405', '02-24-00101'),
                ('02-24-01405', '02-24-00201'),
                ('02-24-01405', '02-24-00205'),
                ('02-24-01405', '02-24-01402'),
                ('02-24-03305', '02-24-00109');
            """
        )
        connection.close()

        service = CoursePrerequisiteService(
            CoursePrerequisiteRepository(database_path)
        )
        self.app = FastAPI()
        self.app.include_router(router)
        self.app.dependency_overrides[
            get_course_prerequisite_service
        ] = lambda: service
        self.client = TestClient(self.app)

    def tearDown(self) -> None:
        self.client.close()
        self.temp_directory.cleanup()

    def test_course_with_multiple_prerequisites(self) -> None:
        response = self.client.post(
            "/courses/prerequisites/nollm",
            json={"course_code": "02-24-01405"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "status": "answered",
                "course": {
                    "course_code": "02-24-01405",
                    "course_name": "Social Data Analytics",
                },
                "prerequisites": [
                    {
                        "course_code": "02-24-00101",
                        "course_name": "Linear Algebra",
                    },
                    {
                        "course_code": "02-24-00201",
                        "course_name": "Probability and Statistics II",
                    },
                    {
                        "course_code": "02-24-00205",
                        "course_name": "Machine Learning",
                    },
                    {
                        "course_code": "02-24-01402",
                        "course_name": "Introduction to Social Networks",
                    },
                ],
            },
        )

    def test_course_with_one_prerequisite(self) -> None:
        response = self.client.post(
            "/courses/prerequisites/nollm",
            json={"course_code": "02-24-03305"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json()["prerequisites"],
            [
                {
                    "course_code": "02-24-00109",
                    "course_name": "Introduction to Artificial Intelligence",
                }
            ],
        )

    def test_course_without_prerequisites_returns_empty_list(self) -> None:
        response = self.client.post(
            "/courses/prerequisites/nollm",
            json={"course_code": "02-00-00001"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["prerequisites"], [])

    def test_unknown_course_code_returns_not_found(self) -> None:
        response = self.client.post(
            "/courses/prerequisites/nollm",
            json={"course_code": "99-99-99999"},
        )

        self.assertEqual(response.status_code, 404)

    def test_empty_course_code_is_rejected(self) -> None:
        response = self.client.post(
            "/courses/prerequisites/nollm",
            json={"course_code": "   "},
        )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
