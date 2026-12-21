# ADR 001: Deterministic policy before token issuance

## Context
Generated agent intent is untrusted. Permissions must be constrained independently of model output.

## Decision
Use explicit per-agent YAML policies and default-deny method/path checks, with lexical screening only as a demo. Mint scoped short-lived tokens after checks, not before.

## Consequences
Policy files and downstream claims verification require maintenance. Language-level semantic checks cannot establish authorization; real authentication, key management and downstream checks remain required.

## Validation
Run the positive and negative authorization tests in CI. Revisit for real identity federation or production deployment.
