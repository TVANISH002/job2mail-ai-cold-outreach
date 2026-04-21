from __future__ import annotations

from pathlib import Path
from typing import List

import pandas as pd
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from src.config import settings
from src.models import JobPosting, PortfolioMatch


def get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(model_name=settings.embedding_model)


def build_portfolio_documents(csv_path: str) -> List[Document]:
    df = pd.read_csv(csv_path)
    documents: List[Document] = []

    for _, row in df.iterrows():
        text = (
            f"Project: {row['project_name']}\n"
            f"Tagline: {row['tagline']}\n"
            f"Description: {row['description']}\n"
            f"Tech Stack: {row['tech_stack']}\n"
            f"Keywords: {row['keywords']}\n"
            f"GitHub: {row['github_url']}\n"
            f"Demo: {row['demo_url']}"
        )
        metadata = {
            "id": str(row["id"]),
            "project_name": row["project_name"],
            "tagline": row["tagline"],
            "description": row["description"],
            "tech_stack": row["tech_stack"],
            "github_url": row["github_url"],
            "demo_url": row["demo_url"],
        }
        documents.append(Document(page_content=text, metadata=metadata))

    return documents


def get_or_create_vectorstore(csv_path: str, persist_directory: str) -> Chroma:
    persist_path = Path(persist_directory)
    persist_path.mkdir(parents=True, exist_ok=True)

    embeddings = get_embeddings()
    vectorstore = Chroma(
        collection_name="portfolio_projects",
        embedding_function=embeddings,
        persist_directory=str(persist_path),
    )

    count = vectorstore._collection.count()
    if count == 0:
        docs = build_portfolio_documents(csv_path)
        vectorstore.add_documents(docs)

    return vectorstore


def retrieve_matching_projects(
    vectorstore: Chroma, job: JobPosting, k: int = 3
) -> List[PortfolioMatch]:
    query = " ".join(
        [
            job.role,
            job.summary,
            " ".join(job.skills),
            " ".join(job.responsibilities),
        ]
    ).strip()

    results = vectorstore.similarity_search(query=query, k=k)
    matches: List[PortfolioMatch] = []

    for idx, doc in enumerate(results, start=1):
        md = doc.metadata
        matches.append(
            PortfolioMatch(
                project_name=md.get("project_name", ""),
                tagline=md.get("tagline", ""),
                description=md.get("description", ""),
                tech_stack=md.get("tech_stack", ""),
                github_url=md.get("github_url", ""),
                demo_url=md.get("demo_url", ""),
                similarity_rank=idx,
            )
        )

    return matches
