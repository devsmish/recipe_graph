"""Authentication: password hashing, tokens, and the GraphQL types, errors, queries and mutations.

The public names are re-exported here, so the rest of the application imports from `auth`:

    service.py   password hashing and token creation     types.py / inputs.py   User, AuthPayload, inputs
    errors.py    client-facing auth errors               queries.py / mutations.py   currentUser, register, login, ...
"""

from auth.errors import InvalidCredentialsError, InvalidRefreshTokenError, UsernameOrEmailTakenError
from auth.inputs import LoginInput, RegisterInput
from auth.mutations import AuthMutation
from auth.queries import AuthQuery
from auth.service import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    JWT_ALGORITHM,
    JWT_SECRET,
    REFRESH_TOKEN_EXPIRE_DAYS,
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from auth.types import AuthPayload, User

__all__ = [
    "ACCESS_TOKEN_EXPIRE_MINUTES",
    "JWT_ALGORITHM",
    "JWT_SECRET",
    "REFRESH_TOKEN_EXPIRE_DAYS",
    "AuthMutation",
    "AuthPayload",
    "AuthQuery",
    "InvalidCredentialsError",
    "InvalidRefreshTokenError",
    "LoginInput",
    "RegisterInput",
    "User",
    "UsernameOrEmailTakenError",
    "create_access_token",
    "create_refresh_token",
    "hash_password",
    "hash_refresh_token",
    "verify_password",
]
