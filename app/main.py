from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.security import HTTPBearer, OAuth2PasswordBearer
import os

# ✅ Use absolute imports (IMPORTANT for Render)
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.core.rate_limit import RateLimitByPathMiddleware, RateLimitMiddleware
from app.schemas.health import HealthResponse, RootResponse

# ⚠️ Import lifespan safely
try:
    from app.deps import lifespan
except Exception as e:
    print("❌ Lifespan import failed:", e)
    lifespan = None


# 🔐 Security
security = HTTPBearer()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# 🚀 Create app (lifespan only if safe)
app = FastAPI(
    title="FastAPI + SQLAlchemy Async + Alembic - Cognitest Ready",
    description="Production-grade API with JWT authentication, rate limiting, and strict status code discipline",
    version="2.0.0",
    lifespan=lifespan if lifespan else None,
)


# 🧠 Debug logs (VERY IMPORTANT for Render)
print("🚀 App starting...")
print("📦 ENV DATABASE_URL:", os.getenv("DATABASE_URL"))


# 📘 Custom Swagger (Cognitest-ready)
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    openapi_schema["components"]["securitySchemes"] = {
        "OAuth2PasswordBearer": {
            "type": "oauth2",
            "flows": {
                "password": {
                    "tokenUrl": "/auth/login",
                    "scopes": {}
                }
            }
        }
    }

    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


# 🚦 Middleware (wrapped safely)
try:
    app.add_middleware(RateLimitMiddleware, max_requests=60, window_seconds=60)
    app.add_middleware(
        RateLimitByPathMiddleware,
        paths=["/auth/login", "/auth/register"],
        max_requests=10,
        window_seconds=60
    )
    print("✅ Middleware loaded")
except Exception as e:
    print("❌ Middleware ERROR:", e)


# 🔗 Routers (safe include)
try:
    app.include_router(users_router)
    app.include_router(auth_router)
    print("✅ Routers loaded")
except Exception as e:
    print("❌ Router ERROR:", e)


# ❤️ Health endpoint
@app.get("/health", status_code=200, tags=["health"], response_model=HealthResponse)
async def health() -> HealthResponse:
    return HealthResponse(status="ok")


# 🏠 Root endpoint
@app.get("/", status_code=200, tags=["root"], response_model=RootResponse)
async def root() -> RootResponse:
    return RootResponse(
        message="FastAPI Cognitest Ready API",
        version="2.0.0",
        docs_url="/docs",
    )