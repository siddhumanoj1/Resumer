CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS candidates (
    id UUID PRIMARY KEY,
    name TEXT,
    email TEXT UNIQUE,
    phone TEXT,
    city TEXT,
    country TEXT,
    linkedin TEXT,
    github TEXT,
    experience FLOAT,
    college TEXT,
    degree TEXT,
    graduation_year TEXT,
    current_company TEXT,
    current_role TEXT,
    resume_text TEXT NOT NULL,
    resume_score FLOAT DEFAULT 0,
    resume_status TEXT DEFAULT 'Parsed',
    recruiter_notes TEXT DEFAULT '',
    file_name TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS candidate_skills (
    id UUID PRIMARY KEY,
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    skill_name TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS candidate_projects (
    id UUID PRIMARY KEY,
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    project_name TEXT NOT NULL,
    description TEXT DEFAULT ''
);

CREATE TABLE IF NOT EXISTS resume_embeddings (
    id UUID PRIMARY KEY,
    candidate_id UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL DEFAULT 0,
    chunk_text TEXT NOT NULL,
    embedding vector(1536) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_candidate_skills_skill ON candidate_skills (LOWER(skill_name));
CREATE INDEX IF NOT EXISTS idx_resume_embeddings_vector ON resume_embeddings USING ivfflat (embedding vector_cosine_ops);
