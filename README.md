
A Streamlit app that answers questions about an uploaded document using an open-source large language model, **Meta Llama 3.1 8B Instruct**, served through the Hugging Face Inference API.

## Features

- Upload a **PDF, TXT, HTML/HTM or DOCX** file
- Extracts the text automatically:
  - PDF: `pdfminer.six`
  - DOCX: `python-docx` (paragraphs and tables)
  - HTML: `beautifulsoup4` (scripts and styles removed)
  - TXT: read directly
- Sends the document text and your question to the model and shows the answer
- Very long documents are cut to the first 20,000 characters so they fit the model's input limit
- Clear warnings for a missing question or file, unreadable files, and failed model requests

## How it works

1. The user enters a question and uploads a file.
2. `read_file()` extracts the text based on the file extension.
3. The app builds a prompt containing the document and the question.
4. `InferenceClient.chat_completion()` sends the prompt to Llama 3.1 8B Instruct on Hugging Face.
5. The model's answer is displayed under **AI Answer**.

## Project structure

```
.
├── app.py              # Streamlit application
├── requirements.txt    # Python dependencies
├── README.md
└── .streamlit/
    └── secrets.toml    # Hugging Face token (local only, NOT committed)
```

## Requirements

```
streamlit
huggingface_hub
pdfminer.six
python-docx
beautifulsoup4
```

You also need a free Hugging Face account and an access token.

## Setup and run locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/<your-username>/<your-repo>.git
   cd <your-repo>
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Get a Hugging Face token**
   - Go to huggingface.co → Settings → Access Tokens → create a token (Read access is enough).
   - Open the model page `meta-llama/Llama-3.1-8B-Instruct` and accept its license with the same account.

4. **Add the token as a secret.** Create `.streamlit/secrets.toml`:
   ```toml
   HF_TOKEN = "hf_your_token_here"
   ```
   Add `.streamlit/secrets.toml` to `.gitignore` so the token is never pushed to GitHub.

5. **Run the app**
   ```bash
   streamlit run app.py
   ```
   It opens at http://localhost:8501.

## Deploy to Streamlit Community Cloud

1. Push `app.py`, `requirements.txt` and `README.md` to a GitHub repository (do **not** push `secrets.toml`).
2. Go to share.streamlit.io and sign in with GitHub.
3. Click **New app**, then select the repository, the branch and `app.py` as the main file.
4. Open **Advanced settings → Secrets** (or **Settings → Secrets** after deploying) and add:
   ```toml
   HF_TOKEN = "hf_your_token_here"
   ```
5. Click **Deploy**. The app gets a public `*.streamlit.app` URL.

## Usage

1. Type a question in **Enter your question**.
2. Upload a PDF, TXT, HTML or DOCX file.
3. Click **Submit**.
4. Read the response under **AI Answer**.

## Troubleshooting

| Problem | Fix |
|---|---|
| `KeyError: 'HF_TOKEN'` | The secret is missing. Add it to `.streamlit/secrets.toml` (local) or the app's Secrets (cloud). |
| 401 / 403 error | The token is invalid, or the model license hasn't been accepted on Hugging Face. |
| "Model not supported" | The model isn't currently available on the free inference API. Change `MODEL` in `app.py` to another instruct model. |
| "No text could be read" | The PDF is probably scanned images. Use a text-based PDF. |
| Rate-limit error | The free tier has usage limits. Wait a few minutes and try again. |

## Notes

- Uses an **open-source** model (Llama 3.1) hosted by Hugging Face, because Streamlit Cloud can't run a local Ollama server.
- The app sends the uploaded document text to the Hugging Face API, so don't upload confidential files.
