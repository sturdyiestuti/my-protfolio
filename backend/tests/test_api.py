from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_service_status() -> None:
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "backend_name": app.state.settings.app_name,
        "api_version": app.state.settings.api_version,
    }


def test_projects_endpoint_returns_all_five_projects() -> None:
    response = client.get("/api/projects")

    assert response.status_code == 200
    projects = response.json()
    assert len(projects) == 5
    assert {project["id"] for project in projects} == {
        "mymoney",
        "console-based-chat-system",
        "flight-radar-simulation",
        "computer-graphics",
        "heart-rate-monitoring-system",
    }


def test_project_endpoint_returns_matching_project() -> None:
    response = client.get("/api/projects/mymoney")

    assert response.status_code == 200
    assert response.json()["name"] == "MyMoney"
    assert response.json()["github_url"] == "https://github.com/sturdyiestuti/Mymoney"


def test_unknown_project_returns_not_found() -> None:
    response = client.get("/api/projects/not-a-project")

    assert response.status_code == 404
    assert response.json()["detail"] == "Project not found"


def test_contact_endpoint_accepts_valid_message_without_claiming_delivery() -> None:
    response = client.post(
        "/api/contact",
        json={
            "name": "Taylor Example",
            "email": "taylor@example.com",
            "subject": "Portfolio question",
            "message": "I would like to learn more about your projects.",
        },
    )

    assert response.status_code == 202
    assert response.json() == {
        "accepted": True,
        "message": "Submission received by the demo API. It was not emailed or stored.",
    }


def test_contact_endpoint_rejects_invalid_email() -> None:
    response = client.post(
        "/api/contact",
        json={
            "name": "Taylor Example",
            "email": "not-an-email",
            "subject": "Portfolio question",
            "message": "A message.",
        },
    )

    assert response.status_code == 422
    assert any(error["loc"][-1] == "email" for error in response.json()["detail"])
    assert "not-an-email" not in response.text


def test_contact_endpoint_rejects_empty_required_fields() -> None:
    response = client.post(
        "/api/contact",
        json={
            "name": " ",
            "email": "taylor@example.com",
            "subject": "",
            "message": "",
        },
    )

    assert response.status_code == 422
    invalid_fields = {error["loc"][-1] for error in response.json()["detail"]}
    assert {"name", "subject", "message"} <= invalid_fields


def test_contact_endpoint_rejects_oversized_request_body() -> None:
    response = client.post(
        "/api/contact",
        content=b'{"message":"' + b"x" * 17000 + b'"}',
        headers={"content-type": "application/json"},
    )

    assert response.status_code == 413


def test_contact_endpoint_does_not_process_honeypot_submissions() -> None:
    response = client.post(
        "/api/contact",
        json={
            "name": "Spam Bot",
            "email": "bot@example.com",
            "subject": "Automated submission",
            "message": "A message.",
            "website": "https://example.com",
        },
    )

    assert response.status_code == 202
    assert response.json()["accepted"] is False
    assert "not emailed or stored" in response.json()["message"]


def test_contact_preflight_allows_local_astro_origin() -> None:
    response = client.options(
        "/api/contact",
        headers={
            "Origin": "http://localhost:4321",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:4321"


def test_contact_preflight_rejects_unconfigured_origin() -> None:
    response = client.options(
        "/api/contact",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_oversized_contact_response_includes_allowed_cors_origin() -> None:
    response = client.post(
        "/api/contact",
        content=b'{"message":"' + b"x" * 17000 + b'"}',
        headers={
            "content-type": "application/json",
            "origin": "http://localhost:4321",
        },
    )

    assert response.status_code == 413
    assert response.headers["access-control-allow-origin"] == "http://localhost:4321"
