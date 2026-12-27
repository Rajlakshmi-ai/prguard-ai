# PRGuard AI

PRGuard AI is an automated pull-request review service for GitHub. It receives pull-request webhook events, reads the changed code, asks Google Gemini to identify meaningful issues, and posts concise review comments back on the pull request.

**Live service:** [https://prguard-ai.vercel.app](https://prguard-ai.vercel.app)

## Table of Contents

- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Requirements](#requirements)
- [Local Setup](#local-setup)
- [Environment Variables](#environment-variables)
- [Run the Application](#run-the-application)
- [Configure the GitHub Webhook](#configure-the-github-webhook)
- [API Endpoints](#api-endpoints)
- [Webhook Event Flow](#webhook-event-flow)
- [Security](#security)
- [Deployment](#deployment)
- [Troubleshooting](#troubleshooting)

## How It Works

1. A pull request is opened, updated, or reopened.
2. GitHub sends a `pull_request` webhook payload to `/webhook`.
3. FastAPI verifies the `X-Hub-Signature-256` webhook signature.
4. PRGuard queues a background review task.
5. The service requests the pull-request unified diff from the GitHub REST API.
6. Gemini analyzes the diff and returns a structured summary and code comments.
7. PRGuard posts a pull-request review to GitHub with optional inline comment positions.

## Architecture

```mermaid
flowchart LR
    A[GitHub Pull Request] -->|pull_request webhook| B[FastAPI /webhook]
    B -->|HMAC-SHA256 verification| C{Valid signature?}
    C -->|No| D[401 Unauthorized]
    C -->|Yes| E[Background review task]
    E --> F[GitHub API: fetch diff]
    F --> G[Gemini API: analyze diff]
    G --> H[Structured PR review]
    H --> I[GitHub API: post review comments]
```

## Features

- Automatically reviews newly opened, synchronized, or reopened pull requests.
- Fetches the unified pull-request diff from GitHub.
- Uses Gemini structured output to produce:
  - A two-sentence summary.
  - Inline comments.
  - Severity: `critical`, `warning`, or `suggestion`.
  - Category: `security`, `bug`, `performance`, or `style`.
  - An optional replacement-code suggestion.
- Verifies webhook signatures using HMAC-SHA256.
- Returns HTTP 401 for missing or invalid webhook signatures.
- Runs review processing in a FastAPI background task.
- Exposes a health-check endpoint for deployment monitoring.

## Technology Stack

| Area | Technology |
| --- | --- |
| API framework | Python, FastAPI |
| Web server | Uvicorn |
| AI analysis | Google Gemini API |
| GitHub integration | GitHub REST API and Webhooks |
| HTTP client | HTTPX |
| Configuration | Pydantic Settings |
| Structured AI output | Pydantic and Google GenAI |
| Deployment | Vercel |

## Project Structure

```text
prguard-ai/
├── backend/
│   ├── app/
│   │   ├── main.py          # FastAPI routes and background review flow
│   │   ├── config.py        # Environment variable configuration
│   │   ├── security.py      # GitHub webhook signature verification
│   │   ├── github_client.py # GitHub diff fetching and review posting
│   │   ├── reviewer.py      # Gemini prompt and structured review result
│   │   ├── ast_parser.py    # Reserved for source-code parsing
│   │   ├── worker.py        # Reserved for review worker processing
│   │   └── database.py      # Reserved for persistence
│   ├── .env.example
│   └── requirements.txt
├── frontend/                # Reserved for a future UI
├── .gitignore
└── README.md
```

Some modules are intentionally reserved for future persistence and worker-based processing. The current webhook application processes reviews directly through FastAPI background tasks.

## Requirements

- Python 3.11 or newer
- A GitHub personal access token with pull-request read and review-write access
- A Google Gemini API key
- A publicly accessible HTTPS URL for GitHub webhooks
- Internet access for GitHub and Gemini API calls

## Local Setup

1. Clone the repository:

```powershell
git clone https://github.com/Rajlakshmi-ai/prguard-ai.git
cd prguard-ai
```

2. Create a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

3. Install dependencies:

```powershell
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
```

4. Create the local environment file:

```powershell
Copy-Item backend/.env.example backend/.env
```

5. Fill in the values described in [Environment Variables](#environment-variables).

## Environment Variables

Create `backend/.env` using the following template:

```dotenv
GEMINI_API_KEY=your-gemini-api-key
GITHUB_TOKEN=your-github-personal-access-token
GITHUB_WEBHOOK_SECRET=your-random-webhook-secret
GITHUB_API_VERSION=2026-03-10
```

| Variable | Required | Purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | Yes | Allows PRGuard to call the Gemini API. |
| `GITHUB_TOKEN` | Yes | Reads pull-request diffs and creates pull-request reviews. |
| `GITHUB_WEBHOOK_SECRET` | Recommended | Verifies payloads delivered to `/webhook`. |
| `GITHUB_API_VERSION` | No | GitHub REST API version header. |

The repository Actions secrets do not directly replace local environment variables. GitHub reserves names beginning with `GITHUB_`, so the configured Actions names are:

| Actions secret | Local or application variable |
| --- | --- |
| `GEMINI_API_KEY` | `GEMINI_API_KEY` |
| `PRGUARD_GITHUB_TOKEN` | `GITHUB_TOKEN` |
| `PRGUARD_WEBHOOK_SECRET` | `GITHUB_WEBHOOK_SECRET` |

Keep the real secret values in `.env`, deployment environment settings, or GitHub Secrets. Never commit them.

## Run the Application

From the repository root:

```powershell
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Open:

- Health check: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- API documentation: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

For local webhook testing, expose the local server with an HTTPS tunnel and use the public HTTPS tunnel URL in GitHub.

## Configure the GitHub Webhook

In the GitHub repository:

1. Open **Settings**.
2. Select **Webhooks**.
3. Select **Add webhook**.
4. Set **Payload URL** to `https://YOUR-HOST/webhook`.
5. Set **Content type** to `application/json`.
6. Set **Secret** to the same value used for `GITHUB_WEBHOOK_SECRET`.
7. Select **Let me select individual events**.
8. Enable **Pull requests**.
9. Save the webhook.

GitHub sends the pull-request events `opened`, `synchronize`, and `reopened`. Other pull-request actions are acknowledged but ignored.

The current live webhook is configured at:

```text
https://prguard-ai.vercel.app/webhook
```

## API Endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/` | Returns service status and is suitable for health checks. |
| `POST` | `/webhook` | Receives GitHub pull-request webhook payloads. |

Example health response:

```json
{
  "status": "ok",
  "service": "PRGuard AI"
}
```

Example accepted pull-request response:

```json
{
  "status": "queued",
  "repo": "owner/repository",
  "pr_number": 42,
  "action": "opened"
}
```

## Webhook Event Flow

```text
Pull request opened or updated
            |
            v
GitHub sends signed POST request
            |
            v
FastAPI validates signature
            |
            v
Extract repository name and PR number
            |
            v
Add review work to FastAPI background tasks
            |
            v
Fetch unified diff from GitHub
            |
            v
Send diff to Gemini for structured analysis
            |
            v
Post summary and inline comments to the pull request
```

## Security

- Never commit `.env` or real API credentials.
- Webhook requests must include a valid `X-Hub-Signature-256` header.
- Signature validation uses `hmac.compare_digest` to avoid basic timing differences.
- GitHub and Gemini credentials should have only the permissions they require.
- Rotate a credential immediately if it is exposed or accidentally committed.
- Use HTTPS for public webhook endpoints.
- GitHub pull requests from forks do not receive repository Actions secrets; the webhook service uses its deployment credentials rather than workflow secrets.

## Deployment

The backend is deployed from this repository to Vercel at `https://prguard-ai.vercel.app`.

Configure the deployment platform with these environment variables:

- `GEMINI_API_KEY`
- `GITHUB_TOKEN`
- `GITHUB_WEBHOOK_SECRET`
- `GITHUB_API_VERSION` (optional)

After changing deployment credentials:

1. Redeploy the backend.
2. Verify `https://YOUR-HOST/` returns the health response.
3. Open or update a pull request.
4. Inspect GitHub webhook deliveries.
5. Check the deployed backend logs.

## Troubleshooting

### Webhook returns 401

- Confirm the GitHub webhook secret matches `GITHUB_WEBHOOK_SECRET`.
- Confirm the request includes `X-Hub-Signature-256`.
- Regenerate and update the webhook secret if it is uncertain.

### Reviews are not posted

- Confirm `GITHUB_TOKEN` can read pull requests and create reviews.
- Confirm `GEMINI_API_KEY` is valid.
- Check that the Gemini model is available.
- Check the deployment logs for diff-fetch or API errors.

### Health endpoint works but PR reviews fail

- Open GitHub **Settings > Webhooks > Recent deliveries**.
- Verify that the webhook delivery received an expected HTTP response.
- Confirm the repository and pull request are accessible to the GitHub token.

### Local `.env` is not loaded

PRGuard loads `.env` from the working directory specified in `backend/app/config.py`. Run Uvicorn from `backend/` or ensure the environment variables are exported.

## License

This project is licensed under the [MIT License](LICENSE).
