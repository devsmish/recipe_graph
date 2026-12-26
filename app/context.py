"""GraphQL request context.

Extracts and verifies the caller's identity from the Authorization header once per
request, so individual resolvers can read `info.context.user` instead of each one
re-parsing and re-verifying the token itself.
"""

import uuid
from dataclasses import dataclass

import jwt
import strawberry
from fastapi import Request
from sqlalchemy import select
from strawberry.fastapi import BaseContext

from config import JWT_ALGORITHM, settings
from db import async_session_maker
from errors import PublicError
from loaders import Loaders, create_loaders
from models import User as UserModel


class NotAuthenticatedError(PublicError):
    def __init__(self) -> None:
        super().__init__("Authentication required")


@dataclass
class Context(BaseContext):
    """What resolvers get as `info.context`. BaseContext is required by Strawberry for a
    class-based context; it also provides `request`, `response` and `background_tasks`."""

    user: UserModel | None
    loaders: Loaders

    def __post_init__(self) -> None:
        super().__init__()


async def _load_user_from_access_token(token: str) -> UserModel | None:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[JWT_ALGORITHM])
    except jwt.PyJWTError:
        # Expired, malformed, or tampered token — treated the same as "no token at all", so an
        # invalid token just means "proceed as an anonymous caller" rather than an error.
        return None

    if payload.get("type") != "access":
        # A refresh token (or anything else) presented where an access token is
        # expected — reject the same way as an invalid signature.
        return None

    async with async_session_maker() as session:
        result = await session.execute(
            select(UserModel).where(UserModel.id == uuid.UUID(payload["sub"]))
        )
        return result.scalar_one_or_none()


async def get_context(request: Request) -> Context:
    user_model = None
    auth_header = request.headers.get("authorization", "")
    if auth_header.startswith("Bearer "):
        token = auth_header.removeprefix("Bearer ")
        user_model = await _load_user_from_access_token(token)

    # Fresh DataLoaders for every request: their cache must live exactly as long as
    # one request, never be shared between requests (see loaders.py).
    return Context(user=user_model, loaders=create_loaders())


def get_loaders(info: strawberry.Info[Context]) -> Loaders:
    return info.context.loaders


def require_user(info: strawberry.Info[Context]) -> UserModel:
    """Return the authenticated user, or raise NotAuthenticatedError."""
    user = info.context.user
    if user is None:
        raise NotAuthenticatedError()
    return user
