"""GraphQL output types of the auth API."""

import strawberry

from models import User as UserModel


@strawberry.type(description="A registered user of RecipeGraph.")
class User:
    id: strawberry.ID
    username: str
    email: str

    @staticmethod
    def from_model(user: UserModel) -> "User":
        return User(id=strawberry.ID(str(user.id)), username=user.username, email=user.email)


@strawberry.type(description="Tokens issued after a successful registration or login.")
class AuthPayload:
    access_token: str = strawberry.field(
        description="Short-lived JWT — send this with every authenticated request."
    )
    refresh_token: str = strawberry.field(
        description="Long-lived opaque token — use only to obtain a new access token."
    )
    user: User
