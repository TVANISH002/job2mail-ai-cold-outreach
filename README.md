# Job2Mail — AI Cold Outreach Generator
![CI](https://github.com/TVANISH002/job2mail-ai-cold-outreach/actions/workflows/ci.yml/badge.svg)
Job2Mail is a Streamlit app that turns a company careers page into a personalized B2B cold email.

It uses:
- **LangChain WebBaseLoader** for page ingestion
- **Groq** for structured job extraction and email generation
- **ChromaDB** for semantic retrieval of relevant portfolio projects
- **Sentence Transformers** for embeddings
- **Streamlit** for the user interface

## What it does
1. Accepts a company careers page URL.
2. Loads the page using a LangChain web loader.
3. Extracts one or more software or AI-related job postings using a Groq LLM.
4. Retrieves the most relevant portfolio projects from ChromaDB.
5. Generates a personalized cold outreach email based on the selected role.

## Project Structure

```text
job2mail/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── data/
│   └── portfolio.csv
├── chroma_db/
└── src/
    ├── config.py
    ├── email_generator.py
    ├── extractor.py
    ├── llm.py
    ├── loaders.py
    ├── models.py
    ├── utils.py
    └── vectorstore.py
```

## Setup

### 1) Clone or unzip the project

```bash
cd job2mail
```

### 2) Create and activate a virtual environment

#### Windows (PowerShell)
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### macOS / Linux
```bash
python -m venv .venv
source .venv/bin/activate
```

### 3) Install dependencies

```bash
pip install -r requirements.txt
```

### 4) Create a `.env` file
Copy `.env.example` to `.env` and fill in your Groq API key.

```env
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=llama-3.3-70b-versatile
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### 5) Run the app

```bash
streamlit run app.py
```

## How to use
1. Paste a careers page URL.
2. Fill in the sender details in the sidebar.
3. Click **Generate cold email**.
4. Pick the extracted role.
5. Review the retrieved portfolio matches and generated email.

## Customization
### Replace the portfolio
Update `data/portfolio.csv` with your own projects. Keep these columns:
- `id`
- `project_name`
- `tagline`
- `description`
- `tech_stack`
- `github_url`
- `demo_url`
- `keywords`

### Change the Groq model
Edit `.env`:

```env
GROQ_MODEL=llama-3.3-70b-versatile
```

Recommended alternatives:
- `openai/gpt-oss-20b` for lower cost and very high speed
- `llama-3.1-8b-instant` for budget-friendly testing

## Known limitations
- General web loaders may pull noisy page text like menus and footer content.
- Some careers pages render heavily in JavaScript and may need a browser-based loader.
- Very large pages are truncated before extraction to keep prompts manageable.
- Retrieval quality depends on how strong your portfolio descriptions are.


