"""
Users API router for authentication in the Boutique Management System.
"""

from fastapi import APIRouter, Depends, HTTPException, Response
from app import schemas
from app.auth import create_access_token, get_current_user
from app.users_data import USERS, get_user_password

router = APIRouter(
    prefix="/users",
    tags=["users"],
    responses={404: {"description": "Not found"}},
)


@router.post("/signin", response_model=schemas.User, summary="User Sign In")
async def signin(user_signin: schemas.UserSignIn, response: Response):
    """
    Authenticate a user and return a JWT token.

    **Purpose**: Signs in a user with email and password

    **Input**:
    - email: User's email address
    - password: User's password

    **Output**: User information and JWT token in response header

    **Headers**: Sets `session_id` header with JWT token
    """
    try:
        # Find user by email (case-insensitive comparison)
        matching_user = next(
            (u for u in USERS if u.email.lower() == user_signin.email.lower()),
            None
        )

        if not matching_user:
            raise HTTPException(
                status_code=404,
                detail="User not found with provided email"
            )

        # Get the user's plain text password
        user_password = get_user_password(user_signin.email)

        # Compare passwords directly
        if user_password != user_signin.password:
            raise HTTPException(
                status_code=401,
                detail="Invalid password"
            )

        # Create JWT token
        token = create_access_token(matching_user.id)

        # Set JWT token in response header
        response.headers["session_id"] = token

        # Return the matching user
        return matching_user

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"An error occurred during sign in: {str(e)}"
        )


@router.get("/whoami", response_model=schemas.User, summary="Get Current User")
async def whoami(current_user: schemas.User = Depends(get_current_user)):
    """
    Get the currently authenticated user's information.

    **Purpose**: Returns information about the authenticated user

    **Input**: JWT token in `session_id` header (automatically extracted)

    **Output**: User information

    **Authentication**: Requires valid JWT token in request headers
    """
    return current_user


@router.post("/logout", summary="User Logout")
async def logout(
    response: Response,
    current_user: schemas.User = Depends(get_current_user)
):
    """
    Logout the current user.

    **Purpose**: Logs out the authenticated user

    **Input**: JWT token in `session_id` header (automatically extracted)

    **Output**: Success message

    **Authentication**: Requires valid JWT token in request headers

    Note: The actual token invalidation happens client-side by removing
    the token from storage. This endpoint is provided for consistency.
    """
    return {
        "message": "Successfully logged out",
        "success": True
    }
