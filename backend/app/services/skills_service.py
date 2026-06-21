from collections import Counter
from dataclasses import dataclass


SKILL_CATALOG: dict[str, list[str]] = {
    "Python": ["python", "fastapi", "django", "flask", "pandas", "numpy"],
    "Machine Learning": ["machine learning", "ml", "scikit-learn", "sklearn", "classification", "nlp"],
    "Data": ["sql", "postgresql", "etl", "airflow", "spark", "tableau", "power bi"],
    "Frontend": ["javascript", "typescript", "react", "vue", "streamlit", "html", "css"],
    "DevOps": ["docker", "kubernetes", "ci/cd", "github actions", "linux", "aws"],
    "Leadership": ["mentoring", "architecture", "team lead", "stakeholder", "roadmap"],
}

JOB_LIBRARY: list[dict[str, object]] = [
    {
        "title": "Python Backend Developer",
        "required": ["python", "fastapi", "sql", "postgresql", "docker"],
        "description": "Build REST APIs and production integrations for data-heavy products.",
    },
    {
        "title": "Machine Learning Engineer",
        "required": ["python", "machine learning", "scikit-learn", "pandas", "docker"],
        "description": "Train, evaluate and deploy ML services for business workflows.",
    },
    {
        "title": "Data Analyst",
        "required": ["sql", "pandas", "tableau", "power bi", "statistics"],
        "description": "Analyze product metrics and turn raw data into decisions.",
    },
    {
        "title": "Full Stack Developer",
        "required": ["python", "javascript", "react", "fastapi", "docker"],
        "description": "Create user-facing applications with API backends.",
    },
]


@dataclass(frozen=True)
class SkillProfile:
    skills: list[str]
    missing_skills: list[str]
    profession: str
    score: float


class SkillsService:
    def analyze(self, text: str) -> SkillProfile:
        normalized = text.lower()
        found: list[str] = []
        category_hits: Counter[str] = Counter()

        for category, keywords in SKILL_CATALOG.items():
            for keyword in keywords:
                if keyword in normalized:
                    found.append(keyword)
                    category_hits[category] += 1

        skills = sorted({skill.title() if len(skill) > 3 else skill.upper() for skill in found})
        profession = self._infer_profession(category_hits)
        target_skills = self._target_skills_for_profession(profession)
        missing = sorted(skill for skill in target_skills if skill not in {item.lower() for item in found})
        score = min(100.0, 35.0 + len(found) * 6.5 + len(category_hits) * 5.0)
        return SkillProfile(skills=skills, missing_skills=missing[:8], profession=profession, score=round(score, 2))

    def recommend_jobs(self, skills: list[str]) -> list[dict[str, object]]:
        normalized_skills = {skill.lower() for skill in skills}
        recommendations: list[dict[str, object]] = []

        for job in JOB_LIBRARY:
            required = set(job["required"])
            matched = sorted(required.intersection(normalized_skills))
            match_percent = round(len(matched) / len(required) * 100, 2)
            recommendations.append(
                {
                    "title": job["title"],
                    "match_percent": match_percent,
                    "matched_skills": matched,
                    "missing_skills": sorted(required - normalized_skills),
                    "description": job["description"],
                }
            )

        return sorted(recommendations, key=lambda item: item["match_percent"], reverse=True)[:3]

    @staticmethod
    def _infer_profession(category_hits: Counter[str]) -> str:
        if not category_hits:
            return "General Specialist"
        top_category = category_hits.most_common(1)[0][0]
        return {
            "Python": "Backend Developer",
            "Machine Learning": "Machine Learning Engineer",
            "Data": "Data Specialist",
            "Frontend": "Frontend Developer",
            "DevOps": "DevOps Engineer",
            "Leadership": "Engineering Manager",
        }[top_category]

    @staticmethod
    def _target_skills_for_profession(profession: str) -> set[str]:
        matrix = {
            "Backend Developer": {"python", "fastapi", "sql", "postgresql", "docker", "testing"},
            "Machine Learning Engineer": {"python", "pandas", "numpy", "scikit-learn", "mlops", "docker"},
            "Data Specialist": {"sql", "pandas", "statistics", "tableau", "etl", "airflow"},
            "Frontend Developer": {"javascript", "typescript", "react", "testing", "css"},
            "DevOps Engineer": {"docker", "kubernetes", "linux", "ci/cd", "aws"},
            "Engineering Manager": {"mentoring", "architecture", "roadmap", "stakeholder", "hiring"},
        }
        return matrix.get(profession, {"communication", "business impact", "metrics", "portfolio"})

