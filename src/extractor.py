from __future__ import annotations

from textwrap import dedent

from langchain_core.prompts import ChatPromptTemplate

from src.llm import get_llm
from src.models import ExtractedJobs


def extract_jobs_from_text(page_text: str, source_url: str) -> ExtractedJobs:
    llm = get_llm(temperature=0)
    structured_llm = llm.with_structured_output(ExtractedJobs)

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                dedent(
                    """
                    You extract software and AI-related jobs from careers page text.
                    Return up to 5 distinct jobs.
                    If the page is not a careers page or no jobs are visible, return an empty jobs list.
                    Keep summaries concise and factual.
                    Always copy the source_url into each returned job.
                    """
                ).strip(),
            ),
            (
                "human",
                "Source URL: {source_url}\n\nCareers page text:\n{page_text}",
            ),
        ]
    )

    chain = prompt | structured_llm
    result = chain.invoke({"page_text": page_text, "source_url": source_url})

    for job in result.jobs:
        if not job.source_url:
            job.source_url = source_url

    return result
