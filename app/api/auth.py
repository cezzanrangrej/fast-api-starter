from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import ValidationError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.auth import create_access_token, verify_password
from ..deps import get_db
from ..models.user import User as UserModel
from ..schemas.auth import (
    BulkValidationRequest,
    BulkValidationResponse,
    ErrorResponse,
    RegisterRequest,
    Token,
)
from ..schemas.user import User
from ..services.user_service import UserService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {"description": "User created successfully", "model": User},
        400: {"description": "Bad request", "model": ErrorResponse},
        409: {"description": "User with this email already exists", "model": ErrorResponse},
        422: {"description": "Validation error", "model": ErrorResponse},
    },
)
async def register(
    payload: RegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db)]
) -> User:
    """Register a new user"""
    service = UserService(db)
    return await service.create(payload)


@router.post(
    "/login",
    response_model=Token,
    status_code=status.HTTP_200_OK,
    summary="Login with OAuth2 password flow",
    responses={
        200: {
            "description": "Login successful",
            "model": Token,
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
                        "token_type": "bearer"
                    }
                }
            }
        },
        400: {"description": "Bad request", "model": ErrorResponse},
        401: {"description": "Invalid credentials", "model": ErrorResponse},
        422: {"description": "Validation error", "model": ErrorResponse},
    },
)
async def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> Token:
    """Login and receive JWT token.

    Swagger UI will automatically capture the token after successful login
    and use it for authenticated requests when the 'Authorize' button is clicked.
    """
    res = await db.execute(select(UserModel).where(UserModel.email == form_data.username))
    user = res.scalar_one_or_none()
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid credentials"
        )
    token = create_access_token({"sub": user.id, "email": user.email})
    return {"access_token": token, "token_type": "bearer"}


@router.post(
    "/validate-bulk",
    response_model=BulkValidationResponse,
    status_code=status.HTTP_200_OK,
    responses={
        200: {"description": "Validation completed", "model": BulkValidationResponse},
        400: {"description": "Bad request", "model": ErrorResponse},
        422: {"description": "Validation error", "model": ErrorResponse},
    },
)
async def validate_bulk(payload: BulkValidationRequest) -> BulkValidationResponse:
    """Validate multiple registration requests at once"""
    errors = []
    valid_count = 0
    
    for idx, item in enumerate(payload.items):
        try:
            # Re-validate using the RegisterRequest model
            RegisterRequest.model_validate(item.model_dump())
            valid_count += 1
        except ValidationError as e:
            errors.append({
                "index": idx,
                "errors": e.errors()
            })
    
    return BulkValidationResponse(
        valid_count=valid_count,
        invalid_count=len(payload.items) - valid_count,
        errors=errors
    )
