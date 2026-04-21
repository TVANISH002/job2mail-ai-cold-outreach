from __future__ import annotations

from typing import List, Optional
from pydantic import BaseModel, Field


class JobPosting(BaseModel):
    company: str = Field(default="Unknown Company")
    role: str = Field(default="Unknown Role")
    location: Optional[str] = None
    experience: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    responsibilities: List[str] = Field(default_factory=list)
    summary: str = Field(default="")
    source_url: str = Field(default="")


class ExtractedJobs(BaseModel):
    jobs: List[JobPosting] = Field(default_factory=list)


class SenderProfile(BaseModel):
    sender_name: str = Field(default="Mohan")
    sender_company: str = Field(default="Atliq")
    sender_role: str = Field(default="Business Development Executive")
    services_summary: str = Field(
        default=(
            "We help companies accelerate delivery through AI engineering, "
            "software development, and data-driven product execution."
        )
    )
    call_to_action: str = Field(
        default="Would you be open to a short 15-minute conversation next week?"
    )


class PortfolioMatch(BaseModel):
    project_name: str
    tagline: str
    description: str
    tech_stack: str
    github_url: str
    demo_url: str
    similarity_rank: int


class GeneratedEmail(BaseModel):
    subject: str
    body: str
