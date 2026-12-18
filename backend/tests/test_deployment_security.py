from pathlib import Path

import re


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]


def test_database_is_private_and_backend_is_only_published_on_loopback():
    compose = (REPOSITORY_ROOT / "docker-compose.yml").read_text()
    database = compose.split("  db:\n", 1)[1].split("  backend:\n", 1)[0]
    assert "ports:" not in database
    published = re.findall(r'^      - "([^"]*:8000)"$', compose, re.MULTILINE)
    assert published == ["127.0.0.1:${BACKEND_PORT:-8000}:8000"]
    assert "network_mode:" not in compose


def test_all_deployment_entrypoints_disable_uvicorn_access_log():
    paths = (
        REPOSITORY_ROOT / "backend" / "Dockerfile",
        REPOSITORY_ROOT / "docker-compose.yml",
        REPOSITORY_ROOT / "render.yaml",
    )

    for path in paths:
        contents = path.read_text(encoding="utf-8")
        assert "uvicorn" in contents
        assert "--no-access-log" in contents


def test_production_template_supports_current_settings_without_legacy_cors(monkeypatch):
    from dotenv import dotenv_values
    from app.core.config import Settings

    values = dotenv_values(REPOSITORY_ROOT / "deploy" / ".env.production.template")
    required = (
        "DATABASE_URL",
        "POSTGRES_PASSWORD",
        "SECRET_KEY",
        "AMOCRM_CLIENT_ID",
        "AMOCRM_CLIENT_SECRET",
        "AMOCRM_REDIRECT_URI",
        "PUBLIC_BASE_URL",
    )
    for key in required:
        assert key in values
        assert values[key] == "", f"{key} must require operator configuration"
    assert values["ALLOWED_ORIGINS"] == "[]"
    assert "CORS_ORIGINS" not in values
    values.update(
        DATABASE_URL="postgresql://test:test@db/test",
        SECRET_KEY="synthetic-production-key-at-least-32-characters",
        AMOCRM_CLIENT_ID="synthetic-client-id",
        AMOCRM_CLIENT_SECRET="synthetic-client-secret",
        AMOCRM_REDIRECT_URI="https://example.invalid/callback",
        PUBLIC_BASE_URL="https://example.invalid",
    )
    kwargs = {
        key: value
        for key, value in values.items()
        if key in Settings.model_fields and key != "ALLOWED_ORIGINS"
    }
    for serialized, expected in (
        (values["ALLOWED_ORIGINS"], []),
        (
            '["https://one.amocrm.ru","https://two.amocrm.ru"]',
            ["https://one.amocrm.ru", "https://two.amocrm.ru"],
        ),
    ):
        monkeypatch.setenv("ALLOWED_ORIGINS", serialized)
        settings = Settings(
            _env_file=None, ENVIRONMENT="production", DEBUG=False, **kwargs
        )
        assert settings.ALLOWED_ORIGINS == expected
        assert settings.PUBLIC_BASE_URL == "https://example.invalid"


def test_nginx_safe_access_log_is_inherited_by_every_server_block():
    contents = (REPOSITORY_ROOT / "deploy" / "nginx-template.conf").read_text(
        encoding="utf-8"
    )

    first_server = contents.index("server {")
    safe_access_log = contents.index(
        "access_log /var/log/nginx/access.log timesheet_safe;"
    )
    assert "$timesheet_access_uri" in contents
    assert safe_access_log < first_server
