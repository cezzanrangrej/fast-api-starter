from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.security import HTTPBearer

from .api.auth import router as auth_router
from .api.users import router as users_router
from .core.rate_limit import RateLimitByPathMiddleware, RateLimitMiddleware
from .deps import lifespan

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


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    
    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )
    
    # Add HTTPBearer security scheme
    openapi_schema["components"]["securitySchemes"] = {
        "HTTPBearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter your JWT token in the format: Bearer <token>",
        }
    }
    
    # Apply security to protected routes
    for path, path_item in openapi_schema["paths"].items():
        if path.startswith("/users"):
            for method in path_item.values():
                if isinstance(method, dict) and "security" not in method:
                    # POST, PUT, DELETE require auth
                    if method.get("summary", "").lower().find("protected") != -1 or \
                       any(key in str(method) for key in ["create", "update", "delete"]):
                        method["security"] = [{"HTTPBearer": []}]
    
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


@app.get("/health", status_code=200, tags=["health"])
async def health() -> dict[str, str]:
    """Health check endpoint"""
    return {"status": "ok"}


@app.get("/", status_code=200, tags=["root"])
async def root() -> dict[str, str]:
    """Root endpoint with API info"""
    return {
        "message": "FastAPI Cognitest Ready API",
        "version": "2.0.0",
        "docs_url": "/docs",
    }
