from datetime import UTC, datetime, timedelta
from uuid import uuid4

import jwt
import pytest
from sqlalchemy import inspect, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.security import hasher
from app.db.models import Business, Membership, User
from app.services import business

AUTH = "/api/v1/auth"
B = "/api/v1/businesses"
PERIOD = {"name": "FY", "start_date": "2026-01-01", "end_date": "2026-12-31"}


def account(client):
    data = {"email": f"{uuid4().hex}@example.com", "password": uuid4().hex}
    registered = client.post(AUTH + "/register", json=data)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "email", "created_at"}
    response = client.post(AUTH + "/login", json=data)
    assert response.status_code == 200
    return data, {"Authorization": "Bearer " + response.json()["access_token"]}


def tenant(client):
    data, headers = account(client)
    response = client.post(B, headers=headers, json={"name": "Synthetic"})
    assert response.status_code == 201
    assert response.json()["base_currency"] == "LKR"
    path = B + "/" + response.json()["id"]
    members = client.get(path + "/members", headers=headers).json()
    assert len(members) == 1 and members[0]["role"] == "owner"
    return data, headers, path, members[0]["id"]


def test_migrations(database):
    assert set(inspect(database).get_table_names()) == {
        "alembic_version", "users", "businesses", "business_memberships", "financial_periods",
        "financial_statements", "statement_line_items", "account_definitions",
        "statement_validation_results", "financial_audit_events"
    }


def test_auth(client, database):
    data, headers = account(client)
    assert client.get(AUTH + "/me", headers=headers).json()["email"] == data["email"]
    duplicate = dict(data, email=data["email"].upper())
    assert client.post(AUTH + "/register", json=duplicate).status_code == 409
    wrong = client.post(AUTH + "/login", json=dict(data, password=uuid4().hex))
    absent = client.post(AUTH + "/login", json=dict(data, email="missing@example.com"))
    assert wrong.status_code == absent.status_code == 401
    assert wrong.json() == absent.json()
    with Session(database) as db, db.begin():
        user = db.scalar(select(User).filter_by(email=data["email"]))
        assert user.password_hash.startswith("$argon2id$")
        assert hasher.verify(user.password_hash, data["password"])
        user.active = False
    assert client.get(AUTH + "/me", headers=headers).status_code == 401
    assert client.post(AUTH + "/login", json=data).status_code == 401


@pytest.mark.parametrize("size", [14, 129])
def test_password_policy(client, size):
    password = "x" * size
    response = client.post(AUTH + "/register", json={"email": "x@example.com", "password": password})
    assert response.status_code == 422 and password not in response.text


def test_missing_or_invalid(client):
    for headers in ({}, {"Authorization": "Bearer invalid"}):
        for path in (AUTH + "/me", B):
            assert client.get(path, headers=headers).status_code == 401


@pytest.mark.parametrize("claim", ["exp", "iss", "aud", "signature", "algorithm", "missing"])
def test_bad_token(client, claim):
    _, headers = account(client)
    key = settings().jwt_secret.get_secret_value()
    payload = jwt.decode(headers["Authorization"].split()[1], key, algorithms=["HS256"],
                         audience=settings().audience)
    if claim == "missing":
        del payload["exp"]
    elif claim == "exp":
        payload["exp"] = datetime.now(UTC) - timedelta(minutes=1)
    elif claim in ("iss", "aud"):
        payload[claim] = "wrong"
    token = jwt.encode(payload, uuid4().hex if claim == "signature" else key,
                       algorithm="HS384" if claim == "algorithm" else "HS256")
    assert client.get(B, headers={"Authorization": "Bearer " + token}).status_code == 401


def test_atomic_rollback(client, database, monkeypatch):
    _, headers = account(client)
    name = uuid4().hex
    original = business.flush

    def fail_second_flush(db):
        if any(isinstance(item, Membership) for item in db.new):
            raise RuntimeError("simulated membership failure")
        original(db)

    monkeypatch.setattr(business, "flush", fail_second_flush)
    with pytest.raises(RuntimeError, match="simulated"):
        client.post(B, headers=headers, json={"name": name})
    with Session(database) as db:
        assert db.scalar(select(Business).filter_by(name=name)) is None


