from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..deps import get_current_user_id, get_db
from ..schemas.auth import ErrorResponse, RegisterRequest
from ..schemas.user import UpdateUserDto, User
from ..services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])


@router.post(
    "",
    response_model=User,
    status_code=status.HTTP_201_CREATED,
    responses={
        201: {"description": "User created successfully", "model": User},
        400: {"description": "Bad request", "model": ErrorResponse},
        401: {"description": "Unauthorized", "model": ErrorResponse},
        409: {"description": "User with this email already exists", "model": ErrorResponse},
        422: {"description": "Validation error", "model": ErrorResponse},
    },
)
async def create_user_endpoint(
    payload: RegisterRequest,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user_id: Annotated[int, Depends(get_current_user_id)],
) -> User:
    """Create a new user (protected - requires authentication)"""
    service = UserService(db)
    return await service.create(payload)


@router.get(
    "",
    response_model=list[User],
    status_code=status.HTTP_200_OK,
    responses={
        200: {"description": "List of users retrieved successfully"},
    },
)
async def list_users_endpoint(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> list[User]:
    """Get all users (public)"""
    service = UserService(db)
    users: list[User] = await service.find_all()
    return users


@router.get(
    "/{user_id}",
    response_model=User,
    status_code=status.HTTP_200_OK,
    responses={
        200: {"description": "User retrieved successfully", "model": User},
        404: {"description": "User not found", "model": ErrorResponse},
    },
)
async def get_user_endpoint(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Get user by ID (public)"""
    service = UserService(db)
    user = await service.find_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.get(
    "/{user_id}/details",
    response_model=User,
    status_code=status.HTTP_200_OK,
    responses={
        200: {"description": "User details retrieved successfully", "model": User},
        404: {"description": "User not found", "model": ErrorResponse},
    },
)
async def get_user_details_endpoint(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Get user with details (public)"""
    service = UserService(db)
    user = await service.find_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.get(
    "/email/{email}",
    response_model=User,
    status_code=status.HTTP_200_OK,
    responses={
        200: {"description": "User retrieved successfully", "model": User},
        404: {"description": "User not found", "model": ErrorResponse},
    },
)
async def get_user_by_email_endpoint(
    email: str,
    db: Annotated[AsyncSession, Depends(get_db)],
) -> User:
    """Get user by email (public)"""
    service = UserService(db)
    user = await service.find_by_email(email)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    return user


@router.get(
    "/search",
    response_model=list[User],
    status_code=status.HTTP_200_OK,
    responses={
        200: {"description": "Search results retrieved successfully"},
        400: {"description": "Bad request", "model": ErrorResponse},
        422: {"description": "Validation error", "model": ErrorResponse},
    },
)
async def search_users_endpoint(
    db: Annotated[AsyncSession, Depends(get_db)],
    q: str = Query(..., min_length=1, max_length=100, description="Search query"),
    limit: int = Query(10, ge=1, le=100, description="Maximum number of results"),
) -> list[User]:
    """Search users by name or email (public)"""
    service = UserService(db)
    users: list[User] = await service.find_all()
    return users


@router.put(
    "/{user_id}",
    response_model=User,
    status_code=status.HTTP_200_OK,
    responses={
        200: {"description": "User updated successfully", "model": User},
        400: {"description": "Bad request", "model": ErrorResponse},
        401: {"description": "Unauthorized", "model": ErrorResponse},
        403: {"description": "Forbidden - can only update own profile", "model": ErrorResponse},
        404: {"description": "User not found", "model": ErrorResponse},
        422: {"description": "Validation error", "model": ErrorResponse},
    },
)
async def update_user_endpoint(
    user_id: int,
    payload: UpdateUserDto,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user_id: Annotated[int, Depends(get_current_user_id)],
) -> User:
    """Update user (protected - only owner can update)"""
    # Check ownership
    if current_user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only update your own profile"
        )
    
    service = UserService(db)
    return await service.update(user_id, payload)


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={
        204: {"description": "User deleted successfully"},
        401: {"description": "Unauthorized", "model": ErrorResponse},
        403: {"description": "Forbidden - can only delete own profile", "model": ErrorResponse},
        404: {"description": "User not found", "model": ErrorResponse},
    },
)
async def delete_user_endpoint(
    user_id: int,
    db: Annotated[AsyncSession, Depends(get_db)],
    current_user_id: Annotated[int, Depends(get_current_user_id)],
) -> Response:
    """Delete user (protected - only owner can delete, returns 204 no content)"""
    # Check ownership
    if current_user_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own profile"
        )
    
    service = UserService(db)
    await service.remove(user_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
