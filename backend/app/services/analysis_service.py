from fastapi import HTTPException, status

from app.database.repositories import ResumeRepository
from app.ml.model import classifier
from app.schemas.analysis import AnalysisCreate, AnalysisRequest
from app.services.llm_service import LLMService
from app.services.skills_service import SkillsService


class AnalysisService:
    def __init__(
        self,
        repository: ResumeRepository,
        skills_service: SkillsService,
        llm_service: LLMService,
    ) -> None:
        self.repository = repository
        self.skills_service = skills_service
        self.llm_service = llm_service

    async def analyze_resume(self, request: AnalysisRequest):
        text = request.text
        file_id = request.file_id

        if file_id:
            stored_file = await self.repository.get_file(file_id)
            if not stored_file:
                raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
            text = stored_file.extracted_text

        if not text:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Resume text is required")

        user = await self.repository.get_or_create_user(request.user_email, request.user_full_name)
        skill_profile = self.skills_service.analyze(text)
        level, confidence = classifier.predict(text)
        recommendations = self.skills_service.recommend_jobs(skill_profile.skills)
        llm_feedback = await self.llm_service.build_feedback(
            resume_text=text,
            skills=skill_profile.skills,
            missing_skills=skill_profile.missing_skills,
        )

        summary = (
            f"{skill_profile.profession}, predicted level: {level} "
            f"(ML confidence: {round(confidence * 100, 2)}%)."
        )
        score = round((skill_profile.score * 0.75) + (confidence * 25), 2)

        payload = AnalysisCreate(
            user_id=user.id if user else None,
            file_id=file_id,
            candidate_name=request.candidate_name or self._extract_candidate_name(text),
            profession=skill_profile.profession,
            level=level,
            score=score,
            summary=summary,
            skills=skill_profile.skills,
            missing_skills=skill_profile.missing_skills,
            recommended_jobs=recommendations,
            llm_feedback=llm_feedback,
        )
        return await self.repository.create_analysis(payload)

    @staticmethod
    def _extract_candidate_name(text: str) -> str | None:
        first_line = next((line.strip() for line in text.splitlines() if line.strip()), None)
        if first_line and 2 <= len(first_line.split()) <= 4 and len(first_line) <= 80:
            return first_line
        return None

