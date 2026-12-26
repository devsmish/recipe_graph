"""Tests for loading the settings from the environment (app/config.py)."""

from dataclasses import FrozenInstanceError

import pytest

from config import ConfigError, load_settings

ENV = {
    "JWT_SECRET": "jwt-secret-value",
    "POSTGRES_USER": "app_user",
    "POSTGRES_PASSWORD": "db-password-value",
    "POSTGRES_DB": "app_db",
}


def test_settings_are_built_from_the_environment():
    settings = load_settings({**ENV, "POSTGRES_HOST": "db.local", "POSTGRES_PORT": "6000", "SENTRY_DSN": "dsn"})

    assert settings.database_url == "postgresql+asyncpg://app_user:db-password-value@db.local:6000/app_db"
    assert settings.jwt_secret == "jwt-secret-value"
    assert settings.sentry_dsn == "dsn"


@pytest.mark.parametrize("extra", [{}, {"POSTGRES_HOST": "", "POSTGRES_PORT": "", "SENTRY_DSN": ""}])
def test_optional_variables_have_defaults(extra):
    settings = load_settings({**ENV, **extra})

    assert "@postgres:5432/" in settings.database_url
    assert settings.sentry_dsn is None


def test_explicit_database_url_wins_and_replaces_the_postgres_variables():
    url = "postgresql+asyncpg://u:p@host:5432/db"

    settings = load_settings({"JWT_SECRET": "secret", "DATABASE_URL": url})

    assert settings.database_url == url


def test_all_missing_variables_are_reported_in_one_error():
    with pytest.raises(ConfigError) as error:
        load_settings({})

    for name in ENV:
        assert name in str(error.value)


@pytest.mark.parametrize("name", list(ENV))
def test_empty_variable_counts_as_missing(name):
    with pytest.raises(ConfigError, match=f"variables: {name}\\."):
        load_settings({**ENV, name: ""})


def test_settings_are_immutable():
    settings = load_settings(ENV)

    with pytest.raises(FrozenInstanceError):
        settings.jwt_secret = "other"


def test_secrets_are_not_part_of_the_repr():
    text = repr(load_settings({**ENV, "SENTRY_DSN": "https://key@sentry.example/1"}))

    assert "jwt-secret-value" not in text
    assert "db-password-value" not in text
    assert "sentry.example" not in text
