from pydantic import BaseModel, EmailStr, Field


class UpdateUserDto(BaseModel):
    email: EmailStr | None = Field(default=None, description="User email address")
    full_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="User full name (1-255 characters)"
    )


class User(BaseModel):
    """User response model"""
    id: int = Field(description="User ID")
    email: EmailStr = Field(description="User email address")
    full_name: str | None = Field(default=None, description="User full name")


class UserInDB(User):
    """User model with password hash (internal use only)"""
    password_hash: str = Field(description="Hashed password")


class UserListResponse(BaseModel):
    """Response model for list of users"""
    items: list[User] = Field(description="List of users")
    total: int = Field(description="Total number of users")
