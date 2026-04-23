from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.security import HTTPBearer

from .api.auth import router as auth_router
from .api.users import router as users_router
from .core.rate_limit import RateLimitByPathMiddleware, RateLimitMiddleware
from .deps import lifespan
from .schemas.health import HealthResponse, RootResponse

# Security scheme for JWT authentication
security = HTTPBearer()

app: FastAPI = FastAPI(
    title="FastAPI + SQLAlchemy Async + Alembic - Cognitest Ready",
    description="Production-grade API with JWT authentication, rate limiting, and strict status code discipline",
    version="2.0.0",
    lifespan=lifespan,
)

# Add rate limiting middleware
# General rate limit: 60 requests per minute per IP
app.add_middleware(RateLimitMiddleware, max_requests=60, window_seconds=60)
# Stricter rate limit for auth endpoints: 10 requests per minute per IP per path
app.add_middleware(RateLimitByPathMiddleware, paths=["/auth/login", "/auth/register"], max_requests=10, window_seconds=60)

app.include_router(users_router)
app.include_router(auth_router)


@app.get("/health", status_code=200, tags=["health"], response_model=HealthResponse)
async def health() -> HealthResponse:
    """Health check endpoint"""
    return HealthResponse(status="ok")


@app.get("/", status_code=200, tags=["root"], response_model=RootResponse)
async def root() -> RootResponse:
    """Root endpoint with API info"""
    return RootResponse(
        message="FastAPI Cognitest Ready API",
        version="2.0.0",
        docs_url="/docs",
    )
