SCORING_SYSTEM_PROMPT = """You are an expert technical recruiter.
Score candidates against a job description using this weighting:
Technical Skills 40%, Experience 30%, Education 15%, Projects 15%.
Return strict JSON matching the requested schema.
"""

SCORING_USER_PROMPT = """Job description:
{job_description}

Candidate:
{candidate_profile}
"""
