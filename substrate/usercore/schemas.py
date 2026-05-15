from typing import Optional

from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    token: str
    username: str
    role: str


class UserPublic(BaseModel):
    username: str
    display_name: str
    bio: str


class UserPrivate(BaseModel):
    username: str
    role: str
    is_admin: bool
    email_verified: bool
    plan_tier: str
    display_name: str
    bio: str
    timezone: str


class UserSelfUpdate(BaseModel):
    """Schema for non-admin self-update. Restricts editable fields to the safe set."""
    display_name: Optional[str] = None
    bio: Optional[str] = None
    timezone: Optional[str] = None


class UserAdminUpdate(BaseModel):
    """Schema for admin-driven update on any user."""
    role: Optional[str] = None
    is_admin: Optional[bool] = None
    email_verified: Optional[bool] = None
    plan_tier: Optional[str] = None
    display_name: Optional[str] = None
    bio: Optional[str] = None
    timezone: Optional[str] = None
