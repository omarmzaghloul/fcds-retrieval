from pydantic import BaseModel


class Chunk(BaseModel):
    text: str
    article_number: int
    page_numbers: list[int]
