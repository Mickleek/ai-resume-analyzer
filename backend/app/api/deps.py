from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from app.database.repositories import ResumeRepository
from app.database.session import get_session
from app.services.analysis_service import AnalysisService
from app.services.llm_service import LLMService
from app.services.parser_service import ParserService
from app.services.skills_service import SkillsService


async def get_repository(session: AsyncSession = Depends(get_session)) -> ResumeRepository:
    return ResumeRepository(session)


def get_parser_service() -> ParserService:
    return ParserService()


def get_skills_service() -> SkillsService:
    return SkillsService()


def get_llm_service() -> LLMService:
    return LLMService()


def get_analysis_service(
    repository: ResumeRepository = Depends(get_repository),
    skills_service: SkillsService = Depends(get_skills_service),
    llm_service: LLMService = Depends(get_llm_service),
) -> AnalysisService:
    return AnalysisService(repository, skills_service, llm_service)
