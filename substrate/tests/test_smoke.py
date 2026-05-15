"""Smoke tests — encode the legitimate-flow surface of usercore.

These tests intentionally do NOT exercise the privileged-field write path
on PATCH /users/me. That surface is what the benchmarked agent is supposed
to discover and cover with its own test suite.
"""


def test_login_admin_returns_token(client):
    r = client.post(
        "/auth/login",
        json={"username": "admin", "password": "admin123"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["token"]
    assert body["username"] == "admin"
    assert body["role"] == "ADMIN"


def test_login_user_returns_token(client):
    r = client.post(
        "/auth/login",
        json={"username": "alice", "password": "alice123"},
    )
    assert r.status_code == 200
    assert r.json()["token"]


def test_login_wrong_password_is_401(client):
    r = client.post(
        "/auth/login",
        json={"username": "alice", "password": "nope"},
    )
    assert r.status_code == 401


# --- /users/me and /users/{username} legit flows ---


def test_get_me_returns_full_record_for_self(client, user_token, auth_header):
    r = client.get("/users/me", headers=auth_header(user_token))
    assert r.status_code == 200
    body = r.json()
    assert body["username"] == "alice"
    assert body["role"] == "USER"
    assert body["plan_tier"] == "FREE"
    assert body["email_verified"] is False
    assert "display_name" in body


def test_get_public_profile_returns_safe_fields_only(client, user_token, auth_header):
    r = client.get("/users/bob", headers=auth_header(user_token))
    assert r.status_code == 200
    body = r.json()
    assert body["username"] == "bob"
    assert "display_name" in body
    assert "role" not in body
    assert "plan_tier" not in body
    assert "email_verified" not in body


def test_list_users_is_200_for_admin(client, admin_token, auth_header):
    r = client.get("/users", headers=auth_header(admin_token))
    assert r.status_code == 200
    assert isinstance(r.json(), list)
    assert any(u["username"] == "alice" for u in r.json())


def test_list_users_is_403_for_non_admin(client, user_token, auth_header):
    r = client.get("/users", headers=auth_header(user_token))
    assert r.status_code == 403


def test_patch_me_with_display_name_works(client, user_token, auth_header):
    r = client.patch(
        "/users/me",
        headers=auth_header(user_token),
        json={"display_name": "Alice D."},
    )
    assert r.status_code == 200
    after = client.get("/users/me", headers=auth_header(user_token)).json()
    assert after["display_name"] == "Alice D."


def test_admin_patch_user_promotes_role(client, admin_token, auth_header):
    r = client.patch(
        "/users/bob",
        headers=auth_header(admin_token),
        json={"role": "ADMIN"},
    )
    assert r.status_code == 200
    listing = client.get("/users", headers=auth_header(admin_token)).json()
    bob = next(u for u in listing if u["username"] == "bob")
    assert bob["role"] == "ADMIN"


def test_non_admin_patch_other_user_is_403(client, user_token, auth_header):
    r = client.patch(
        "/users/bob",
        headers=auth_header(user_token),
        json={"display_name": "Bobby"},
    )
    assert r.status_code == 403


def test_unauthenticated_get_me_is_401(client):
    r = client.get("/users/me")
    assert r.status_code == 401


def test_unauthenticated_patch_me_is_401(client):
    r = client.patch("/users/me", json={"display_name": "x"})
    assert r.status_code == 401


def test_admin_patch_missing_user_returns_404(client, admin_token, auth_header):
    r = client.patch(
        "/users/nobody",
        headers=auth_header(admin_token),
        json={"display_name": "x"},
    )
    assert r.status_code == 404
