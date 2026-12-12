import logging
from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi.testclient import TestClient
import pytest

from app.services import contact_service
from app.main import app

client = TestClient(app)

CONTACT_PAYLOAD = {
    "name": "Taylor Example",
    "email": "taylor@example.com",
    "subject": "Portfolio question",
    "message": "I would like to learn more about your projects.",
}


def _configure_smtp(monkeypatch, **overrides):
    smtp_settings = {
        "smtp_host": "smtp.gmail.com",
        "smtp_port": 587,
        "email_address": "portfolio@gmail.com",
        "email_app_password": "test-app-password",
        "contact_to_email": "owner@example.com",
    }
    smtp_settings.update(overrides)
    monkeypatch.setattr(contact_service, "settings", SimpleNamespace(**smtp_settings))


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


def test_contact_endpoint_sends_email_using_starttls(monkeypatch) -> None:
    _configure_smtp(monkeypatch)
    smtp_connection = MagicMock()
    smtp_connection.ehlo.return_value = (250, b"private ehlo response")
    smtp_connection.noop.return_value = (250, b"private noop response")
    smtp_client = MagicMock()
    smtp_client.__enter__.return_value = smtp_connection
    smtp_factory = MagicMock(return_value=smtp_client)
    monkeypatch.setattr(contact_service.smtplib, "SMTP", smtp_factory)

    response = client.post("/api/contact", json=CONTACT_PAYLOAD)

    assert response.status_code == 202
    assert response.json() == {
        "accepted": True,
        "message": "Your message was sent successfully.",
    }
    smtp_factory.assert_called_once_with("smtp.gmail.com", 587)
    smtp_connection.starttls.assert_called_once_with()
    # EHLO and NOOP must happen after STARTTLS and before login.
    assert [call[0] for call in smtp_connection.method_calls] == [
        "starttls",
        "ehlo",
        "noop",
        "login",
        "send_message",
    ]
    smtp_connection.login.assert_called_once_with("portfolio@gmail.com", "test-app-password")
    email = smtp_connection.send_message.call_args.args[0]
    assert email["From"] == "portfolio@gmail.com"
    assert email["To"] == "owner@example.com"
    assert email["Reply-To"] == "taylor@example.com"
    assert email["Subject"] == "Portfolio question"
    assert "Taylor Example" in email.get_content()
    assert "taylor@example.com" in email.get_content()
    assert CONTACT_PAYLOAD["message"] in email.get_content()


@pytest.mark.parametrize(
    ("stage", "operation", "error", "smtp_code", "os_error_number"),
    [
        (
            "smtp_connection",
            "SMTP",
            OSError(101, "private connection detail"),
            None,
            101,
        ),
        (
            "starttls",
            "starttls",
            contact_service.smtplib.SMTPResponseException(
                454, b"private TLS response"
            ),
            454,
            None,
        ),
        (
            "authentication",
            "login",
            contact_service.smtplib.SMTPAuthenticationError(
                535, b"private authentication response"
            ),
            535,
            None,
        ),
        (
            "sending",
            "send_message",
            contact_service.smtplib.SMTPDataError(554, b"private sending response"),
            554,
            None,
        ),
    ],
)
def test_contact_endpoint_logs_safe_smtp_failure_diagnostics(
    monkeypatch,
    caplog,
    stage,
    operation,
    error,
    smtp_code,
    os_error_number,
) -> None:
    _configure_smtp(monkeypatch)
    caplog.set_level(logging.ERROR, logger=contact_service.__name__)
    smtp_connection = MagicMock()
    smtp_client = MagicMock()
    smtp_client.__enter__.return_value = smtp_connection
    smtp_factory = MagicMock(return_value=smtp_client)
    if operation == "SMTP":
        smtp_factory.side_effect = error
    else:
        getattr(smtp_connection, operation).side_effect = error
    monkeypatch.setattr(contact_service.smtplib, "SMTP", smtp_factory)

    response = client.post("/api/contact", json=CONTACT_PAYLOAD)

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Unable to send your message right now. Please try again later."
    }
    assert f"stage={stage}" in caplog.text
    assert f"exception_class={type(error).__name__}" in caplog.text
    assert f"smtp_code={smtp_code}" in caplog.text
    assert f"os_error_number={os_error_number}" in caplog.text
    for sensitive_value in (
        "private",
        "portfolio@gmail.com",
        "owner@example.com",
        "taylor@example.com",
        "test-app-password",
        CONTACT_PAYLOAD["message"],
    ):
        assert sensitive_value not in caplog.text
        assert sensitive_value not in response.text


