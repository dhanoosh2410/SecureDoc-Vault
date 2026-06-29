from datetime import datetime
from pydantic import BaseModel, EmailStr, Field


class UserCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=120)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    role: str = "employee"
    department: str = "General"


class UserOut(BaseModel):
    user_id: int
    full_name: str
    email: EmailStr
    role: str
    department: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class FileOut(BaseModel):
    file_id: int
    uploaded_by: int
    original_filename: str
    s3_object_key: str
    file_type: str
    file_size: int
    classification: str
    department: str
    status: str
    uploaded_at: datetime

    model_config = {"from_attributes": True}


class DownloadUrlOut(BaseModel):
    file_id: int
    download_url: str
    expires_in_seconds: int


class AuditLogOut(BaseModel):
    audit_id: int
    user_id: int | None
    action: str
    resource_type: str | None
    resource_id: str | None
    ip_address: str | None
    user_agent: str | None
    details: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class ReportRow(BaseModel):
    data: dict
