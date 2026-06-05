from typing import Any

import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

from app.config import Settings
from app.models.candidate import Candidate


SHEET_COLUMNS = [
    "Candidate ID",
    "Name",
    "Email",
    "Phone",
    "City",
    "Country",
    "LinkedIn",
    "GitHub",
    "Highest Degree",
    "College",
    "Graduation Year",
    "Years Experience",
    "Current Company",
    "Current Role",
    "Skills",
    "Certifications",
    "Projects",
    "Languages",
    "Resume Score",
    "Resume Status",
    "Recruiter Notes",
    "Upload Date",
]


class GoogleSheetsService:
    def __init__(self, settings: Settings):
        self.settings = settings

    def enabled(self) -> bool:
        return bool(self.settings.google_sheet_id and self.settings.google_credentials_path)

    def update_google_sheet(self, candidate: Candidate, extracted: dict[str, Any]) -> bool:
        if not self.enabled():
            return False

        scopes = ["https://www.googleapis.com/auth/spreadsheets"]
        credentials = Credentials.from_service_account_file(str(self.settings.google_credentials_path), scopes=scopes)
        client = gspread.authorize(credentials)
        spreadsheet = client.open_by_key(self.settings.google_sheet_id)
        worksheet = self._worksheet(spreadsheet)
        self._ensure_header(worksheet)

        row = self._candidate_row(candidate, extracted)
        dataframe = pd.DataFrame([row], columns=SHEET_COLUMNS)
        worksheet.append_row(dataframe.iloc[0].fillna("").tolist(), value_input_option="USER_ENTERED")
        return True

    def _worksheet(self, spreadsheet: gspread.Spreadsheet) -> gspread.Worksheet:
        try:
            return spreadsheet.worksheet(self.settings.google_sheet_name)
        except gspread.WorksheetNotFound:
            return spreadsheet.add_worksheet(title=self.settings.google_sheet_name, rows=1000, cols=len(SHEET_COLUMNS))

    @staticmethod
    def _ensure_header(worksheet: gspread.Worksheet) -> None:
        first_row = worksheet.row_values(1)
        if first_row != SHEET_COLUMNS:
            worksheet.update(values=[SHEET_COLUMNS], range_name="A1")

    @staticmethod
    def _candidate_row(candidate: Candidate, extracted: dict[str, Any]) -> list[Any]:
        return [
            str(candidate.id),
            candidate.name,
            candidate.email,
            candidate.phone,
            candidate.city,
            candidate.country,
            candidate.linkedin,
            candidate.github,
            candidate.degree,
            candidate.college,
            candidate.graduation_year,
            candidate.experience,
            candidate.current_company,
            candidate.current_role,
            ", ".join(skill.skill_name for skill in candidate.skills),
            ", ".join(extracted.get("certifications", [])),
            "; ".join(project.project_name for project in candidate.projects),
            ", ".join(extracted.get("languages", [])),
            candidate.resume_score,
            candidate.resume_status,
            candidate.recruiter_notes,
            candidate.created_at.isoformat() if candidate.created_at else "",
        ]
