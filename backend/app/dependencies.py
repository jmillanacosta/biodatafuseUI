"""Shared FastAPI dependencies.

``get_owned_identifier_set`` is the single place where identifier-set ownership is
enforced. Every endpoint that accepts a ``set_id`` must depend on it: authentication
alone is not sufficient, because ``set_id`` is a sequential integer and is therefore
trivially enumerable across users.
"""

from fastapi import Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from . import models
from .database import get_db
from .routers.auth import get_current_user
from .services.identifier_service import IdentifierService


async def get_owned_identifier_set(
    set_id: int,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> models.IdentifierSet:
    """Resolve ``set_id`` to an IdentifierSet owned by the authenticated user.

    Raises 404 if it does not exist, 403 if it belongs to somebody else.
    """
    identifier_service = IdentifierService(db)
    identifier_set = await identifier_service.get_identifier_set(set_id)

    if not identifier_set:
        raise HTTPException(status_code=404, detail="Identifier set not found")

    if identifier_set.user_id != current_user.id:
        raise HTTPException(
            status_code=403, detail="Not authorized to access this identifier set"
        )

    return identifier_set
