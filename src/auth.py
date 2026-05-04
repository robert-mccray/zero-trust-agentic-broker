import jwt 
import datetime
import os
import logging

# In production, this is pulled securely from Azure Key Vault
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "simulation_secret_do_not_use_in_prod")

def mint_ephemeral_token(agent_id: str, ttl_seconds: int=60) -> str:
    """
    Mints a short-lived OIDC-style JWT.
    Forces the AI agent to re-authenticate and re-prove intent frequently.
    """
    logging.info(f"🔐 [IDENTITY MESH] Minting ephemeral token for {agent_id}. Expires in {ttl_seconds}s.")

    payload = {
        "sub": agent_id,
        "role": "autonomus_agent",
        "iat": datetime.datetime.utcnow(),
        "exp": datetime.datetime.utcnow() + datetime.timedelta(seconds=ttl_seconds)
    }

    # Encode the token
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return token
