import json
import logging
from typing import Any

import httpx
from openai import AsyncOpenAI

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.provider = self.settings.llm_provider.lower()
        self.client = (
            AsyncOpenAI(api_key=self.settings.openai_api_key)
            if self.provider == "openai" and self.settings.openai_api_key
            else None
        )

    async def build_feedback(self, resume_text: str, skills: list[str], missing_skills: list[str]) -> dict[str, Any]:
        if self.provider == "ollama":
            return await self._ollama_feedback(resume_text, skills, missing_skills)

        if self.provider == "openai" and self.client:
            return await self._openai_feedback(resume_text, skills, missing_skills)

        return self._fallback_feedback(skills, missing_skills)

    async def _openai_feedback(
        self,
        resume_text: str,
        skills: list[str],
        missing_skills: list[str],
    ) -> dict[str, Any]:
        prompt = self._build_prompt(resume_text, skills, missing_skills)
        try:
            response = await self.client.chat.completions.create(
                model=self.settings.openai_model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are an experienced technical recruiter. Return strict JSON only.",
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                response_format={"type": "json_object"},
            )
            content = response.choices[0].message.content or "{}"
            data = json.loads(content)
            data["source"] = "openai"
            return data
        except Exception as exc:
            logger.warning("OpenAI request failed, fallback feedback will be used: %s", exc)
            return self._fallback_feedback(skills, missing_skills)

    async def _ollama_feedback(
        self,
        resume_text: str,
        skills: list[str],
        missing_skills: list[str],
    ) -> dict[str, Any]:
        prompt = self._build_prompt(resume_text, skills, missing_skills)
        payload = {
            "model": self.settings.ollama_model,
            "prompt": (
                "You are an experienced technical recruiter. "
                "Return strict JSON only, without markdown fences.\n\n"
                f"{prompt}"
            ),
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.2},
        }

        try:
            async with httpx.AsyncClient(base_url=self.settings.ollama_base_url, timeout=90) as client:
                response = await client.post("/api/generate", json=payload)
                response.raise_for_status()
                content = response.json().get("response", "{}")
            data = json.loads(content)
            data["source"] = "ollama"
            return data
        except Exception as exc:
            logger.warning("Ollama request failed, fallback feedback will be used: %s", exc)
            return self._fallback_feedback(skills, missing_skills)

    @staticmethod
    def _build_prompt(resume_text: str, skills: list[str], missing_skills: list[str]) -> str:
        return f"""
Analyze the resume and return JSON with keys:
strong_sides, weak_sides, recommendations, missing_skills.

Detected skills: {skills}
Missing skills: {missing_skills}

Resume:
{resume_text[:6000]}
"""

    @staticmethod
    def _fallback_feedback(skills: list[str], missing_skills: list[str]) -> dict[str, Any]:
        strong = [
            "Resume contains a visible technical skill set.",
            "Candidate profile can be matched with several engineering roles.",
        ]
        if skills:
            strong.insert(0, f"Strongest detected skills: {', '.join(skills[:5])}.")

        return {
            "strong_sides": strong,
            "weak_sides": [
                "Add measurable business impact for the most important projects.",
                "Make the target role clearer in the summary section.",
            ],
            "recommendations": [
                "Rewrite project bullets using action, technology and measurable result.",
                "Add links to GitHub, portfolio or deployed products.",
                "Group technical skills by category for faster recruiter screening.",
            ],
            "missing_skills": missing_skills,
            "source": "fallback",
        }
