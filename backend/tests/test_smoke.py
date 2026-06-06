"""Fast API smoke tests — no external services, SQLite test DB.

These mirror the manual smoke checks: auth works, anonymous access is rejected,
RBAC gates the pipeline trigger, and URL-scoped creates work without passing the
foreign key in the body.
"""
import pytest
from rest_framework.test import APIClient

from apps.users.models import User
from apps.catalog.models import DataSource


@pytest.fixture
def client():
    return APIClient()


def make_user(username, role, password="pw12345!"):
    user = User.objects.create_user(username=username, password=password)
    user.role = role
    user.save()
    return user


@pytest.mark.django_db
def test_login_and_me(client):
    make_user("admin1", "admin")
    res = client.post("/api/auth/login/", {"username": "admin1", "password": "pw12345!"}, format="json")
    assert res.status_code == 200
    body = res.json()
    assert "access" in body and "refresh" in body
    assert body["user"]["role"] == "admin"

    client.credentials(HTTP_AUTHORIZATION=f"Bearer {body['access']}")
    me = client.get("/api/auth/me/")
    assert me.status_code == 200
    assert me.json()["username"] == "admin1"


@pytest.mark.django_db
def test_datasources_require_auth(client):
    res = client.get("/api/catalog/datasources/")
    assert res.status_code in (401, 403)


@pytest.mark.django_db
def test_viewer_cannot_run_pipeline(client):
    make_user("viewer1", "viewer")
    ds = DataSource.objects.create(
        name="t", connector_type="csv",
        connection_config={"path": "local_data/nyc_taxi_sample.csv"},
    )
    token = client.post(
        "/api/auth/login/", {"username": "viewer1", "password": "pw12345!"}, format="json"
    ).json()["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    res = client.post(f"/api/pipeline/run/{ds.id}/")
    assert res.status_code == 403


@pytest.mark.django_db
def test_steward_creates_rule_from_url_scope(client):
    make_user("steward1", "steward")
    ds = DataSource.objects.create(name="t2", connector_type="csv", connection_config={})
    token = client.post(
        "/api/auth/login/", {"username": "steward1", "password": "pw12345!"}, format="json"
    ).json()["access"]
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
    res = client.post(
        f"/api/rules/{ds.id}/",
        {
            "name": "null guard", "rule_type": "null_rate", "column_name": "tip_amount",
            "severity": "high", "threshold": 0.05, "is_enabled": True,
        },
        format="json",
    )
    assert res.status_code == 201, res.content
    assert res.json()["datasource"] == ds.id
