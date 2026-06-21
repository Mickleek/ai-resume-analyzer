from collections.abc import Sequence
from typing import Any

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Analysis, History, StoredFile, User
from app.schemas.analysis import AnalysisCreate


class ResumeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_or_create_user(self, email: str | None, full_name: str | None = None) -> User | None:
        if not email:
            return None

        result = await self.session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if user:
            return user

        user = User(email=email, full_name=full_name)
        self.session.add(user)
        await self.session.flush()
        return user

    async def create_file(
        self,
        *,
        filename: str,
        content_type: str,
        storage_path: str,
        extracted_text: str,
    ) -> StoredFile:
        stored_file = StoredFile(
            filename=filename,
            content_type=content_type,
            storage_path=storage_path,
            extracted_text=extracted_text,
        )
        self.session.add(stored_file)
        await self.session.commit()
        await self.session.refresh(stored_file)
        return stored_file

    async def get_file(self, file_id: int) -> StoredFile | None:
        return await self.session.get(StoredFile, file_id)

    async def create_analysis(self, payload: AnalysisCreate) -> Analysis:
        analysis = Analysis(**payload.model_dump())
        self.session.add(analysis)
        await self.session.flush()
        self.session.add(
            History(
                analysis_id=analysis.id,
                action="analysis_created",
                payload={"level": analysis.level, "profession": analysis.profession, "score": analysis.score},
            )
        )
        await self.session.commit()
        await self.session.refresh(analysis)
        return analysis

    async def get_analysis(self, analysis_id: int) -> Analysis | None:
        return await self.session.get(Analysis, analysis_id)

    async def list_analyses(self, limit: int = 50, offset: int = 0) -> Sequence[Analysis]:
        result = await self.session.execute(
            select(Analysis).order_by(Analysis.created_at.desc()).limit(limit).offset(offset)
        )
        return result.scalars().all()

    async def list_history(self, limit: int = 50, offset: int = 0) -> Sequence[History]:
        result = await self.session.execute(
            select(History).order_by(History.created_at.desc()).limit(limit).offset(offset)
        )
        return result.scalars().all()

    async def add_history(self, analysis_id: int, action: str, payload: dict[str, Any]) -> History:
        history = History(analysis_id=analysis_id, action=action, payload=payload)
        self.session.add(history)
        await self.session.commit()
        await self.session.refresh(history)
        return history

    async def delete_analysis(self, analysis_id: int) -> bool:
        result = await self.session.execute(delete(Analysis).where(Analysis.id == analysis_id))
        await self.session.commit()
        return bool(result.rowcount)

