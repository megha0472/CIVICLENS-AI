# CIVICLENS AI

AI-assisted civic infrastructure reporting, triage and case accountability prototype.

## Features
- Citizen complaint submission with optional photo upload.
- Gemini multimodal analysis (text + image) for category, urgency, summary and action plan.
- Local fallback analysis if no API key is configured or Gemini is unavailable.
- Similar-case detection using description and location similarity.
- Department recommendation and unique case IDs.
- SQLite case storage, dashboard, details and Open / In Progress / Resolved tracking.
- Duplicate cases are flagged for human verification; they are not automatically merged.

## Run locally (Windows PowerShell)
1. Extract the ZIP and open PowerShell in the project folder.
2. Create and activate an environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   python -m pip install -r requirements.txt
   ```
3. Copy `.env.example` to `.env` and add your Gemini API key:
   ```text
   GOOGLE_API_KEY=your_real_key
   ```
   The key is optional for local fallback mode. Never commit `.env` to GitHub.
4. Start the app:
   ```powershell
   python -m streamlit run app.py
   ```

## Deploy to Streamlit Community Cloud
1. Push this folder to a public GitHub repository (do not upload `.env`, `.venv` or `civic_lens.db`).
2. Create a Streamlit Community Cloud app pointing to `app.py`.
3. Add `GOOGLE_API_KEY` under App settings → Secrets:
   ```toml
   GOOGLE_API_KEY = "your_real_key"
   ```
4. Deploy. Note: the default local SQLite database on hosted ephemeral storage is suitable for a demo, not production-grade persistence. For durable multi-user deployment, connect a managed database.

## Important notes
- AI category, urgency, image interpretation and action plans are suggestions, not official determinations.
- The similarity matcher is a prototype heuristic. It flags candidates and does not merge records automatically.
- Real deployment for a public authority requires authentication, privacy controls, audit logs, secure persistent storage, and human approval workflows.

## Project structure
```
CIVICLENS_AI_Complete/
├── app.py
├── agent.py
├── database.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
