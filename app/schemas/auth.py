from pydantic import BaseModel, EmailStr, Field


class Token(BaseModel):
    access_token: str = Field(description="JWT access token")
    token_type: str = Field(default="bearer", description="Token type")


class LoginRequest(BaseModel):
    email: EmailStr = Field(description="User email address")
    password: str = Field(
        min_length=6,
        max_length=100,
        description="User password (6-100 characters)"
    )


class RegisterRequest(BaseModel):
    email: EmailStr = Field(description="User email address")
    full_name: str | None = Field(
        default=None,
        min_length=1,
        max_length=255,
        description="User full name (1-255 characters)"
    )
    password: str = Field(
        min_length=6,
        max_length=100,
        description="User password (6-100 characters)"
    )


class BulkValidationRequest(BaseModel):
    """Request model for bulk validation endpoint"""
    items: list[RegisterRequest] = Field(
        min_length=1,
        max_length=100,
        description="List of user registration data to validate (1-100 items)"
    )


class BulkValidationResponse(BaseModel):
    """Response model for bulk validation endpoint"""
    valid_count: int = Field(description="Number of valid items")
    invalid_count: int = Field(description="Number of invalid items")
    errors: list[dict] = Field(default_factory=list, description="List of validation errors")


class ErrorResponse(BaseModel):
    """Common error response model"""
    detail: str = Field(description="Error message")
