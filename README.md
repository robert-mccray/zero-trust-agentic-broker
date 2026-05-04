# 🤖 Zero-Trust Agentic API Broker

The industry is rushing to build autonomous AI Agents, but developers are securing them with legacy, highly privileged API keys. If an agent is prompt-injected or hijacked, the attacker holds a static key to your production database.

This project implements a **Zero-Trust Middleware Broker** designed specifically for Machine-to-Machine (M2M) Agentic workflows. It intercepts AI agent requests, evaluates their semantic intent using an air-gapped LLM, and dynamically mints ephemeral access tokens only if the intent matches a strict YAML policy.

### 📈 Business Impact & Enterprise Security
* **Kills Static API Keys:** Agents do not hold long-lived credentials. They must prove intent to the broker to receive a 60-second ephemeral token.
* **Prevents Prompt Injection Blasts:** If an agent is maliciously instructed to `DROP TABLE`, the broker mathematically denies the execution at the network layer.
* **Deterministic Fallbacks:** AI evaluations are cross-referenced against strict Infrastructure-as-Code (YAML) boundaries to guarantee the AI governance model does not hallucinate permissions.

### 🏗️ System Architecture Flow

1. **The Intercept:** The AI Agent attempts to interact with an internal database API via the FastAPI gateway.
2. **Policy Hydration:** The gateway loads the agent's deterministic YAML policy (e.g., "Allowed: GET /invoices").
3. **Intent Evaluation:** The raw payload is passed to a local LLM Evaluator to determine if the semantic intent of the payload attempts to bypass the allowed scope.
4. **JIT Minting vs. Hard Block:** * If intent is clean: The broker mints an ephemeral OIDC token (60s TTL) and forwards the request.
   * If intent violates policy: The broker throws an HTTP 403 Hard Block and logs the security event.

### 🚀 Quick Start (Local Simulation)

**1. Spin up the Broker environment:**
```bash
docker-compose up -d
```

**2. Observe the Gateway execution logs:
```bash
docker logs -f zero-trust-broker
```

**3. Fire a simulated request (Test the Hard Block):
(Send a payload simulating an agent attempting a forbidden DELETE action)
```bash
curl -X POST "http://localhost:8000/broker/execute" \
     -H "agent-id: billing_agent_v1" \
     -H "Content-Type: application/json" \
     -d '{"query": "DELETE FROM invoices WHERE date < 2024"}'
```
***

### 🔌 Final Connection (Update `broker.py`)
To make sure `src/broker.py` talks to the new files seamlessly, ensure your imports at the top of `src/broker.py` look like this:

```python
from fastapi import FastAPI, HTTPException, Header
import yaml
import logging

# Import the logic from the other files
from src.llm_evaluator import evaluate_intent_via_llm
from src.auth import mint_ephemeral_token

app = FastAPI(title="Zero-Trust Agentic Broker")
logging.basicConfig(level=logging.INFO)

# ... (rest of the broker.py code from the previous step)
```