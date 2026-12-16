import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from retrieval_app.course_retrieval.dependencies import get_course_service
from retrieval_app.course_retrieval.router import router
from retrieval_app.course_retrieval.schemas import CourseIntent
from retrieval_app.course_retrieval.service import CourseService


class FakeRepository:
    def __init__(self, prerequisites: list[dict]) -> None:
        self.catalog = [
            {
                "course_code": "02-24-03305",
                "course_name": "Computer Vision",
            }
        ]
        self.prerequisite_rows = prerequisites

    def get_course_catalog(self) -> list[dict]:
        return self.catalog

    def get_prerequisites(self, course_code: str) -> list[dict]:
        if course_code != "02-24-03305":
            raise AssertionError(f"Unexpected course code: {course_code}")
        return self.prerequisite_rows


class FakeLLM:
    def identify_course(self, query: str, catalog: list[dict]) -> CourseIntent:
        _ = query, catalog
        return CourseIntent(
            intent="get_prerequisites",
            course_code="02-24-03305",
        )


class CourseServiceTests(unittest.TestCase):
    def test_returns_database_records_without_answer_field(self) -> None:
        repository = FakeRepository(
            [
                {
                    "course_code": "02-24-00109",
                    "course_name": "Introduction to Artificial Intelligence",
                }
            ]
        )
        service = CourseService(repository, FakeLLM())
        app = FastAPI()
        app.include_router(router)
        app.dependency_overrides[get_course_service] = lambda: service

        with TestClient(app) as client:
            response = client.post(
                "/courses/prerequisites",
                json={
                    "query": "What are the prerequisites for Computer Vision?"
                },
            )

        self.assertEqual(
            response.json(),
            {
                "status": "answered",
                "course": {
                    "course_code": "02-24-03305",
                    "course_name": "Computer Vision",
                },
                "prerequisites": [
                    {
                        "course_code": "02-24-00109",
                        "course_name": "Introduction to Artificial Intelligence",
                    }
                ],
            },
        )

    def test_course_with_no_prerequisites_returns_empty_list(self) -> None:
        service = CourseService(FakeRepository([]), FakeLLM())

        response = service.get_prerequisites(
            "What are the prerequisites for Computer Vision?"
        )

        self.assertEqual(response.status, "answered")
        self.assertEqual(response.prerequisites, [])
        self.assertEqual(
            set(response.model_dump()),
            {"status", "course", "prerequisites"},
        )


if __name__ == "__main__":
    unittest.main()