def test_isolation_smoke(client):
    a = tenant(client)
    first = client.post(a[2] + "/periods", headers=a[1], json=PERIOD)
    assert first.status_code == 201
    b = tenant(client)
    second = client.post(b[2] + "/periods", headers=b[1], json=PERIOD)
    for own, other, foreign in ((a, b, second), (b, a, first)):
        data, headers, path, _ = own
        target = other[2]
        assert client.get(path, headers=headers).status_code == 200
        assert [B + "/" + row["id"] for row in client.get(B, headers=headers).json()] == [path]
        member = "/members/" + other[3]
        period = "/periods/" + foreign.json()["id"]
        for method, route, body in [
            ("GET", target, None), ("PATCH", target, {"name": "Denied"}),
            ("GET", target + "/members", None),
            ("POST", target + "/members", {"email": data["email"], "role": "viewer"}),
            ("GET", target + "/periods", None), ("POST", target + "/periods", PERIOD),
        ]:
            assert client.request(method, route, headers=headers, json=body).status_code == 404
        for root in (path, target):
            for method, suffix, body in [
                ("PATCH", member, {"role": "viewer"}), ("DELETE", member, None),
                ("GET", period, None), ("PATCH", period, {"name": "Denied"}),
                ("POST", period + "/close", None),
            ]:
                assert client.request(method, root + suffix, headers=headers, json=body).status_code == 404


@pytest.mark.parametrize("role", ["admin", "analyst", "viewer"])
def test_permissions(client, role):
    _, owner, path, owner_id = tenant(client)
    data, actor = account(client)
    members = path + "/members"
    invite = {"email": data["email"], "role": role}
    added = client.post(members, headers=owner, json=invite)
    assert added.status_code == 201
    own = members + "/" + added.json()["id"]
    assert client.post(members, headers=owner, json=invite).status_code == 409
    assert client.get(members, headers=actor).status_code == 200
    assert client.get(path + "/periods", headers=actor).status_code == 200
    assert client.patch(path, headers=actor, json={"name": "New"}).status_code == (
        200 if role == "admin" else 403
    )
    assert client.patch(own, headers=actor, json={"role": "owner"}).status_code == 403
    assert client.post(members, headers=actor, json=dict(invite, role="owner")).status_code == 403
    target = members + "/" + owner_id
    assert client.patch(target, headers=actor, json={"role": "viewer"}).status_code == 403
    assert client.delete(target, headers=actor).status_code == 403
    periods = path + "/periods"
    created = client.post(periods, headers=actor, json=PERIOD)
    assert created.status_code == (403 if role == "viewer" else 201)
    if role == "viewer":
        created = client.post(periods, headers=owner, json=PERIOD)
    item = periods + "/" + created.json()["id"]
    assert client.patch(item, headers=actor, json={"name": "Q"}).status_code == (
        403 if role == "viewer" else 200
    )
    assert client.post(item + "/close", headers=actor).status_code == (
        200 if role == "admin" else 403
    )
    assert client.patch(own, headers=owner, json={"role": "viewer"}).status_code == 200
    assert client.delete(own, headers=owner).status_code == 204
    assert client.get(path, headers=actor).status_code == 404


def test_admin_manage_nonowner(client):
    _, owner, path, _ = tenant(client)
    admin, headers = account(client)
    viewer, other = account(client)
    members = path + "/members"
    for email, role, actor in [(admin["email"], "admin", owner), (viewer["email"], "viewer", headers)]:
        response = client.post(members, headers=actor, json={"email": email, "role": role})
        assert response.status_code == 201
    target = members + "/" + response.json()["id"]
    assert client.patch(target, headers=headers, json={"role": "analyst"}).status_code == 200
    assert client.delete(target, headers=headers).status_code == 204
    assert client.get(path, headers=other).status_code == 404


