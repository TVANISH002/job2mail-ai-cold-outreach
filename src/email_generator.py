from __future__ import annotations

from textwrap import dedent
from typing import List

from langchain_core.prompts import ChatPromptTemplate

from src.llm import get_llm
from src.models import GeneratedEmail, JobPosting, PortfolioMatch, SenderProfile


def format_matches(matches: List[PortfolioMatch]) -> str:
    chunks = []
    for match in matches:
        chunks.append(
            dedent(
                f"""
                Rank: {match.similarity_rank}
                Project: {match.project_name}
                Tagline: {match.tagline}
                Description: {match.description}
                Tech Stack: {match.tech_stack}
                GitHub: {match.github_url}
                Demo: {match.demo_url}
                """
            ).strip()
        )
    return "\n\n".join(chunks)


def generate_cold_email(
    job: JobPosting,
    matches: List[PortfolioMatch],
    sender: SenderProfile,
    tone: str = "professional",
) -> GeneratedEmail:
    llm = get_llm(temperature=0.35)
    structured_llm = llm.with_structured_output(GeneratedEmail)

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                dedent(
                    """
                    You write concise, high-quality B2B cold emails.
                    Write a believable, personalized outreach email based on the job posting.
                    Requirements:
                    - Keep the body under 190 words.
                    - Do not sound spammy.
                    - Mention only 1-2 highly relevant portfolio examples.
                    - Focus on how the sender's company can help, not on applying for the role.
                    - End with a soft CTA.
                    - Return a short subject line and a clean body.
                    """
                ).strip(),
            ),
            (
                "human",
                dedent(
                    """
                    Sender profile:
                    - Name: {sender_name}
                    - Company: {sender_company}
                    - Role: {sender_role}
                    - Services: {services_summary}
                    - CTA: {call_to_action}

                    Target job:
                    - Company: {company}
                    - Role: {role}
                    - Location: {location}
                    - Experience: {experience}
                    - Summary: {summary}
                    - Skills: {skills}
                    - Responsibilities: {responsibilities}
                    - Source URL: {source_url}

                    Matching portfolio items:
                    {matches}

                    Tone: {tone}
                    """
                ).strip(),
            ),
        ]
    )

    chain = prompt | structured_llm
    return chain.invoke(
        {
            "sender_name": sender.sender_name,
            "sender_company": sender.sender_company,
            "sender_role": sender.sender_role,
            "services_summary": sender.services_summary,
            "call_to_action": sender.call_to_action,
            "company": job.company,
            "role": job.role,
            "location": job.location or "Not specified",
            "experience": job.experience or "Not specified",
            "summary": job.summary,
            "skills": ", ".join(job.skills),
            "responsibilities": ", ".join(job.responsibilities),
            "source_url": job.source_url,
            "matches": format_matches(matches),
            "tone": tone,
        }
    )
