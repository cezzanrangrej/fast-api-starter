from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    """Schema for health check endpoint response"""
    status: str = Field(description="Current status of the API", example="ok")


class RootResponse(BaseModel):
    """Schema for root endpoint response"""
    message: str = Field(description="Welcome message")
    version: str = Field(description="API version")
    docs_url: str = Field(description="URL to the OpenAPI documentation")
