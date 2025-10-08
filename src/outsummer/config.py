from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    """Application configuration loaded from environment variables."""

    microsoft_token: str = Field("", alias="MICROSOFT_TOKEN")
    kayako_base_url: str = Field("", alias="KAYAKO_BASE_URL")
    kayako_api_key: str = Field("", alias="KAYAKO_API_KEY")
    kayako_api_secret: str = Field("", alias="KAYAKO_API_SECRET")
    openai_api_key: str = Field("", alias="OPENAI_API_KEY")
    helpdesk_domain: str = Field("@helpdesk", alias="HELPDESK_DOMAIN")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@dataclass
class DateRange:
    start: datetime
    end: datetime

    @classmethod
    def from_strings(cls, start: str, end: str) -> "DateRange":
        start_dt = datetime.fromisoformat(start)
        end_dt = datetime.fromisoformat(end)
        if start_dt > end_dt:
            raise ValueError("Start date must be before end date")
        return cls(start=start_dt, end=end_dt)

