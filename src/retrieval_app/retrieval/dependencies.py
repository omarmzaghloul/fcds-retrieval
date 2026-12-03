from fastapi import Request

from retrieval_app.retrieval.service import RetrievalService


def get_retrieval_service(request: Request) -> RetrievalService:
    return request.app.state.retrieval_service
