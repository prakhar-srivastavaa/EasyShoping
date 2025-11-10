from itsdangerous import URLSafeTimedSerializer
from fastapi import Request, Response
from config import SECRET_KEY

serializer = URLSafeTimedSerializer(SECRET_KEY)

def create_session_token(username: str) -> str:
    """Create a session token for the user"""
    return serializer.dumps(username, salt='session')

def verify_session_token(token: str, max_age: int = 3600) -> str:
    """Verify and decode session token"""
    try:
        username = serializer.loads(token, salt='session', max_age=max_age)
        return username
    except:
        return None

def get_current_user_from_cookie(request: Request):
    """Get current user from session cookie"""
    token = request.cookies.get("session_token")
    if token:
        return verify_session_token(token, max_age=86400)  # 24 hours
    return None

def set_session_cookie(response: Response, username: str):
    """Set session cookie"""
    token = create_session_token(username)
    response.set_cookie(
        key="session_token",
        value=token,
        httponly=True,
        max_age=86400,  # 24 hours
        samesite="lax"
    )

def clear_session_cookie(response: Response):
    """Clear session cookie"""
    response.delete_cookie(key="session_token")
