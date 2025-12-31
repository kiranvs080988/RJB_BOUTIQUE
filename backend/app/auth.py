"""
Authentication utilities for JWT token creation and validation.
"""

from datetime import datetime, timedelta
from typing import Optional
import jwt
from jwt import ExpiredSignatureError, InvalidTokenError
from fastapi import HTTPException, Request

from app.config import settings

# Import User model and users data
from app.schemas import User
from app.users_data import USERS


def create_access_token(user_id: int) -> str:
    """
    Create a JWT access token for a user.

    Args:
        user_id: The user's ID to include in the token

    Returns:
        str: The encoded JWT token
    """
    token_data = {
        "sub": str(user_id),
        "exp": datetime.utcnow() + timedelta(seconds=settings.jwt_expiry_secs)
    }
    return jwt.encode(
        token_data,
        settings.secret_key,
        algorithm="HS256"
    )


async def get_current_user(request: Request) -> User:
    """
    Dependency to extract and validate the current user from JWT token.

    This function checks for the session_id in the request headers,
    validates the JWT token, and returns the associated user.

    Args:
        request: The FastAPI request object

    Returns:
        User: The authenticated user

    Raises:
        HTTPException: If authentication fails for any reason
    """
    # Check for session_id header
    jwt_token = request.headers.get("session_id")

    if not jwt_token:
        raise HTTPException(
            status_code=401,
            detail="Not authenticated"
        )

    try:
        # Decode the JWT token
        payload = jwt.decode(
            jwt_token,
            settings.secret_key,
            algorithms=["HS256"]
        )

        # Get user_id from token
        user_id = int(payload.get("sub"))

        # Find user in our hardcoded data
        user = next(
            (u for u in USERS if u.id == user_id),
            None
        )

        if not user:
            raise HTTPException(
                status_code=401,
                detail="User not found"
            )

        return user

    except ExpiredSignatureError:
        raise HTTPException(
            status_code=401,
            detail="Token has expired"
        )
    except InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Could not validate credentials"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="An internal server error occurred"
        )
