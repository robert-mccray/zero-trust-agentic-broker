# Zero-Trust Agentic API Broker

**Maturity:** local security-policy simulation, not a production identity provider.

A FastAPI interface demonstrates default-deny agent policy checks before minting a short-lived scoped JWT. The agent header is a synthetic identity for the demo, not authenticated identity. No downstream action is executed and no real LLM call is made.

```mermaid
flowchart LR
  Request[Demo agent request] --> Policy[Explicit YAML policy]
  Policy --> Gate[Method / canonical path / lexical checks]
  Gate -->|Denied| Deny[HTTP 403]
  Gate -->|Allowed| Token[Scoped JWT, max 60 seconds]
```

## Run locally

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
# Set JWT_SECRET_KEY to a disposable random local value in your shell.
python -m uvicorn src.broker:app --host 127.0.0.1 --port 8000
```

Example request:

```bash
curl -X POST http://127.0.0.1:8000/broker/execute \
  -H 'agent-id: billing_agent_v1' -H 'Content-Type: application/json' \
  -d '{"method":"GET","path":"/api/v1/invoices/123","query":""}'
```

## Validation

Tests exercise the allowed scope, signed claims and expiry, forbidden methods, out-of-scope endpoints, malformed paths, unknown identities, denied lexical actions and missing key. CI executes the suite without cloud credentials.

## Trade-offs and security boundaries

- Deterministic method/path authorization is authoritative; lexical screening is supplemental and cannot establish semantic safety.
- Explicit identity-to-policy mapping avoids treating untrusted identity input as a file path.
- The token is scoped to method/path and audience. A real downstream service must verify those claims and authenticate the caller; this demo does not do so.
- Local signing is not OIDC federation. For enterprise adoption, use verified workload identity, centrally managed signing keys, revocation and audited policy updates, rate limits, replay controls, and independent downstream enforcement.

See [Security](SECURITY.md) and [architecture decision](docs/adr/001-deterministic-policy.md).
