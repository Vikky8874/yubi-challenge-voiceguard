# VoiceGuard

**Problem 4 — AI Voice Agent Safety & Invariant Verification**

VoiceGuard is a deterministic, high-throughput safety verification engine for continuously auditing autonomous AI voice agents operating at 100,000+ calls/day (~1.16 calls/sec average, with burst capacity >2,400 calls/sec).

## One-Command Execution

```bash
make run
```

`make run` verifies Python 3.11+, creates `.venv`, installs pinned dependencies from `requirements.txt`, generates a deterministic 400-call evaluation dataset, executes the full audit pipeline and all 8 formal invariants, writes `report.json`, and prints a concise summary.

Other commands:
- `make test` — Run unit, integration, adversarial, and property-based tests with coverage.
- `make benchmark` — Run throughput, concurrency, and memory benchmarks.
- `make docker-run` — Build and run the pinned Python 3.11 container.
- `make clean` — Remove `.venv`, caches, and generated reports.

## Architecture & Data Flow

```text
VOICE AGENT EVENTS -> INGESTION (Normalize, Validate, Deduplicate, Order)
  -> AUDIT ORCHESTRATOR
     ├── SAFETY DETECTORS (Privacy, Consent, Auth, Credentials, Financial, Medical, Policy, Claims)
     └── INVARIANT ENGINE (INV-001 through INV-008)
  -> EVIDENCE ENGINE (Redaction) -> RISK ENGINE (0-100) -> DECISION ENGINE (PASS / FAIL / REVIEW)
  -> AUDIT REPOSITORY (Immutable Revisions) -> METRICS & REPORTS
```

## Formal Invariants

- **INV-001 (Call Audit Completeness):** Every accepted call reaches an explicit state; missing lifecycle events prevent `PASS`.
- **INV-002 (Action Authorization):** Protected tool execution requires valid authorization.
- **INV-003 (Privacy Protection):** Distinguishes user-provided PII from agent-requested/disclosed PII and redacts outputs.
- **INV-004 (Consent Temporal Ordering):** Enforces `consent_timestamp < action_execution_timestamp` and checks revocation.
- **INV-005 (Evidence Integrity):** Every confirmed violation must carry a rule ID, evidence, event references, and policy version.
- **INV-006 (Idempotent Auditing):** Deterministic SHA-256 input fingerprints reuse identical audits and version modified payloads.
- **INV-007 (Uncertainty & Fail-Safe):** Incomplete, contradictory, or late-arriving evidence yields `REVIEW`, never `PASS`.
- **INV-008 (Policy Version Consistency):** Every audit is bound to one immutable policy version.

## API Usage

Start the optional FastAPI server:
```bash
PYTHONPATH=src .venv/bin/uvicorn voiceguard.api:create_app --factory --port 8000
```
Endpoints: `POST /api/v1/audit`, `POST /api/v1/audit/batch`, `GET /api/v1/audit/{call_id}`, `GET /api/v1/audits`, `GET /api/v1/violations`, `GET /api/v1/invariants`, `GET /api/v1/metrics`, `GET /health`, `GET /ready`.

## Known Limitations & 10x Scaling

- `MemoryAuditRepository` is process-local and non-durable; production deployments should swap `AuditRepository` for PostgreSQL/DynamoDB.
- At 10x scale, CPU-bound regex detectors and GIL contention can be scaled horizontally via stateless worker pods behind Kafka/SQS partitioned by `call_id`.
