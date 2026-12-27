import hashlib
import hmac
from fastapi import HTTPException, status


def verify_github_signature(payload: bytes, signature_header: str | None, secret: str) -> None:
    if not secret:
        # Allow local testing without a secret if explicitly left blank
        return
    if not signature_header or not signature_header.startswith("sha256="):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid X-Hub-Signature-256 header",
        )

    expected = "sha256=" + hmac.new(
        secret.encode("utf-8"),
        payload,
        hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(expected, signature_header):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid webhook signature",
        )