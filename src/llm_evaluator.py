import re

def evaluate_intent_via_llm(agent_payload: str, policy: dict) -> bool:
    """Deterministic demonstration ONLY; no LLM request is made."""
    terms = policy.get("forbidden_actions", [])
    if not isinstance(terms, list) or not all(isinstance(term, str) for term in terms):
        return False
    # A lexical safeguard is not a SQL parser or prompt-injection detector.
    blocked = {term.upper() for term in terms} | {"REBOOT", "BYPASS", "ESCALATE"}
    return not any(re.search(r"\b" + re.escape(term) + r"\b", agent_payload.upper()) for term in blocked)