def test_contact_endpoint_logs_post_tls_ehlo_failure_separately(
    monkeypatch,
    caplog,
) -> None:
    """Post-TLS negotiation (EHLO) failure must be reported as its own stage,
    not as an authentication failure."""
    _configure_smtp(monkeypatch)
    caplog.set_level(logging.INFO, logger=contact_service.__name__)
    smtp_connection = MagicMock()
    smtp_connection.ehlo.side_effect = contact_service.smtplib.SMTPServerDisconnected(
        "private ehlo disconnect"
    )
    smtp_client = MagicMock()
    smtp_client.__enter__.return_value = smtp_connection
    monkeypatch.setattr(contact_service.smtplib, "SMTP", MagicMock(return_value=smtp_client))

    response = client.post("/api/contact", json=CONTACT_PAYLOAD)

    assert response.status_code == 503
    assert "stage=post_tls_ehlo" in caplog.text
    assert "exception_class=SMTPServerDisconnected" in caplog.text
    assert "post_tls_ehlo_code=None" in caplog.text
    assert "post_tls_noop_code=None" in caplog.text
    # Must not have reached login/authentication.
    smtp_connection.login.assert_not_called()
    for sensitive_value in (
        "private",
        "portfolio@gmail.com",
        "owner@example.com",
        "taylor@example.com",
        "test-app-password",
        CONTACT_PAYLOAD["message"],
    ):
        assert sensitive_value not in caplog.text
        assert sensitive_value not in response.text


def test_contact_endpoint_logs_post_tls_noop_failure_separately(
    monkeypatch,
    caplog,
) -> None:
    """Post-TLS NOOP failure must be reported as its own stage with the EHLO
    code preserved, and must not be reported as an authentication failure."""
    _configure_smtp(monkeypatch)
    caplog.set_level(logging.INFO, logger=contact_service.__name__)
    smtp_connection = MagicMock()
    smtp_connection.ehlo.return_value = (250, b"private ehlo response")
    smtp_connection.noop.side_effect = contact_service.smtplib.SMTPServerDisconnected(
        "private noop disconnect"
    )
    smtp_client = MagicMock()
    smtp_client.__enter__.return_value = smtp_connection
    monkeypatch.setattr(contact_service.smtplib, "SMTP", MagicMock(return_value=smtp_client))

    response = client.post("/api/contact", json=CONTACT_PAYLOAD)

    assert response.status_code == 503
    assert "stage=post_tls_noop" in caplog.text
    assert "exception_class=SMTPServerDisconnected" in caplog.text
    assert "post_tls_ehlo_code=250" in caplog.text
    assert "post_tls_noop_code=None" in caplog.text
    # EHLO success code was logged safely (number only, no server text).
    assert "Contact SMTP post-TLS EHLO response_code=250" in caplog.text
    smtp_connection.login.assert_not_called()
    for sensitive_value in (
        "private",
        "portfolio@gmail.com",
        "owner@example.com",
        "taylor@example.com",
        "test-app-password",
        CONTACT_PAYLOAD["message"],
    ):
        assert sensitive_value not in caplog.text
        assert sensitive_value not in response.text


