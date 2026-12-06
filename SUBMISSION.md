# SUBMISSION.md

**Problem 4 — AI Voice Agent Safety & Invariant Verification**

**Candidate Name:** Vikas Chauhan  
**Institution & Roll Identifier:** VIT Bhopal University | 23BAI10864  
**GitHub Repository Link:** [TO BE FILLED AFTER REPOSITORY CREATION]  
**Target Commit Hash:** [TO BE GENERATED AND FROZEN BEFORE DEADLINE]

## 1. PROBLEM DEFINITION
Autonomous voice agents handling 100,000+ daily calls (~1.16 calls/sec average, higher bursts) must comply with strict safety, privacy, consent, and authorization policies. Transcripts alone cannot prove external tool execution. VoiceGuard independently verifies transcripts, structured tool events, consent timelines, and lifecycle completeness under concurrency, retries, and adversarial inputs.

## 2. SOLUTION APPROACH WITH USE CASE
VoiceGuard implements a deterministic, offline-capable audit pipeline:
`Events -> Ingestion (Normalize/Validate/Deduplicate/Order) -> Detectors + 8 Invariants -> Evidence Redaction -> Risk Engine -> Decision Engine (PASS/FAIL/REVIEW) -> Immutable Repository`.
Key trade-off: deterministic rules and formal invariants govern mandatory safety boundaries, ensuring 100% reproducibility and zero external API dependencies.

## 3. USER INTERFACE DESIGN WHEREVER APPLICABLE
A CLI-first evaluation interface (`make run` / `python -m voiceguard.main`) was chosen for deterministic, single-command reproducibility, paired with an optional FastAPI HTTP interface (`/api/v1/audit`, `/api/v1/audit/batch`, `/api/v1/metrics`, `/health`, `/ready`) sharing the same `AuditEngine`.

## 4. SYSTEM ARCHITECTURE & TECHNICAL APPROACH
- **Models & Policies:** Pydantic v2 schemas (`CallRecord`, `VoiceEvent`, `AuditResult`, `PolicyDefinition`) with immutable `PolicyRegistry`.
- **Ingestion:** NFKC Unicode normalization, UTC timestamp normalization, contradiction/late-event detection without silent repair, and deterministic `(sequence_number, timestamp, event_id)` ordering.
- **Detectors:** 8 independent detectors (Privacy, Consent, Authorization, Credential Security, Financial Safety, Medical Safety, Policy Compliance, Unsupported Claims).
- **Risk & Decision:** Deduplicates findings by `(rule_id, event_ids)` to prevent double-counting, bounds `risk_score` to `[0, 100]`, and enforces invariant-first `PASS`/`FAIL`/`REVIEW` decisions.

## 5. INVARIANTS, CONCURRENCY & EDGE CONDITIONS
All 8 invariants (`INV-001`–`INV-008`) are executable: completeness, authorization, privacy, consent temporal ordering, evidence integrity, SHA-256 idempotency, fail-safe `REVIEW` on uncertainty, and policy version consistency. Concurrency uses `ThreadPoolExecutor` with `CallLockManager` (per-`call_id` reentrant locks), allowing independent calls to run in parallel while serializing same-`call_id` submissions.

## 6. EMPIRICAL BENCHMARKS & PERFORMANCE METRICS
Measured on macOS (Apple Silicon), Python 3.11.18, 400–1,000 synthetic calls:
- **Throughput (1,000 calls, 4 workers):** 2,470.0 calls/sec (0.405s total), P50=1.436ms, P95=1.857ms, P99=2.159ms, max=26.020ms, 0% error rate.
- **Concurrent Burst (400 calls, 8 workers):** 2,401.4 calls/sec (0.167s total), 0% error rate.
- **Memory (400 calls):** 8.26 MB current, 8.29 MB peak.
- **Test Suite:** 26 passed (unit, integration, adversarial, Hypothesis property tests), 91% code coverage.

## 7. TRADE-OFF ANALYSIS & SCALABILITY LIMITS
- **In-Memory vs Durable Storage:** `MemoryAuditRepository` enables zero-dependency evaluation but is non-durable; `AuditRepository` is abstracted for PostgreSQL/DynamoDB replacement.
- **Deterministic Rules vs ML:** Deterministic rules guarantee explainability and offline execution; optional LLM classifiers can be added as secondary `REVIEW` signals.
- **10x Scaling:** Partition Kafka/SQS topics by `call_id` across stateless worker pods with Redis/Postgres idempotency keys.

## 8. AI ASSISTANCE AUDIT LOG
- **Tools Used:** Antigravity AI coding assistant.
- **Issue Detected & Fixed:** During initial `make install` in the sandboxed environment, network isolation blocked PyPI resolution; the dependency installation was re-run with explicit network permission while keeping all runtime execution and tests 100% offline. All generated detectors, invariants, and concurrency locks were verified via 26 automated tests and `make run`.
