from __future__ import annotations

import traceback
from pathlib import Path

import streamlit as st

from src.config import settings
from src.email_generator import generate_cold_email
from src.extractor import extract_jobs_from_text
from src.loaders import combine_documents, load_web_documents
from src.models import SenderProfile
from src.vectorstore import get_or_create_vectorstore, retrieve_matching_projects

st.set_page_config(page_title="Job2Mail", page_icon="📧", layout="wide")

st.title("📧 Job2Mail — AI Cold Outreach Generator")
st.caption(
    "Paste a careers page URL, extract jobs with LangChain loaders, retrieve matching portfolio projects from ChromaDB, and generate a personalized cold email using Groq."
)

with st.sidebar:
    st.header("Sender Profile")
    sender_name = st.text_input("Sender name", value="Mohan")
    sender_company = st.text_input("Sender company", value="Atliq")
    sender_role = st.text_input("Sender role", value="Business Development Executive")
    services_summary = st.text_area(
        "Services summary",
        value=(
            "We help companies accelerate product delivery with AI engineering, "
            "LLM applications, data systems, and full-stack software development support."
        ),
        height=120,
    )
    cta = st.text_input(
        "Call to action",
        value="Would you be open to a short 15-minute conversation next week?",
    )
    tone = st.selectbox(
        "Email tone",
        options=["professional", "concise", "consultative", "friendly"],
        index=0,
    )
    top_k = st.slider("Number of portfolio matches", min_value=1, max_value=5, value=3)

url = st.text_input(
    "Careers page URL",
    placeholder="https://company.com/careers",
)

run = st.button("Generate cold email", type="primary")

if run:
    if not url.strip():
        st.error("Please enter a careers page URL.")
        st.stop()

    try:
        with st.spinner("Loading portfolio index..."):
            vectorstore = get_or_create_vectorstore(
                csv_path=settings.portfolio_path,
                persist_directory=settings.chroma_dir,
            )

        with st.spinner("Loading careers page with LangChain loader..."):
            docs = load_web_documents(url.strip())
            page_text = combine_documents(docs)

        with st.expander("Preview loaded page text", expanded=False):
            st.write(page_text[:4000] + ("..." if len(page_text) > 4000 else ""))

        with st.spinner("Extracting jobs with Groq..."):
            extracted = extract_jobs_from_text(page_text=page_text, source_url=url.strip())

        if not extracted.jobs:
            st.warning("No jobs were extracted from the page. Try another careers page or a more direct job URL.")
            st.stop()

        sender = SenderProfile(
            sender_name=sender_name,
            sender_company=sender_company,
            sender_role=sender_role,
            services_summary=services_summary,
            call_to_action=cta,
        )

        st.subheader("Extracted Jobs")
        selected_role = st.selectbox(
            "Choose a job to personalize the email for",
            options=list(range(len(extracted.jobs))),
            format_func=lambda i: f"{extracted.jobs[i].company} — {extracted.jobs[i].role}",
        )

        job = extracted.jobs[selected_role]

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"**Company:** {job.company}")
            st.markdown(f"**Role:** {job.role}")
            st.markdown(f"**Location:** {job.location or 'Not specified'}")
            st.markdown(f"**Experience:** {job.experience or 'Not specified'}")
        with col2:
            st.markdown("**Skills**")
            if job.skills:
                for item in job.skills:
                    st.markdown(f"- {item}")
            else:
                st.write("No skills extracted")

        st.markdown("**Summary**")
        st.write(job.summary or "No summary extracted")

        st.markdown("**Responsibilities**")
        if job.responsibilities:
            for item in job.responsibilities:
                st.markdown(f"- {item}")
        else:
            st.write("No responsibilities extracted")

        with st.spinner("Retrieving matching portfolio items from ChromaDB..."):
            matches = retrieve_matching_projects(vectorstore=vectorstore, job=job, k=top_k)

        st.subheader("Retrieved Portfolio Matches")
        for match in matches:
            with st.container(border=True):
                st.markdown(f"**#{match.similarity_rank} — {match.project_name}**")
                st.write(match.tagline)
                st.write(match.description)
                st.caption(f"Tech Stack: {match.tech_stack}")
                st.markdown(f"[GitHub]({match.github_url}) | [Demo]({match.demo_url})")

        with st.spinner("Generating cold email with Groq..."):
            email = generate_cold_email(job=job, matches=matches, sender=sender, tone=tone)

        st.subheader("Generated Cold Email")
        st.markdown(f"**Subject:** {email.subject}")
        st.text_area("Email body", value=email.body, height=260)

        mailto_link = (
            f"mailto:?subject={email.subject.replace(' ', '%20')}&body={email.body.replace(' ', '%20').replace(chr(10), '%0A')}"
        )
        st.link_button("Open in email client", mailto_link)

    except Exception as exc:
        st.error(f"Something went wrong: {exc}")
        with st.expander("Debug traceback"):
            st.code(traceback.format_exc())

st.markdown("---")
st.markdown(
    "**Tips:** Start with direct job listing URLs for cleaner extraction. For production use, add domain-specific loaders, retry logic, and richer portfolio data."
)
