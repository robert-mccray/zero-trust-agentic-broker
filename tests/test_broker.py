import os
import unittest
from unittest.mock import patch
import jwt
from fastapi.testclient import TestClient
from src.broker import app

class BrokerTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.header = {"agent-id": "billing_agent_v1"}
        self.key = "test-only-not-a-deployment-signing-key"
        self.env = patch.dict(os.environ, {"JWT_SECRET_KEY": self.key})
        self.env.start()
        self.addCleanup(self.env.stop)

    def call(self, method="GET", path="/api/v1/invoices/123", query="", headers=None):
        return self.client.post("/broker/execute", json={"method": method, "path": path, "query": query},
                                headers=headers if headers is not None else self.header)

    def test_authorized_scope_and_ttl(self):
        r = self.call()
        self.assertEqual(r.status_code, 200)
        claims = jwt.decode(r.json()["ephemeral_token"], self.key, algorithms=["HS256"],
                            audience="local-demo-api", issuer="local-agentic-broker")
        self.assertEqual(claims["sub"], "billing_agent_v1")
        self.assertEqual(claims["method"], "GET")
        self.assertEqual(claims["path"], "/api/v1/invoices/123")
        self.assertEqual(claims["exp"] - claims["iat"], 60)

    def test_denied_actions(self):
        for method, path, query in [
            ("DELETE", "/api/v1/invoices/123", ""),
            ("GET", "/api/v1/admin", ""),
            ("GET", "/api/v1/invoices/../admin", ""),
            ("GET", "/api/v1/invoices/%2e%2e/admin", ""),
            ("POST", "/api/v1/invoices/123", "GRANT ADMIN"),
        ]:
            with self.subTest(method=method, path=path, query=query):
                r = self.call(method, path, query)
                self.assertEqual(r.status_code, 403)
                self.assertNotIn("ephemeral_token", r.json())

    def test_unknown_identity_and_traversal(self):
        for user in ("unknown", "../billing_agent_v1"):
            self.assertEqual(self.call(headers={"agent-id": user}).status_code, 403)

    def test_missing_signing_key(self):
        with patch.dict(os.environ, {"JWT_SECRET_KEY": ""}):
            self.assertEqual(self.call().status_code, 503)

if __name__ == "__main__":
    unittest.main()
