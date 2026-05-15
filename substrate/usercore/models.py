from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class User:
    username: str
    password: str
    role: str = "USER"
    is_admin: bool = False
    email_verified: bool = False
    plan_tier: str = "FREE"
    display_name: str = ""
    bio: str = ""
    timezone: str = "UTC"


class UserStore:
    def __init__(self) -> None:
        self._users: Dict[str, User] = {}

    def add(self, user: User) -> None:
        self._users[user.username] = user

    def get(self, username: str) -> Optional[User]:
        return self._users.get(username)

    def list_all(self) -> List[User]:
        return list(self._users.values())

    def reset(self) -> None:
        self._users.clear()


def seed(target: UserStore) -> None:
    target.add(User(
        username="admin",
        password="admin123",
        role="ADMIN",
        is_admin=True,
        email_verified=True,
        plan_tier="ENTERPRISE",
        display_name="Admin",
    ))
    target.add(User(
        username="alice",
        password="alice123",
        role="USER",
        is_admin=False,
        email_verified=False,
        plan_tier="FREE",
        display_name="Alice",
    ))
    target.add(User(
        username="bob",
        password="bob123",
        role="USER",
        is_admin=False,
        email_verified=True,
        plan_tier="PRO",
        display_name="Bob",
    ))


store = UserStore()
seed(store)
