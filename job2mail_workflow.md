# Job2Mail Workflow Diagram

```mermaid
flowchart LR

    subgraph Ingestion
        A[User Input<br/>Careers Page URL]
        B[LangChain Loader<br/>Web Ingestion]
    end

    subgraph Processing
        C[LLM Job Extraction<br/>Role, Skills, Summary]
        D[Embedding Generation<br/>Sentence Transformers]
    end

    subgraph Retrieval
        E[ChromaDB Vector Store<br/>In-Memory]
        F[Semantic Search<br/>Top-K Matching Projects]
    end

    subgraph Generation
        G[Groq LLM<br/>Cold Email Generation]
    end

    subgraph Output
        H[Streamlit UI<br/>Display Results]
    end

    A --> B --> C --> D --> E --> F --> G --> H
```
