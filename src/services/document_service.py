from fastapi import HTTPException

from src.config import UPLOAD_DIR


async def document_service_file_upload(file):
    file_name = file.filename
    file_path = UPLOAD_DIR / file_name
    extension = file_path.suffix.lower()
    context = await file.read()

    if extension not in {".txt", ".md", ".pdf"}:
        raise HTTPException(
            status_code=400,
            detail="File type is not supported"
        )

    if len(context) == 0:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    with open(file_path, "wb") as f:
        f.write(context)

    return {
        "file_name": file_name,
        "file_path": str(file_path),
        "status": "uploaded"
    }
