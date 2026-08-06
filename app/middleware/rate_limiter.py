import time
from collections import defaultdict

from fastapi import Request
from fastapi.responses import JSONResponse

from app.config import settings

request_counts = defaultdict(list)


async def rate_limiter(request: Request, call_next):

    path = request.url.path

    if path != "/api" and not path.startswith("/api/"):
        return await call_next(request)

    client_ip = request.client.host

    current_time = time.time()

    timestamps = request_counts[client_ip]

    timestamps[:] = [
        timestamp
        for timestamp in timestamps
        if current_time - timestamp < settings.WINDOW_SECONDS
    ]

    if len(timestamps) >= settings.REQUEST_LIMIT:
        return JSONResponse(
            status_code=429,
            content={
                "detail": "Too many requests. Please try again later."
            },
            headers={
                "Retry-After": str(settings.WINDOW_SECONDS),
            },
        )

    timestamps.append(current_time)

    return await call_next(request)