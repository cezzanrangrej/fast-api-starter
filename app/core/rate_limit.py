"""Simple in-memory rate limiter middleware"""

import time
from collections import defaultdict
from typing import Any, Awaitable, Callable

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Simple rate limiter: 60 requests per minute per IP"""

    def __init__(self, app: Any, max_requests: int = 60, window_seconds: int = 60) -> None:
        super().__init__(app)
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict[str, list[float]] = defaultdict(list)

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Any]]
    ) -> Any:
        client_ip = request.client.host if request.client else "unknown"
        now = time.time()

        # Clean old requests and count current window
        self.requests[client_ip] = [
            t for t in self.requests[client_ip] if now - t < self.window_seconds
        ]

        if len(self.requests[client_ip]) >= self.max_requests:
            return JSONResponse(
                status_code=429,
                content={"detail": "Rate limit exceeded - too many requests"},
                headers={"Retry-After": str(self.window_seconds)},
            )

        self.requests[client_ip].append(now)
        return await call_next(request)


class RateLimitByPathMiddleware(BaseHTTPMiddleware):
    """Stricter rate limiter for auth endpoints: 10 requests per minute per IP per path"""

    def __init__(self, app: Any, paths: list[str] | None = None, max_requests: int = 10, window_seconds: int = 60) -> None:
        super().__init__(app)
        self.paths = paths or ["/auth/login", "/auth/register"]
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: dict[str, list[float]] = defaultdict(list)

    async def dispatch(
        self, request: Request, call_next: Callable[[Request], Awaitable[Any]]
    ) -> Any:
        if request.url.path in self.paths:
            client_ip = request.client.host if request.client else "unknown"
            key = f"{client_ip}:{request.url.path}"
            now = time.time()

            self.requests[key] = [
                t for t in self.requests[key] if now - t < self.window_seconds
            ]

            if len(self.requests[key]) >= self.max_requests:
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Rate limit exceeded - too many requests"},
                    headers={"Retry-After": str(self.window_seconds)},
                )

            self.requests[key].append(now)

        return await call_next(request)
