"""GraphQL schema: the root Query and Mutation types, assembled from the parts.

The auth and recipe fields live in their own packages (`auth`, `recipes`) as base classes
(`AuthQuery`, `RecipeQuery`, `AuthMutation`, `RecipeMutation`); Strawberry merges their fields into
the root types below. Only the system checks (`hello`, `health`) are declared here.
"""

import strawberry
from sqlalchemy import text

from auth import AuthMutation, AuthQuery
from db import engine
from error_handling import ErrorLoggingExtension
from recipes import RecipeMutation, RecipeQuery


@strawberry.type
class Query(AuthQuery, RecipeQuery):
    @strawberry.field(description="Liveness check — does not touch any dependency.")
    def hello(self) -> str:
        return "RecipeGraph API is alive"

    @strawberry.field(description="Readiness check — verifies a real PostgreSQL connection.")
    async def health(self) -> str:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return "postgres: ok"


@strawberry.type
class Mutation(AuthMutation, RecipeMutation):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation, extensions=[ErrorLoggingExtension])
