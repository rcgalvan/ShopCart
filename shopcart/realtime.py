"""In-process Server-Sent Events (SSE) hub and authenticated stream endpoint."""

import asyncio
import hashlib
import hmac
import json
import os
import secrets
import time
from typing import Any, Optional

from starlette.requests import Request
from starlette.responses import JSONResponse, StreamingResponse

_STREAM_SECRET: str = os.getenv("SHOPCART_STREAM_SECRET", "") or secrets.token_hex(32)
_TOKEN_TTL_SECONDS: int = 86400

# Active subscriber queues: set of (loop, asyncio.Queue)
_SUBSCRIBERS: set[tuple[asyncio.AbstractEventLoop, asyncio.Queue[str]]] = set()


def create_stream_token(user_id: int, role: str) -> str:
    """Create an HMAC-signed token authorizing a user to open the SSE stream."""
    exp = int(time.time()) + _TOKEN_TTL_SECONDS
    payload = f"{user_id}:{role}:{exp}"
    sig = hmac.new(
        _STREAM_SECRET.encode("utf-8"),
        payload.encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()
    return f"{payload}:{sig}"


def verify_stream_token(token: str) -> Optional[tuple[int, str]]:
    """Verify an SSE stream token and return (user_id, role) or None."""
    try:
        uid_s, role, exp_s, sig = token.split(":", 3)
        payload = f"{uid_s}:{role}:{exp_s}"
        expected = hmac.new(
            _STREAM_SECRET.encode("utf-8"),
            payload.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        if int(exp_s) < int(time.time()):
            return None
        if role not in ("admin", "user"):
            return None
        return int(uid_s), role
    except (ValueError, TypeError):
        return None


def publish_product_event(event_name: str, payload: dict[str, Any]) -> None:
    """Broadcast a read-only product/stock update to all connected SSE clients."""
    if not _SUBSCRIBERS:
        return
    frame = f"event: {event_name}\ndata: {json.dumps(payload)}\n\n"
    for loop, queue in list(_SUBSCRIBERS):
        try:
            loop.call_soon_threadsafe(queue.put_nowait, frame)
        except RuntimeError:
            _SUBSCRIBERS.discard((loop, queue))


async def sse_product_events(request: Request):
    """Authenticated SSE endpoint streaming product:updated and stock:updated events."""
    token = request.query_params.get("token", "")
    auth = verify_stream_token(token)
    if auth is None:
        return JSONResponse(
            {"error": "Unauthorized"},
            status_code=401,
            headers={"Access-Control-Allow-Origin": "*"},
        )

    loop = asyncio.get_running_loop()
    queue: asyncio.Queue[str] = asyncio.Queue(maxsize=256)
    sub = (loop, queue)
    _SUBSCRIBERS.add(sub)

    async def event_stream():
        try:
            yield "event: connected\ndata: {\"status\": \"live\"}\n\n"
            while True:
                if await request.is_disconnected():
                    break
                try:
                    msg = await asyncio.wait_for(queue.get(), timeout=20.0)
                    yield msg
                except asyncio.TimeoutError:
                    # Heartbeat comment keeps proxies/browsers alive
                    yield ": keep-alive\n\n"
        finally:
            _SUBSCRIBERS.discard(sub)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
            "Access-Control-Allow-Origin": "*",
        },
    )
