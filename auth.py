import json
import os
from datetime import datetime

USERS_FILE = os.path.join(os.path.dirname(__file__), "users.json")

def load_users():
    """Load users from JSON file."""
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_users(users_data):
    """Save users to JSON file."""
    try:
        with open(USERS_FILE, "w", encoding="utf-8") as f:
            json.dump(users_data, f, indent=2)
        return True
    except Exception:
        return False

def initialize_default_users():
    """Create default users if users.json doesn't exist."""
    if not os.path.exists(USERS_FILE):
        default_users = {
            "admin": {
                "password": "admin123",
                "created_at": datetime.utcnow().isoformat(),
                "role": "admin"
            },
            "user1": {
                "password": "password1",
                "created_at": datetime.utcnow().isoformat(),
                "role": "user"
            },
            "user2": {
                "password": "password2",
                "created_at": datetime.utcnow().isoformat(),
                "role": "user"
            }
        }
        save_users(default_users)
        return default_users
    return load_users()

def verify_login(username, password):
    """Verify username and password."""
    users = load_users()
    if username in users:
        if users[username]["password"] == password:
            return True
    return False

def get_user_info(username):
    """Get user information."""
    users = load_users()
    return users.get(username, None)
