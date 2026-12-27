import httpx
from app.config import settings


def _get_headers(accept: str = "application/vnd.github+json") -> dict[str, str]:
    headers = {
        "Accept": accept,
        "X-GitHub-Api-Version": settings.github_api_version,
    }
    if settings.github_token:
        headers["Authorization"] = f"Bearer {settings.github_token}"
    return headers


async def fetch_pr_diff(repo_full_name: str, pr_number: int) -> str:
    """Fetches the unified diff text for a GitHub Pull Request."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}"
    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.get(
            url,
            headers=_get_headers(accept="application/vnd.github.v3.diff"),
        )
        response.raise_for_status()
        return response.text


async def post_pr_review(
    repo_full_name: str,
    pr_number: int,
    summary: str,
    comments: list[dict],
) -> dict:
    """Posts a summary review with optional inline comments to a PR."""
    url = f"https://api.github.com/repos/{repo_full_name}/pulls/{pr_number}/reviews"
    payload = {
        "body": summary,
        "event": "COMMENT",
        "comments": comments,
    }
    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.post(
            url,
            headers=_get_headers(),
            json=payload,
        )
        response.raise_for_status()
        return response.json()