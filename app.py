import streamlit as st
from huggingface_hub import InferenceClient
from pdfminer.high_level import extract_text as extract_pdf_text
from docx import Document
from bs4 import BeautifulSoup

MODEL = "meta-llama/Llama-3.1-8B-Instruct"
MAX_CHARS = 20000  # keep long documents within the model's input limit

client = InferenceClient(token=st.secrets["HF_TOKEN"])

st.title("Document Q&A (open-source model)")

question = st.text_input("Enter your question:")
file = st.file_uploader(
    "Upload attachment:",
    type=["pdf", "txt", "html", "htm", "docx"],
)


def read_file(uploaded):
    """Return the text content of an uploaded PDF, TXT, HTML or DOCX file."""
    name = uploaded.name.lower()

    if name.endswith(".pdf"):
        return extract_pdf_text(uploaded)

    if name.endswith(".txt"):
        return uploaded.read().decode("utf-8", errors="ignore")

    if name.endswith((".html", ".htm")):
        html = uploaded.read().decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style"]):
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)

    if name.endswith(".docx"):
        doc = Document(uploaded)
        paragraphs = [p.text for p in doc.paragraphs]
        for table in doc.tables:
            for row in table.rows:
                paragraphs.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(paragraphs)

    return ""


if st.button("Submit"):
    if not question.strip():
        st.warning("Please enter a question.")
    elif file is None:
        st.warning("Please upload a file.")
    else:
        with st.spinner("Reading the document..."):
            text = read_file(file).strip()

        if text:
            if len(text) > MAX_CHARS:
                st.info(f"Document is long, so only the first {MAX_CHARS:,} characters are used.")
                text = text[:MAX_CHARS]
            prompt = (
                "Answer the question using the document below.\n\n"
                f"Document:\n{text}\n\n"
                f"Question: {question}"
            )
        else:
            st.warning("No text could be read from the file, so answering without it.")
            prompt = question

        try:
            with st.spinner("Thinking..."):
                resp = client.chat_completion(
                    model=MODEL,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=500,
                )
            st.subheader("AI Answer")
            st.write(resp.choices[0].message.content)
        except Exception as e:
            st.error(f"The model request failed: {e}")