def test_final_owner(client):
    _, owner, path, key = tenant(client)
    url = path + "/members/" + key
    assert client.delete(url, headers=owner).status_code == 409
    assert client.patch(url, headers=owner, json={"role": "admin"}).status_code == 409


def test_concurrent_owners(client):
    from concurrent.futures import ThreadPoolExecutor

    _, owner, path, key = tenant(client)
    data, second = account(client)
    url = path + "/members"
    response = client.post(url, headers=owner, json={"role": "owner", "email": data["email"]})
    assert response.status_code == 201
    with ThreadPoolExecutor(max_workers=2) as pool:
        jobs = [pool.submit(client.delete, url + "/" + member, headers=headers)
                for member, headers in [(key, owner), (response.json()["id"], second)]]
        assert sorted(job.result().status_code for job in jobs) == [204, 409]


def test_period_rules(client):
    _, headers, path, _ = tenant(client)
    url = path + "/periods"
    invalid = dict(PERIOD, end_date="2025-01-01")
    assert client.post(url, headers=headers, json=invalid).status_code == 422
    result = client.post(url, headers=headers, json=PERIOD)
    assert result.status_code == 201 and result.json()["status"] == "open"
    assert client.post(url, headers=headers, json=dict(PERIOD, name="Duplicate")).status_code == 409
    month = dict(PERIOD, name="January", end_date="2026-01-31")
    assert client.post(url, headers=headers, json=month).status_code == 201
    assert len(client.get(url + "?limit=1&offset=1", headers=headers).json()) == 1
    item = url + "/" + result.json()["id"]
    assert client.patch(item, headers=headers, json=invalid).status_code == 422
    assert client.patch(item, headers=headers, json=month).status_code == 409
    assert client.get(item, headers=headers).json()["name"] == "FY"
    assert client.post(item + "/close", headers=headers).json()["status"] == "closed"
    assert client.patch(item, headers=headers, json={"name": "New"}).status_code == 409
    assert client.post(item + "/close", headers=headers).status_code == 409
    assert client.patch(item, headers=headers, json={"status": "open"}).status_code == 422


def test_business_fields(client):
    _, headers, path, _ = tenant(client)
    for invalid in ({"name": " "}, {"name": "a\x00b"}, {"base_currency": "XYZ"}, {}, {"name": None}):
        assert client.patch(path, headers=headers, json=invalid).status_code == 422
    assert client.patch(path, headers=headers, json={"base_currency": "USD"}).json()["base_currency"] == "USD"
    assert client.get(B + "?limit=101", headers=headers).status_code == 422
    assert client.post(path + "/members", headers=headers, json={
        "email": "missing@example.com", "role": "viewer"
    }).status_code == 404


@pytest.mark.parametrize("sql", [
    "UPDATE businesses SET base_currency='XYZ' WHERE id=:key",
    "UPDATE business_memberships SET role='other' WHERE business_id=:key",
    "UPDATE financial_periods SET status='other' WHERE business_id=:key",
    "UPDATE financial_periods SET start_date=end_date+1 WHERE business_id=:key",
    "DELETE FROM businesses WHERE id=:key",
])
def test_database_constraints(client, database, sql):
    _, headers, path, _ = tenant(client)
    assert client.post(path + "/periods", headers=headers, json=PERIOD).status_code == 201
    with pytest.raises(IntegrityError), database.begin() as connection:
        connection.execute(text(sql), {"key": path.split("/")[-1]})
    assert client.get(path, headers=headers).status_code == 200


def test_generic_login_error(client):
    response = client.post(AUTH + "/login", json={"email": "invalid", "password": "short"})
    assert response.status_code == 401
    assert response.json() == {"detail": "Authentication failed"}


def test_no_anonymous_business_access(client):
    path = B + "/" + str(uuid4())
    for method, suffix in [
        ("GET", ""), ("PATCH", ""), ("GET", "/members"), ("POST", "/members"),
        ("GET", "/periods"), ("POST", "/periods"),
        ("POST", "/periods/" + str(uuid4()) + "/close"),
    ]:
        assert client.request(method, path + suffix, json={}).status_code == 401
