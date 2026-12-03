from typing import Annotated

from fastapi import APIRouter, Depends, Request

from retrieval_app.retrieval.dependencies import get_retrieval_service
from retrieval_app.retrieval.schemas import RetrievalRequest, RetrievalResponse
from retrieval_app.retrieval.service import RetrievalService


router = APIRouter()


@router.post("/retrieve", response_model=RetrievalResponse)
def retrieve(
    body: RetrievalRequest,
    request: Request,
    service: Annotated[RetrievalService, Depends(get_retrieval_service)],
) -> RetrievalResponse:
    top_k = body.top_k if body.top_k is not None else request.app.state.settings.top_k
    return RetrievalResponse(results=service.retrieve(body.query, top_k))
