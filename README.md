# AI-Powered Automated Content Generator

A beginner-friendly GenAI + Python + Streamlit project. It turns a transcript or audio file into a content pack:
- English blog post in Markdown
- SEO title and description
- Five key takeaways
- YouTube description
- X/Twitter, LinkedIn and Instagram posts
- Thumbnail concept (text idea only)
- Translation of the blog and takeaways into a selected language
- Saved output files

## 1. Requirements
- Python 3.10 or newer
- An OpenAI API key with API access and available billing/credits
- Internet connection

## 2. Setup on Windows PowerShell

Open PowerShell inside this project folder:

```powershell
py -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use this command for the current terminal only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

Install packages:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Add your API key

Copy `.env.example` to `.env` and replace the placeholder with your own key:

```text
OPENAI_API_KEY=your_real_api_key
```

Never upload `.env` to GitHub. The `.gitignore` file excludes it.

You can also paste the API key into the app's sidebar when it runs.

## 4. Run the project

```powershell
streamlit run app.py
```

A browser tab will open. Paste a transcript or upload an audio file, choose the translation language and click **Generate content pack**.

## 5. Project structure

```text
automated_content_generator/
│   app.py
│   requirements.txt
│   README.md
│   .env.example
│   .gitignore
└── outputs/
    └── .gitkeep
```

Generated files are saved in a new folder inside `outputs/` for each run.

## 6. Workflow

```text
Audio file ──> OpenAI audio transcription ──> Transcript
                                            │
Paste transcript ───────────────────────────┘
                                            │
                                      OpenAI text model
                                            │
             ┌──────────────────────────────┼─────────────────────────┐
             Blog + translation       SEO + takeaways        Social posts
             YouTube description      Thumbnail concept      JSON + files
```

## 7. Notes and limitations
- Audio transcription requires a supported audio format and an API account with access.
- Large audio files may need to be compressed or split before upload.
- The selected text model must be available to your API account.
- The app asks the model for JSON. If the response cannot be parsed, retry.
- AI output can contain mistakes. Review facts, names, links and translations before publishing.
- The app does not download audio from a YouTube URL. Use an audio file you have permission to use, or paste a transcript.
- It generates a thumbnail concept as text, not an actual thumbnail image.
- API calls may cost money. Check your account's current pricing and usage limits.

## 8. Suggested improvements for students
- Add a progress indicator and word count.
- Add support for more translation languages.
- Add editable output fields before download.
- Add PDF/DOCX export.
- Add a thumbnail image generation feature.
- Add user login and a database for saved projects.
