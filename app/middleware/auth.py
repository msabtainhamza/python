import secrets

from fastapi import Request
from fastapi.responses import JSONResponse

from app.config import settings

async def auth_middleware(request: Request, call_next):
    if not settings.ENABLE_AUTH:
        return await call_next(request)

    path = request.url.path

    if path != "/api" and not path.startswith("/api"):
        return await call_next(request)

    auth_header = request.headers.get("x-api-key")
    if not auth_header:
        return JSONResponse(status_code=401, content={"detail": "Unauthorized"})

    if not secrets.compare_digest(auth_header, settings.API_SECRET):
        return JSONResponse(status_code=401, content={"detail": "Invalid API token"})

    return await call_next(request)