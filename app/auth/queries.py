"""GraphQL query fields of the auth API.

`AuthQuery` is a base class of the root `Query` type (schema.py): Strawberry merges its fields into
`Query`, so clients see `currentUser` as an ordinary top-level query.
"""

import strawberry

from auth.types import User
from context import Context


@strawberry.type
class AuthQuery:
    @strawberry.field(description="The currently authenticated user, or null if not logged in.")
    def current_user(self, info: strawberry.Info[Context]) -> User | None:
        user_model = info.context.user
        return User.from_model(user_model) if user_model else None
