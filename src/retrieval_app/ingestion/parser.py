import pymupdf
from google import genai
from google.genai import types

from retrieval_app.core.config import get_settings, Settings
from time import sleep


EXTRACTION_PROMPT = """Transcribe this document page image into Markdown.


- Preserve the all original text.
- Preserve headings, paragraphs, lists, and tables.
- Format article headings as: ### **مادة (1) عنوان المادة** if exists
- Some Articles can span multiple pages; include all text for each article in the Markdown.
- Ignore the recurring page fixed title, and logo.
- Do not summarize, translate, or invent content.
- Return only Markdown without surrounding code fences.
"""


def load_markdown(settings: Settings) -> str:
    if settings.markdown_path.exists():
        return settings.markdown_path.read_text(encoding="utf-8")


    pages = []

    with (
        pymupdf.open(settings.pdf_path) as doc,
        genai.Client(
            api_key=settings.gemini_api_key.get_secret_value(), 
            http_options=types.HttpOptions(timeout=120_000)
        ) as client,
    ):
        for number in range(settings.start_page, settings.end_page + 1):
            

            print(f"Processing page {number}...")

            image = doc[number - 1].get_pixmap(dpi=300)

            response = client.models.generate_content(
                model=settings.gemini_model,
                contents=[
                    EXTRACTION_PROMPT,
                    types.Part.from_bytes(
                        data=image.tobytes("png"),
                        mime_type="image/png",
                    ),
                ],
            )

            if not response.text:
                print(response.model_dump_json(indent=2))
                raise RuntimeError(f"Empty response for page {number}")

            pages.append(f"<!-- page: {number-1} -->\n\n{response.text.strip()}")
            sleep(10)

    markdown = "\n\n".join(pages)
    settings.markdown_path.write_text(markdown, encoding="utf-8")

    return markdown

