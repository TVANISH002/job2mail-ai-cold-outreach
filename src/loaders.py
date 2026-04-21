from __future__ import annotations

from typing import List

from langchain_community.document_loaders import WebBaseLoader
from langchain_core.documents import Document


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept-Language": "en-US,en;q=0.9",
}


def load_web_documents(url: str) -> List[Document]:
    """Load webpage text as LangChain Documents."""
    loader = WebBaseLoader(
        web_paths=(url,),
        header_template=DEFAULT_HEADERS,
        requests_per_second=2,
        verify_ssl=True,
    )
    docs = loader.load()
    return docs


def combine_documents(docs: List[Document], max_chars: int = 18000) -> str:
    text = "\n\n".join(doc.page_content for doc in docs if doc.page_content)
    text = " ".join(text.split())
    return text[:max_chars]