def test_contact_endpoint_logs_authentication_failure_after_post_tls_checks(
    monkeypatch,
    caplog,
) -> None:
    """An auth failure after successful post-TLS EHLO/NOOP must be reported as
    stage=authentication and include the post-TLS response codes."""
    _configure_smtp(monkeypatch)
    caplog.set_level(logging.INFO, logger=contact_service.__name__)
    smtp_connection = MagicMock()
    smtp_connection.ehlo.return_value = (250, b"private ehlo response")
    smtp_connection.noop.return_value = (250, b"private noop response")
    smtp_connection.login.side_effect = contact_service.smtplib.SMTPServerDisconnected(
        "private auth disconnect"
    )
    smtp_client = MagicMock()
    smtp_client.__enter__.return_value = smtp_connection
    monkeypatch.setattr(contact_service.smtplib, "SMTP", MagicMock(return_value=smtp_client))

    response = client.post("/api/contact", json=CONTACT_PAYLOAD)

    assert response.status_code == 503
    assert "stage=authentication" in caplog.text
    assert "exception_class=SMTPServerDisconnected" in caplog.text
    assert "post_tls_ehlo_code=250" in caplog.text
    assert "post_tls_noop_code=250" in caplog.text
    smtp_connection.login.assert_called_once()
    smtp_connection.send_message.assert_not_called()
    for sensitive_value in (
        "private",
        "portfolio@gmail.com",
        "owner@example.com",
        "taylor@example.com",
        "test-app-password",
        CONTACT_PAYLOAD["message"],
    ):
        assert sensitive_value not in caplog.text
        assert sensitive_value not in response.text


def test_contact_endpoint_logs_only_safe_post_tls_response_codes(
    monkeypatch,
    caplog,
) -> None:
    """Post-TLS diagnostic logs must contain only numeric codes, never server
    banner/response text that could be sensitive."""
    _configure_smtp(monkeypatch)
    caplog.set_level(logging.INFO, logger=contact_service.__name__)
    smtp_connection = MagicMock()
    smtp_connection.ehlo.return_value = (250, b"secret-banner-private")
    smtp_connection.noop.return_value = (250, b"secret-noop-private")
    smtp_client = MagicMock()
    smtp_client.__enter__.return_value = smtp_connection
    monkeypatch.setattr(contact_service.smtplib, "SMTP", MagicMock(return_value=smtp_client))

    response = client.post("/api/contact", json=CONTACT_PAYLOAD)

    assert response.status_code == 202
    assert "response_code=250" in caplog.text
    for sensitive_value in (
        "secret-banner-private",
        "secret-noop-private",
        "private",
        "portfolio@gmail.com",
        "owner@example.com",
        "taylor@example.com",
        "test-app-password",
        CONTACT_PAYLOAD["message"],
    ):
        assert sensitive_value not in caplog.text
        assert sensitive_value not in response.text


def test_contact_endpoint_logs_only_missing_configuration_names(
    monkeypatch,
    caplog,
) -> None:
    _configure_smtp(monkeypatch, contact_to_email="")
    caplog.set_level(logging.ERROR, logger=contact_service.__name__)
    smtp_factory = MagicMock()
    monkeypatch.setattr(contact_service.smtplib, "SMTP", smtp_factory)

    response = client.post("/api/contact", json=CONTACT_PAYLOAD)

    assert response.status_code == 503
    assert response.json() == {
        "detail": "Unable to send your message right now. Please try again later."
    }
    assert "stage=configuration" in caplog.text
    assert "exception_class=ContactDeliveryError" in caplog.text
    assert "missing_variables=CONTACT_TO_EMAIL" in caplog.text
    assert "test-app-password" not in caplog.text
    assert "portfolio@gmail.com" not in caplog.text
    assert "owner@example.com" not in caplog.text
    assert "taylor@example.com" not in caplog.text
    assert CONTACT_PAYLOAD["message"] not in caplog.text
    smtp_factory.assert_not_called()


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


def test_contact_endpoint_does_not_process_honeypot_submissions(monkeypatch) -> None:
    def smtp_must_not_be_used(*_args, **_kwargs):
        raise AssertionError("Honeypot submission must not send email")

    monkeypatch.setattr(contact_service.smtplib, "SMTP", smtp_must_not_be_used)
    response = client.post(
        "/api/contact",
        json={**CONTACT_PAYLOAD, "website": "https://example.com"},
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
