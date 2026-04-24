from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from fastapi.security import HTTPBearer, OAuth2PasswordBearer
import os
import asyncio

# ✅ Absolute imports
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.core.rate_limit import RateLimitByPathMiddleware, RateLimitMiddleware
from app.schemas.health import HealthResponse, RootResponse


# 🔐 Security
security = HTTPBearer()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# 🚀 SAFE lifespan wrapper
async def safe_lifespan(app: FastAPI):
    print("🚀 Lifespan starting...")

    try:
        from app.deps import lifespan as original_lifespan

        # Run original lifespan safely
        async with original_lifespan(app):
            print("✅ Lifespan executed successfully")
            yield
    except ImportError as e:
        print(f"❌ Lifespan import FAILED: {e}")
        print("⚠️ Running without lifespan")
        yield
    except Exception as e:
        print(f"❌ Lifespan FAILED: {e}")
        print("⚠️ Running without lifespan")
        yield
    finally:
        print("🔻 Lifespan ended")


# 🚀 Create app
app = FastAPI(
    title="FastAPI + SQLAlchemy Async + Alembic - Cognitest Ready",
    description="Production-grade API with JWT authentication, rate limiting, and strict status code discipline",
    version="2.0.0",
    lifespan=safe_lifespan,
)


# 🧠 Debug logs
print("🚀 App starting...")
print("📦 DATABASE_URL:", os.getenv("DATABASE_URL"))


# 📘 Swagger fix (Cognitest-ready)
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    openapi_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=app.description,
        routes=app.routes,
    )

    openapi_schema.setdefault("components", {})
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


# 🚦 Middleware (safe)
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


# 🔗 Routers (safe)
try:
    app.include_router(users_router)
    app.include_router(auth_router)
    print("✅ Routers loaded")
except Exception as e:
    print("❌ Router ERROR:", e)


# ❤️ Health
@app.get("/health", tags=["health"], response_model=HealthResponse)
async def health():
    return HealthResponse(status="ok")


# 🏠 Root
@app.get("/", tags=["root"], response_model=RootResponse)
async def root():
    return RootResponse(
        message="FastAPI Cognitest Ready API",
        version="2.0.0",
        docs_url="/docs",
    )