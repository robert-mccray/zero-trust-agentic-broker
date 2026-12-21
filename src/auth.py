from datetime import datetime, timedelta, timezone
import os
import jwt

def mint_ephemeral_token(agent_id: str, ttl_seconds: int = 60, *, method: str, path: str) -> str:
    secret = os.getenv("JWT_SECRET_KEY")
    if not secret:
        raise ValueError("JWT_SECRET_KEY is required")
    if type(ttl_seconds) is not int or not 1 <= ttl_seconds <= 60:
        raise ValueError("Token TTL must be between one and sixty seconds")
    now = datetime.now(timezone.utc)
    return jwt.encode({"sub": agent_id, "iss": "local-agentic-broker", "aud": "local-demo-api",
                       "method": method, "path": path, "iat": now,
                       "exp": now + timedelta(seconds=ttl_seconds)}, secret, algorithm="HS256")
