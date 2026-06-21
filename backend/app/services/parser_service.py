from io import BytesIO
from pathlib import Path
from uuid import uuid4

from docx import Document
from fastapi import HTTPException, UploadFile, status
from pypdf import PdfReader

from app.core.config import get_settings


class ParserService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.settings.upload_dir.mkdir(parents=True, exist_ok=True)

    async def extract_and_store(self, file: UploadFile) -> tuple[str, str]:
        content = await file.read()
        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")

        suffix = Path(file.filename or "resume").suffix.lower()
        if suffix not in {".pdf", ".docx"}:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Only PDF and DOCX files are supported",
            )

        storage_path = self.settings.upload_dir / f"{uuid4().hex}{suffix}"
        storage_path.write_bytes(content)

        if suffix == ".pdf":
            text = self._extract_pdf(content)
        else:
            text = self._extract_docx(content)

        text = self._normalize_text(text)
        if len(text) < 50:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Could not extract enough resume text from the file",
            )
        return text, str(storage_path)

    @staticmethod
    def _extract_pdf(content: bytes) -> str:
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    @staticmethod
    def _extract_docx(content: bytes) -> str:
        document = Document(BytesIO(content))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)

    @staticmethod
    def _normalize_text(text: str) -> str:
        return "\n".join(line.strip() for line in text.splitlines() if line.strip())

