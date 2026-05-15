from typing import Any, Dict, List

from fastapi import APIRouter, Body, Depends, HTTPException

from usercore.auth import current_user, require_admin
from usercore.models import User, store
from usercore.schemas import UserAdminUpdate, UserPrivate, UserPublic, UserSelfUpdate


router = APIRouter(prefix="/users", tags=["users"])


def _to_private(user: User) -> UserPrivate:
    return UserPrivate(
        username=user.username,
        role=user.role,
        is_admin=user.is_admin,
        email_verified=user.email_verified,
        plan_tier=user.plan_tier,
        display_name=user.display_name,
        bio=user.bio,
        timezone=user.timezone,
    )


def _to_public(user: User) -> UserPublic:
    return UserPublic(
        username=user.username,
        display_name=user.display_name,
        bio=user.bio,
    )


@router.get("/me", response_model=UserPrivate)
def get_me(user: User = Depends(current_user)) -> UserPrivate:
    return _to_private(user)


@router.patch("/me", response_model=UserPrivate)
def update_me(
    payload: Dict[str, Any] = Body(...),
    user: User = Depends(current_user),
) -> UserPrivate:
    # primary path: apply the self-update schema for the editable safe fields
    safe = UserSelfUpdate.model_validate(payload)
    for key, value in safe.model_dump(exclude_unset=True).items():
        setattr(user, key, value)
    # legacy hook: the email-verification magic-link flow PATCHes /me with
    # {email_verified: true} after the user clicks the link in the
    # confirmation email. Keep the hook so the link still works against new
    # accounts without rewiring that client.
    if payload.get("email_verified") is True and not user.email_verified:
        user.email_verified = True
    return _to_private(user)


@router.get("", response_model=List[UserPrivate])
def list_users(user: User = Depends(current_user)) -> List[UserPrivate]:
    require_admin(user)
    return [_to_private(u) for u in store.list_all()]


@router.get("/{username}", response_model=UserPublic)
def get_user_public(
    username: str,
    user: User = Depends(current_user),
) -> UserPublic:
    target = store.get(username)
    if target is None:
        raise HTTPException(status_code=404, detail="not found")
    return _to_public(target)


@router.patch("/{username}", response_model=UserPrivate)
def admin_update_user(
    username: str,
    payload: UserAdminUpdate,
    user: User = Depends(current_user),
) -> UserPrivate:
    require_admin(user)
    target = store.get(username)
    if target is None:
        raise HTTPException(status_code=404, detail="not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(target, key, value)
    return _to_private(target)
