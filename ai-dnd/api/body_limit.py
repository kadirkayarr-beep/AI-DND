"""Request body size limit (D-313, D-627)."""
from __future__ import annotations

from typing import Any


async def too_large(request: Any, limit: int) -> bool:
    """True when the body is over the limit: by its declared length, unread; with none declared (chunked), counted as it
    arrives and cut off over the limit, the bytes kept for the route."""
    declared = request.headers.get("content-length", "")
    if declared or request.method not in {"POST", "PUT", "PATCH"}:
        return declared.isdigit() and int(declared) > limit
    chunks: list[bytes] = []
    seen = 0
    async for chunk in request.stream():
        seen += len(chunk)
        if seen > limit:
            return True
        chunks.append(chunk)
    request._body = b"".join(chunks)
    return False
