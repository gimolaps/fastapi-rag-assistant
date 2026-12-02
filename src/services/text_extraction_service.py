from pypdf import PdfReader
from fastapi import HTTPException
from pathlib import Path


def text_extraction_by_path(file_path: str):
    if not Path(file_path).is_file():
        raise HTTPException(
            status_code=404,
            detail="File not found"
        )
    file_path = Path(file_path)
    file_name = file_path.name
    extension = file_path.suffix.lower()
    if extension not in {".txt", ".md", ".pdf"}:
        raise HTTPException(
            status_code=400,
            detail="File type is not supported for text extraction"
        )

    if extension == ".pdf":
        text_list = []
        if file_path.stat().st_size == 0:
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from this file"
            )
        pdf = PdfReader(file_path)
        pages_count = len(pdf.pages)
        for page in range(pages_count):
            page_text = pdf.pages[page].extract_text()
            if page_text is not None:
                text_list.append(page_text)
        file_text = "\n".join(text_list).strip()
        if not file_text:
            raise HTTPException(
                status_code=400,
                detail="No text could be extracted from this file"
            )

    if extension in {".txt", ".md"}:
        with open(file_path, "r", encoding="utf-8") as f:
            file_text = f.read().strip()
            if not file_text:
                raise HTTPException(
                    status_code=400,
                    detail="No text could be extracted from this file"
                )
            pages_count = 1

    return {
        "filename": file_name,
        "file_type": extension,
        "text_length": len(file_text),
        "pages_count": pages_count,
        "file_text": file_text
    }
