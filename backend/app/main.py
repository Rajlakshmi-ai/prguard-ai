import logging
from fastapi import FastAPI, Request, Header, BackgroundTasks
from app.config import settings
from app.security import verify_github_signature
from app.github_client import fetch_pr_diff, post_pr_review
from app.reviewer import analyze_diff

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="PRGuard AI", version="0.1.0")


async def process_pr_review(repo_full_name: str, pr_number: int) -> None:
    """Background task: fetch PR diff, run Gemini review, and post back to GitHub."""
    try:
        logger.info(f"Fetching diff for {repo_full_name}#{pr_number}...")
        diff_text = await fetch_pr_diff(repo_full_name, pr_number)

        if not diff_text.strip():
            logger.info("Diff is empty; skipping review.")
            return

        logger.info(f"Running Gemini review for {repo_full_name}#{pr_number}...")
        review = analyze_diff(diff_text)

        formatted_comments = []
        for c in review.comments:
            body = f"**[{c.severity.upper()} | {c.category}]** {c.comment}"
            if c.suggested_fix:
                body += f"\n\n```suggestion\n{c.suggested_fix}\n```"
            formatted_comments.append({
                "path": c.path,
                "line": c.line,
                "body": body,
            })

        await post_pr_review(
            repo_full_name=repo_full_name,
            pr_number=pr_number,
            summary=f"### PRGuard AI Summary\n{review.summary}",
            comments=formatted_comments,
        )
        logger.info(
            f"Review posted to {repo_full_name}#{pr_number} "
            f"with {len(formatted_comments)} inline comments."
        )
    except Exception as exc:
        logger.exception(f"Failed to review {repo_full_name}#{pr_number}: {exc}")


@app.get("/")
async def health_check():
    return {"status": "ok", "service": "PRGuard AI"}


@app.post("/webhook")
async def github_webhook(
    request: Request,
    background_tasks: BackgroundTasks,
    x_github_event: str | None = Header(default=None),
    x_hub_signature_256: str | None = Header(default=None),
):
    body = await request.body()
    verify_github_signature(body, x_hub_signature_256, settings.github_webhook_secret)

    payload = await request.json()
    action = payload.get("action")

    if x_github_event == "pull_request" and action in {"opened", "synchronize", "reopened"}:
        pr = payload.get("pull_request", {})
        repo = payload.get("repository", {}).get("full_name")
        pr_number = pr.get("number")

        if repo and pr_number:
            background_tasks.add_task(process_pr_review, repo, pr_number)
            return {
                "status": "queued",
                "repo": repo,
                "pr_number": pr_number,
                "action": action,
            }

    return {"status": "ignored", "event": x_github_event, "action": action}