# PRGuard AI

An automated GitHub Pull Request review agent powered by **FastAPI**, **Google Gemini**, and **GitHub Webhooks**. Whenever a pull request is opened or updated, PRGuard AI listens for the webhook event, analyzes the changes, and posts structured code review feedback directly on the PR.

**Live Backend:** [https://prguard-ai.vercel.app](https://prguard-ai.vercel.app)

## Features

- **Automated PR Reviews:** Triggers on GitHub `pull_request` webhook events.
- **AI-Powered Analysis:** Uses the Gemini API to review diffs and generate actionable feedback.
- **Secure Webhook Verification:** Validates incoming GitHub payloads using `GITHUB_WEBHOOK_SECRET` or `PRGUARD_WEBHOOK_SECRET`.
- **Serverless Ready:** Deployed on Vercel with FastAPI.

## Tech Stack

- **Backend:** Python, FastAPI
- **AI:** Google Gemini API
- **Integration:** GitHub REST API & Webhooks
- **Deployment:** Vercel

## Project Structure

```text
prguard-ai/
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app & webhook endpoint
│   │   ├── config.py         # Environment & app configuration
│   │   ├── security.py       # Webhook signature verification
│   │   ├── github_client.py  # GitHub API integration
│   │   ├── reviewer.py       # Gemini review generation logic
│   │   ├── ast_parser.py     # Code parsing utilities
│   │   ├── worker.py         # Review processing workflow
│   │   └── database.py       # Database utilities
│   ├── .env.example
│   └── requirements.txt
└── README.md
```

## Local Setup

1. Copy `backend/.env.example` to `backend/.env`.
2. Add `GEMINI_API_KEY`, `GITHUB_TOKEN`, and `GITHUB_WEBHOOK_SECRET`.
3. Install dependencies:

```powershell
python -m pip install -r backend/requirements.txt
```

4. Start the API:

```powershell
cd backend
python -m uvicorn app.main:app --reload
```

The health endpoint is at `http://127.0.0.1:8000/`, and the webhook endpoint is `POST /webhook`.

## GitHub Repository Secrets

Configure these under **Settings > Secrets and variables > Actions**:

- `GEMINI_API_KEY`
- `PRGUARD_GITHUB_TOKEN`
- `PRGUARD_WEBHOOK_SECRET`

GitHub reserves names beginning with `GITHUB_`, so the GitHub PAT and webhook secret use the `PRGUARD_` names in Actions.
