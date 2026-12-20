"""GraphQL input types of the auth mutations."""

import strawberry


@strawberry.input(description="Fields required to create a new account.")
class RegisterInput:
    username: str
    email: str
    password: str


@strawberry.input(description="Credentials for logging into an existing account.")
class LoginInput:
    email: str
    password: str
