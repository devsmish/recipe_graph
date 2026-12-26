"""Application settings, read from the environment once, at import time.

This is the only module that reads `os.environ`; everything else imports `settings` from here.
If required variables are missing, the import fails with one message that names all of them.
"""

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from urllib.parse import quote_plus

JWT_ALGORITHM = "HS256"


class ConfigError(RuntimeError):
    """The environment does not contain everything the application needs."""


@dataclass(frozen=True)
class Settings:
    # repr=False: these values are secrets and must not end up in logs or error reports.
    database_url: str = field(repr=False)
    jwt_secret: str = field(repr=False)
    sentry_dsn: str | None = field(default=None, repr=False)


def _build_database_url(env: Mapping[str, str]) -> str:
    """Build the connection URL from separate POSTGRES_* variables, URL-encoding the
    username and password.

    Not just string interpolation: credentials can contain characters that are reserved
    delimiters in a URL ("@", ":", "/", "%", "#"). An unencoded "@" in a password gets
    misread as the userinfo/host separator, producing a garbage hostname and a confusing
    "Name or service not known" error that has nothing to do with DNS or networking.
    """
    user = quote_plus(env["POSTGRES_USER"])
    password = quote_plus(env["POSTGRES_PASSWORD"])
    host = env.get("POSTGRES_HOST") or "postgres"
    port = env.get("POSTGRES_PORT") or "5432"

    return f"postgresql+asyncpg://{user}:{password}@{host}:{port}/{env['POSTGRES_DB']}"


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Read and validate the settings. An empty variable counts as missing (Docker Compose
    passes an unset variable as an empty string).

    An explicit DATABASE_URL wins over the POSTGRES_* variables, on the assumption that
    whoever sets it has already encoded it correctly.
    """
    if env is None:
        env = os.environ

    database_url = env.get("DATABASE_URL")
    required = ["JWT_SECRET"]
    if not database_url:
        required += ["POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_DB"]

    missing = [name for name in required if not env.get(name)]
    if missing:
        raise ConfigError(
            f"Missing required environment variables: {', '.join(missing)}. "
            "Set them in .env (see .env.example)."
        )

    return Settings(
        database_url=database_url or _build_database_url(env),
        jwt_secret=env["JWT_SECRET"],
        sentry_dsn=env.get("SENTRY_DSN") or None,
    )


settings = load_settings()
