import json
import re
from typing import Any

from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from app.config import Settings
from app.models.schemas import CandidateExtraction
from app.prompts.extraction import EXTRACTION_SYSTEM_PROMPT, EXTRACTION_USER_PROMPT
from app.utils.json import parse_json_object
from app.utils.text import unique_clean


class LLMService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def _chat_model(self):
        if self.settings.ai_provider == "anthropic":
            if not self.settings.anthropic_api_key:
                return None
            return ChatAnthropic(model=self.settings.chat_model, api_key=self.settings.anthropic_api_key, temperature=0)
        if not self.settings.openai_api_key:
            return None
        return ChatOpenAI(model=self.settings.chat_model, api_key=self.settings.openai_api_key, temperature=0)

    def extract_candidate(self, resume_text: str) -> CandidateExtraction:
        model = self._chat_model()
        if model is None:
            return CandidateExtraction(**self._fallback_extract(resume_text))

        response = model.invoke(
            [
                SystemMessage(content=EXTRACTION_SYSTEM_PROMPT),
                HumanMessage(content=EXTRACTION_USER_PROMPT.format(resume_text=resume_text[:24000])),
            ]
        )
        parsed = parse_json_object(str(response.content))
        return CandidateExtraction(**parsed)

    def answer(self, system_prompt: str, user_prompt: str) -> str:
        model = self._chat_model()
        if model is None:
            return "LLM credentials are not configured. Retrieved context is available, but generative answering is disabled."
        response = model.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])
        return str(response.content)

    def json_answer(self, system_prompt: str, user_prompt: str) -> dict[str, Any]:
        model = self._chat_model()
        if model is None:
            return {}
        response = model.invoke([SystemMessage(content=system_prompt), HumanMessage(content=user_prompt)])
        return parse_json_object(str(response.content))

    def _fallback_extract(self, resume_text: str) -> dict[str, Any]:
        email = self._first_match(r"[\w.+-]+@[\w-]+\.[\w.-]+", resume_text)
        phone = self._first_match(r"(?:\+?\d[\d\s().-]{8,}\d)", resume_text)
        linkedin = self._first_match(r"https?://(?:www\.)?linkedin\.com/[^\s)]+", resume_text)
        github = self._first_match(r"https?://(?:www\.)?github\.com/[^\s)]+", resume_text)
        likely_name = next((line.strip() for line in resume_text.splitlines() if line.strip()), "")
        skills = self._known_skills(resume_text)
        years = self._first_match(r"(\d+(?:\.\d+)?)\+?\s+years?", resume_text, group=1)
        projects = self._section_items(resume_text, "projects")
        certifications = self._section_items(resume_text, "certifications")

        return {
            "full_name": likely_name[:120],
            "email": email,
            "phone": phone,
            "city": "",
            "country": "",
            "linkedin": linkedin,
            "github": github,
            "highest_degree": self._first_match(r"\b(B\.?Tech|M\.?Tech|BSc|MSc|MBA|PhD|Bachelor[^,\n]*|Master[^,\n]*)", resume_text),
            "college": "",
            "graduation_year": self._first_match(r"\b(19|20)\d{2}\b", resume_text),
            "years_of_experience": years,
            "current_company": "",
            "current_role": "",
            "skills": skills,
            "certifications": certifications,
            "projects": projects,
            "languages": [],
        }

    @staticmethod
    def _first_match(pattern: str, text: str, group: int = 0) -> str:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        return match.group(group).strip() if match else ""

    @staticmethod
    def _known_skills(text: str) -> list[str]:
        catalog = [
            "Python",
            "FastAPI",
            "Django",
            "Flask",
            "LangChain",
            "OpenAI",
            "Claude",
            "AWS",
            "Docker",
            "Kubernetes",
            "PostgreSQL",
            "pgvector",
            "SQL",
            "Pandas",
            "NumPy",
            "React",
            "TypeScript",
            "JavaScript",
            "Machine Learning",
            "NLP",
            "RAG",
            "GitHub",
        ]
        return [skill for skill in catalog if re.search(rf"\b{re.escape(skill)}\b", text, flags=re.IGNORECASE)]

    @staticmethod
    def _section_items(text: str, heading: str) -> list[str]:
        pattern = rf"{heading}\s*[:\n](.*?)(?:\n[A-Z][A-Za-z ]{{2,}}[:\n]|\Z)"
        match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
        if not match:
            return []
        raw_items = re.split(r"\n|•|-|\*", match.group(1))
        return unique_clean([item for item in raw_items if len(item.strip()) > 3])[:10]


def candidate_profile_json(candidate: Any) -> str:
    payload = {
        "id": str(candidate.id),
        "name": candidate.name,
        "email": candidate.email,
        "city": candidate.city,
        "country": candidate.country,
        "degree": candidate.degree,
        "college": candidate.college,
        "experience": candidate.experience,
        "current_company": candidate.current_company,
        "current_role": candidate.current_role,
        "skills": [skill.skill_name for skill in candidate.skills],
        "projects": [{"name": project.project_name, "description": project.description} for project in candidate.projects],
    }
    return json.dumps(payload, ensure_ascii=True)
