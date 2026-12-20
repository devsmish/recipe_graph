"""GraphQL mutation fields of the auth API: register, login, refreshToken, logout.

`AuthMutation` is a base class of the root `Mutation` type (schema.py), like `RecipeMutation`.
"""

from datetime import datetime, timezone

import strawberry
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from auth.errors import InvalidCredentialsError, InvalidRefreshTokenError, UsernameOrEmailTakenError
from auth.inputs import LoginInput, RegisterInput
from auth.service import (
    create_access_token,
    create_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from auth.types import AuthPayload, User
from db import async_session_maker
from models import RefreshToken as RefreshTokenModel
from models import User as UserModel


@strawberry.type
class AuthMutation:
    @strawberry.mutation(description="Create a new user account and return auth tokens.")
    async def register(self, input: RegisterInput) -> AuthPayload:
        async with async_session_maker() as session:
            user = UserModel(
                username=input.username,
                email=input.email,
                password_hash=hash_password(input.password),
            )
            session.add(user)

            try:
                # flush (not commit) sends the INSERT and assigns user.id, without
                # ending the transaction — lets catch the unique-constraint
                # violation and turn it into a clean GraphQL error instead of a raw
                # database exception.
                await session.flush()
            except IntegrityError as exc:
                await session.rollback()
                raise UsernameOrEmailTakenError() from exc

            access_token = create_access_token(user.id)
            refresh_token = await create_refresh_token(session, user.id)
            await session.commit()

        return AuthPayload(
            access_token=access_token,
            refresh_token=refresh_token,
            user=User.from_model(user),
        )

    @strawberry.mutation(description="Authenticate with email and password, return auth tokens.")
    async def login(self, input: LoginInput) -> AuthPayload:
        async with async_session_maker() as session:
            result = await session.execute(select(UserModel).where(UserModel.email == input.email))
            user = result.scalar_one_or_none()

            if user is None or not verify_password(input.password, user.password_hash):
                raise InvalidCredentialsError()

            access_token = create_access_token(user.id)
            refresh_token = await create_refresh_token(session, user.id)
            await session.commit()

        return AuthPayload(
            access_token=access_token,
            refresh_token=refresh_token,
            user=User.from_model(user),
        )

    @strawberry.mutation(description="Exchange a valid refresh token for a new access token.")
    async def refresh_token(self, refresh_token: str) -> AuthPayload:
        async with async_session_maker() as session:
            token_hash = hash_refresh_token(refresh_token)
            result = await session.execute(
                select(RefreshTokenModel).where(RefreshTokenModel.token_hash == token_hash)
            )
            token_row = result.scalar_one_or_none()

            now = datetime.now(timezone.utc)
            is_invalid = (
                    token_row is None
                    or token_row.revoked_at is not None
                    or token_row.expires_at < now
            )
            if is_invalid:
                raise InvalidRefreshTokenError()

            user_result = await session.execute(
                select(UserModel).where(UserModel.id == token_row.user_id)
            )
            user = user_result.scalar_one()
            access_token = create_access_token(user.id)

        return AuthPayload(
            access_token=access_token,
            refresh_token=refresh_token,
            user=User.from_model(user),
        )

    @strawberry.mutation(description="Revoke a refresh token, ending that session.")
    async def logout(self, refresh_token: str) -> bool:
        async with async_session_maker() as session:
            token_hash = hash_refresh_token(refresh_token)
            result = await session.execute(
                select(RefreshTokenModel).where(RefreshTokenModel.token_hash == token_hash)
            )
            token_row = result.scalar_one_or_none()

            if token_row is None:
                # Unknown token — logout is idempotent.
                return False

            token_row.revoked_at = datetime.now(timezone.utc)
            await session.commit()

        return True
