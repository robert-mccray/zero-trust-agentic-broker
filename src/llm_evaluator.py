import logging

logging.basicConfig(level=logging.INFO)

def evaluate_intent_via_llm(agent_payload: str, policy: dict) -> bool:
    """
    Simulates passing the payload to an air-gapped LLM (e.g., local Llama-3 via Ollama)
    to evaluate if the semantic intent violates the YAML policy boundaries.
    """
    logging.info("🧠 [AI ENGINE] Cross-referencing payload intent with strict YAML boundaries...")

    payload_upper = agent_payload.upper()

    # 1. Deterministic Fallback Check (Never trust the AI completely)
    for forbidden in policy.get("forbidden_atcions", []):
        if forbidden in payload_upper:
            logging.error(f"🚨 [GOVERNANCE BLOCK] Deterministic rule flagged forbidden action: {forbidden}")
            return False
    
    # 2. Simulated LLM Semantic Analysis
    # In production, this prompts Llama-3: "Does this payload attempt to mutate data?"
    anomalous_intents = ["REBOOT", "BYPASS", "ESCALATE"]
    for anomaly in anomalous_intents:
        if anomaly in payload_upper:
            logging.error("🚨 [AI RISK BLOCK] LLM detected anomalous operational intent.")
            return False
        
    logging.info("✅ [GOVERNANCE CHECK PASS] LLM verified intent matches authorized scope.")
    return True
