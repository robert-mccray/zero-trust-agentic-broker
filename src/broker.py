from pathlib import Path
import fnmatch
import os
import re
import yaml
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field
from .auth import mint_ephemeral_token
from .llm_evaluator import evaluate_intent_via_llm

app = FastAPI(title="Agentic Policy Broker - local simulation")
POLICY_DIRECTORY = Path(__file__).resolve().parents[1] / "policies"
# Explicit mapping: an untrusted header is never interpreted as a filesystem path.
POLICIES = {"billing_agent_v1": "billing_agent_policy.yaml"}

class ActionRequest(BaseModel):
    method: str = Field(min_length=1, max_length=12)
    path: str = Field(min_length=1, max_length=1024)
    query: str = Field(default="", max_length=4096)

def load_agent_policy(agent_id: str):
    filename = POLICIES.get(agent_id)
    if not filename:
        raise HTTPException(403, "Agent policy not found. Default deny.")
    try:
        policy = yaml.safe_load((POLICY_DIRECTORY / filename).read_text(encoding="utf-8"))
        if not isinstance(policy, dict) or policy.get("agent_id") != agent_id:
            raise ValueError("Invalid policy")
        for key in ("allowed_methods", "allowed_endpoints", "forbidden_actions"):
            if not isinstance(policy.get(key), list) or not all(isinstance(item, str) for item in policy[key]):
                raise ValueError("Invalid policy")
        ttl = policy.get("max_token_ttl_seconds")
        if type(ttl) is not int or not 1 <= ttl <= 60:
            raise ValueError("Invalid TTL")
        return policy
    except (OSError, yaml.YAMLError, ValueError):
        raise HTTPException(403, "Agent policy unavailable. Default deny.")

def allows_action(action: ActionRequest, policy: dict) -> bool:
    method = action.method.upper()
    # Only canonical API paths; refuse encoded, dot-segment, query, fragment and path traversal forms.
    if not re.fullmatch(r"/[A-Za-z0-9_/-]+", action.path) or "//" in action.path:
        return False
    if method not in policy["allowed_methods"]:
        return False
    if not any(fnmatch.fnmatchcase(action.path, pattern) for pattern in policy["allowed_endpoints"]):
        return False
    return evaluate_intent_via_llm(f"{method} {action.path} {action.query}", policy)

@app.post("/broker/execute")
async def execute_agent_action(action: ActionRequest, agent_id: str = Header(...)):
    policy = load_agent_policy(agent_id)
    if not allows_action(action, policy):
        raise HTTPException(403, "Action violates assigned policy.")
    if not os.getenv("JWT_SECRET_KEY"):
        raise HTTPException(503, "Local demo signing key is not configured.")
    token = mint_ephemeral_token(agent_id, policy["max_token_ttl_seconds"],
                                 method=action.method.upper(), path=action.path)
    return {"status": "authorized", "ephemeral_token": token,
            "expires_in": policy["max_token_ttl_seconds"]}
