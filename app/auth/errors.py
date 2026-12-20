"""Client-facing errors of the auth API (all are `PublicError`, so their messages reach the client)."""

from errors import PublicError


class UsernameOrEmailTakenError(PublicError):
    def __init__(self) -> None:
        super().__init__("Username or email is already taken")


class InvalidCredentialsError(PublicError):
    def __init__(self) -> None:
        super().__init__("Invalid email or password")


class InvalidRefreshTokenError(PublicError):
    def __init__(self) -> None:
        super().__init__("Invalid or expired refresh token")
