from fastapi import FastAPI, HTTPException, Header, Depends
import yaml
import logging

app = FastAPI(title="Zero-Trust Agentic Broker")
logging.basicConfig(level=logging.INFO)

# --- 1. Load the Strict Deterministic Policy ---
def load_agent_policy(agent_id: str):
    """Loads the strict YAML boundaries for the specific AI Agent."""
    # Example: The billing agent can only READ invoices, never DELETE.
    try:
        with open(f"policies/{agent_id}_policy.yaml", "r") as file:
            return yaml.safe_load(file)
    except FileNotFoundError:
        raise HTTPException(status_code=403, detail="Agent policy not found. Default Deny.")
    
# --- 2. The AI Intent Evaluator (Simulated Air-Gapped LLM) ---
def evaluate_intent(agent_payload: str, policy: dict) -> bool:
    """
    Passes the Agent's raw request to a local LLM evaluate if the
    semantic intent violates the YAML policy boundaries.
    """
    logging.info("🧠 [AI GOVERNANCE] Evaluating Agent Intent...")

    # In production, this is a call to a local Llama-3 or similar model.
    # We ask the LLM: "Does this payload intend to mutate data outside the allowed scope?"
    forbidden_actions = ["DROP", "DELETE", "UPDATE_PERMISSIONS"]

    for action in forbidden_actions:
        if action in agent_payload.upper():
            logging.error(f"🚨 [VIOLATION] Agent attempted forbidden action: {action}")
            return False
    return True # Intent is safe and within policy

# --- 3. The Zero-Trust Intercept (The Gateway) ---
@app.post("/broker/execute")
async def execute_agent_action(
    agent_id: str = Header(..., description="The ID of the calling AI Agent"),
    payload: dict = dict,
):
    """
    The main intercept. No static API keys allowed.
    Intent must be proven before a token is minted.
    """
    # Step 1: Load the strict boundaries
    policy = load_agent_policy(agent_id)

    # Step 2: Evaluate intent against policy
    is_authorized = evaluate_intent(str(payload), policy)

    if not is_authorized:
        # HARD BLOCK. Do not execute. Do not mint token.
        raise HTTPException(
            status_code=403,
            detail="Agentic Action Denied: Intent violates assigned YAML policy bounds."
        )
    
    # Step 3: Mint Ephemeral Token (Simulated)
    logging.info(f"✅ [AUTHORIZED] Minting 60-second ephemeral token for {agent_id}")
    ephemeral_token = "ey...short_lived_jwt..."

    return {
        "status": "success",
        "message": "Action vetted and authorized.",
        "ephemeral_token": ephemeral_token
    }