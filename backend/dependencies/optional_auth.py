"""Optional authentication dependency.

The curriculum Q&A tool must work for anonymous Year 1 students, so history is
only persisted when a valid bearer token is present.
"""

import logging
from typing import Optional

from fastapi import Depends, HTTPException, Request, status
from schemas.auth import UserResponse

from dependencies.auth import get_bearer_token

logger = logging.getLogger(__name__)


async def get_optional_user(request: Request) -> Optional[UserResponse]:
    """Return the signed-in user when a valid token is supplied, otherwise None."""
    authorization = request.headers.get("Authorization") or ""
    if not authorization.lower().startswith("bearer "):
        return None
    try:
        token = await get_bearer_token(request)
        from core.auth import decode_access_token

        payload = decode_access_token(token)
    except HTTPException:
        return None
    except Exception as error:  # noqa: BLE001 - anonymous access is still allowed
        logger.debug("Optional auth token rejected: %s", type(error).__name__)
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None
    return UserResponse(
        id=user_id,
        email=payload.get("email", ""),
        name=payload.get("name"),
        role=payload.get("role", "user"),
        last_login=None,
    )
