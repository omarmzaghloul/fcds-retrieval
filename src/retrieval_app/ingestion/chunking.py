import re
from retrieval_app.core.schemas import Chunk


PAGE_MARKER = re.compile(r"<!-- page: (\d+) -->")
ARTICLE_HEADING = re.compile(r"^### \*\*مادة \((\d+)\)")

def chunk_articles(markdown: str) -> list[Chunk]:
    chunks: list[Chunk] = []
    article_number: int | None = None
    current_page: int | None = None
    lines: list[str] = []
    page_numbers: list[int] = []

    for line in markdown.splitlines():
        page_marker = PAGE_MARKER.fullmatch(line)
        if page_marker:
            current_page = int(page_marker.group(1))
            continue

        heading = ARTICLE_HEADING.match(line)
        if heading:
            if article_number is not None:
                chunks.append(
                    Chunk(
                        text="\n".join(lines).strip(),
                        article_number=article_number,
                        page_numbers=page_numbers,
                    )
                )
            article_number = int(heading.group(1))
            lines = []
            page_numbers = []

        if article_number is not None:
            lines.append(line)
            if (
                line.strip()
                and current_page is not None
                and current_page not in page_numbers
            ):
                page_numbers.append(current_page)

    if article_number is not None:
        chunks.append(
            Chunk(
                text="\n".join(lines).strip(),
                article_number=article_number,
                page_numbers=page_numbers,
            )
        )
    return chunks


