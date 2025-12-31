"""
Hardcoded user data for authentication.
In production, this should be replaced with database-backed user management.
"""

from app.schemas import User

# Hardcoded users for the boutique with their passwords
# You can easily change these passwords as needed
USERS_WITH_PASSWORDS = [
    {
        "id": 1,
        "first_name": "Revathy",
        "last_name": "Jayanbabu",
        "email": "revathyjayanbabu1@gmail.com",
        "password": "happynewyear"
    },
    {
        "id": 2,
        "first_name": "Admin",
        "last_name": "User",
        "email": "admin@rjboutique.com",
        "password": "admin123"
    },
]

# Convert to User objects (without password field)
USERS = [
    User(
        id=u["id"],
        first_name=u["first_name"],
        last_name=u["last_name"],
        email=u["email"]
    )
    for u in USERS_WITH_PASSWORDS
]


def get_user_password(email: str) -> str:
    """Get the plain text password for a user by email."""
    user = next((u for u in USERS_WITH_PASSWORDS if u["email"].lower() == email.lower()), None)
    return user["password"] if user else ""
