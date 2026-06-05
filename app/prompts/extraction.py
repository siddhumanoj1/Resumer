EXTRACTION_SYSTEM_PROMPT = """You extract structured candidate information from resumes.
Return only valid JSON. Do not include markdown fences or commentary.
Use empty strings or empty arrays for missing data.
"""

EXTRACTION_USER_PROMPT = """Extract this schema exactly:
{
  "full_name": "",
  "email": "",
  "phone": "",
  "city": "",
  "country": "",
  "linkedin": "",
  "github": "",
  "highest_degree": "",
  "college": "",
  "graduation_year": "",
  "years_of_experience": "",
  "current_company": "",
  "current_role": "",
  "skills": [],
  "certifications": [],
  "projects": [],
  "languages": []
}

Resume text:
{resume_text}
"""
