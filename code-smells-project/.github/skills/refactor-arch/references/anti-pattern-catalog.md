# Anti-pattern Catalog — Refactor Architecture

## Purpose and evidence discipline

Use this reference in Phase 2 to audit any backend stack. Match **behavior and data flow**, not filenames, language-specific syntax, or superficial keywords. Inspect a bounded source range before recording a finding. An indicator is a search lead, **not proof**. Never claim a runtime exploit, a deprecated API, or a regression without appropriate evidence.

For each finding capture: stable ID, severity, concise title, relative path and **current exact line/range**, redacted evidence, impact, actionable remediation, and confidence/verification limits. Report in Brazilian Portuguese as required by the report template. Do not print secret values, card numbers, password hashes, or user data. When one root cause spans multiple files, cite all necessary locations in one finding; split only genuinely independent root causes. Findings must be sorted CRITICAL → HIGH → MEDIUM → LOW. If fewer than five distinct findings exist, say so rather than fabricate or inflate counts.

## Severity calibration

| Severity     | Criteria                                                                                                                                      | Important qualifications                                                              |
| ------------ | --------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| **CRITICAL** | Directly exploitable severe security/data exposure, arbitrary SQL execution, or an extreme architecture collapse that prevents safe operation | Require concrete reachable path and evidence; do not label every large class CRITICAL |
| **HIGH**     | Major MVC/SOLID boundary violation, broken authorization/authentication, unsafe credential handling, or severe state coupling                 | Security issues may be CRITICAL when exposure and impact justify it                   |
| **MEDIUM**   | Material validation, transaction, performance, error-handling, or duplication issue with bounded impact                                       | Raise severity if proven data loss, money movement, or serious exploitability         |
| **LOW**      | Local readability, naming, magic values, unused imports, or low-impact compatibility issue                                                    | Deprecated API severity depends on removal timeline and failure risk                  |

Use the assignment's definitions as the baseline; calibrate severity using actual reachability, deployment context, and business impact. Do not automatically downgrade security flaws merely because a project is a demo. For conditional risks, state the condition and avoid claiming exploitation was demonstrated.

## Catalog of detectable patterns

### AP-01 — Arbitrary SQL execution or SQL injection (CRITICAL)

- **Look for:** HTTP/user input passed as an entire SQL statement; string interpolation/concatenation into SQL; dynamic identifiers built from unchecked input; raw execution helpers.
- **Confirm:** Trace untrusted input to SQL execution without safe parameterization or an explicit allowlist. SQLAlchemy/ORM use alone is not proof of safety; raw SQL may still be unsafe.
- **Impact:** Unauthorized reads/writes, destructive queries, integrity compromise.
- **Remedy:** Remove generic SQL endpoints; use domain-specific authorized operations, bound parameters, and repository boundaries. Identifiers require allowlisting rather than value placeholders.
- **Do not conflate:** A generic SQL execution endpoint and an independent unsafe query may be separate root causes if they expose different attack paths.

### AP-02 — Hardcoded secrets or sensitive-data exposure (CRITICAL/HIGH)

- **Look for:** Fixed application signing keys, database/SMTP passwords, secrets in source; health/debug endpoints returning secrets; logs printing full payment credentials.
- **Confirm:** Identify where the value is used or exposed; redact it in the report. A publishable gateway key prefix does not alone prove it is a private secret.
- **Impact:** Credential compromise, account takeover, privacy or payment-data exposure.
- **Remedy:** Environment/secret-store configuration, safe startup failure when required secrets are absent, redact logs/responses, rotate real exposed credentials.
- **Nuance:** Debug mode and `0.0.0.0` are deployment-dependent risk multipliers, not proof of external exposure.

### AP-03 — Unsafe password storage or password-hash disclosure (CRITICAL/HIGH)

- **Look for:** Plaintext passwords, Base64 used as password protection, MD5/SHA-1 without adaptive password hashing, password fields included in JSON serialization.
- **Confirm:** Follow registration, persistence, login verification, and response serialization. A password hash returned over HTTP is sensitive even when not plaintext.
- **Impact:** Recoverable passwords, offline cracking, account compromise.
- **Remedy:** Adaptive salted hashing (Argon2id, bcrypt, PBKDF2 or framework equivalent), never serialize credentials, and plan legacy-hash migration/rehash on successful login.
- **Nuance:** Do not silently lock out existing users by changing hash verification without a migration path.

### AP-04 — Missing/broken authentication or authorization (CRITICAL/HIGH)

- **Look for:** Admin/report/delete routes without guards; user lookup by email without password/session verification; predictable or unverified tokens; mutations without ownership/role checks.
- **Confirm:** Trace middleware and handler call paths; distinguish authentication (identity) from authorization (permission). Identify public routes that are intentionally public.
- **Impact:** Unauthorized access or modification of accounts, orders, tasks, payments, and reports.
- **Remedy:** Real identity verification, protected route middleware, per-resource ownership/role checks, and negative tests (401/403 as appropriate).
- **Nuance:** Security hardening may intentionally change responses for unauthorized callers; document the contract change.

### AP-05 — God Class / God Module (CRITICAL/HIGH)

- **Look for:** One class/module combines route registration, SQL, business workflows, payment, formatting, reporting, and configuration across domains.
- **Confirm:** Enumerate at least three distinct responsibilities and the concrete methods/lines; size alone is insufficient.
- **Impact:** Severe coupling, difficult testing, unsafe changes.
- **Remedy:** Extract routes, controllers, services, repositories, domain models, and configuration in small steps; avoid hollow layers.
- **Nuance:** CRITICAL only if responsibilities are so collapsed that safe operation is demonstrably compromised; normally HIGH.

### AP-06 — Fat Controller / business logic inside routes (HIGH)

- **Look for:** Route/controller handlers directly compute prices, change stock, send notifications, perform SQL, or implement long workflows.
- **Confirm:** Identify HTTP concerns mixed with domain rules/persistence and the actual call chain.
- **Impact:** Hard-to-test workflows and MVC/SOLID violations.
- **Remedy:** Keep route HTTP-only; controller orchestrates; service owns rules; repository owns persistence; use explicit dependencies where beneficial.
- **Nuance:** Simple CRUD glue does not automatically require a service layer.

### AP-07 — Mixed model, persistence, and presentation responsibilities (HIGH/MEDIUM)

- **Look for:** Model functions handling SQL, validation, stock/payment logic, and HTTP response shaping; ORM entities that expose sensitive fields in serializers.
- **Confirm:** Distinguish legitimate ORM persistence methods from substantial cross-layer workflows.
- **Impact:** Tight coupling and unsafe serialization.
- **Remedy:** Move query orchestration to repositories, workflows to services, request/response validation to schemas/serializers; keep models as domain entities/relationships.

### AP-08 — Unsafe transactions and concurrent updates (MEDIUM/HIGH)

- **Look for:** Multi-step checkout/order/stock updates without atomic transaction; read-check-write sequences vulnerable to races; ignored rollback.
- **Confirm:** Trace the unit of work and database transaction boundaries; note whether concurrency risk is static-only or reproduced.
- **Impact:** Partial checkout, inconsistent orders, oversold stock, duplicate side effects.
- **Remedy:** Transaction boundaries around related writes, rollback on failure, atomic conditional updates/locking appropriate to database; avoid irreversible external side effects inside retried transactions.
- **Nuance:** Upgrade to HIGH if material integrity or financial loss is demonstrated; don't claim a race was reproduced from code reading alone.

### AP-09 — N+1 queries / inefficient report loading (MEDIUM)

- **Look for:** SQL/ORM lookups inside loops; all-record loads followed by per-user queries or Python-side counts.
- **Confirm:** Show the parent collection query and repeated child query with exact lines; distinguish cached relationships or eager loading.
- **Impact:** Query count, latency, and memory growth with dataset size.
- **Remedy:** Joins/eager loading, grouped aggregation, batched queries, pagination as appropriate.

### AP-10 — Inconsistent or missing input validation (MEDIUM)

- **Look for:** Create/update accepting different invalid values; unvalidated IDs, email, quantities, body sizes, payment fields; business validation only in one route.
- **Confirm:** Compare actual request paths and validation checks; avoid speculative validation claims.
- **Impact:** Bad data, unexpected failures, abuse of expensive paths.
- **Remedy:** Shared schema/validation at boundary plus invariant checks in services; sensible request limits.

### AP-11 — Swallowed errors / inconsistent HTTP error handling (MEDIUM/LOW)

- **Look for:** Bare `except`, empty catches, ignored DB callback errors, success responses after failure, leaking stack traces.
- **Confirm:** Trace error to HTTP outcome and logging/rollback behavior.
- **Impact:** False success, hidden faults, difficult diagnosis.
- **Remedy:** Specific exception types, rollback, central error handler, safe consistent status codes and structured logs.
- **Nuance:** A bare catch is not automatically a separate finding for every occurrence.

### AP-12 — Mutable global state or tight coupling (HIGH/MEDIUM/LOW)

- **Look for:** Cross-request mutable maps/lists, global DB cursors, implicit singleton state, hardcoded dependency creation inside handlers.
- **Confirm:** Determine mutability, sharing scope, concurrency behavior, and business consequences.
- **Impact:** State leakage, flaky tests, races, poor isolation.
- **Remedy:** Request-scoped dependencies, explicit composition root, durable persistence where needed.
- **Nuance:** Unused global variable is LOW; mutable state affecting requests may be HIGH. Do not assign LOW automatically.

### AP-13 — Duplicated rules, magic numbers, unclear names, unused code (LOW/MEDIUM)

- **Look for:** Repeated calculations/validation, unexplained constants, unused imports, non-descriptive identifiers.
- **Confirm:** Cite both duplicate ranges or the concrete local instance; check whether apparent repetition has different semantics.
- **Impact:** Drift, maintainability, mistakes.
- **Remedy:** Extract shared rules/constants; remove unused code; rename minimally.
- **Nuance:** Repeated critical validation logic may be MEDIUM; ordinary naming/unused imports are LOW.

### AP-14 — Deprecated/legacy APIs (LOW/MEDIUM/HIGH depending on breakage)

- **Look for:** APIs marked deprecated/legacy by the _installed or declared version's official documentation_, runtime warnings, or release notes; distinguish direct code usage from transitive deprecated packages.
- **Confirm:** Record exact callsite and API name, relevant library/runtime version, evidence of deprecation, and supported replacement. If version or status is unknown, mark **requires verification**, not confirmed.
- **Example (SQLAlchemy 2.x):** `User.query.get(user_id)` / `Task.query.get(task_id)` → `db.session.get(User, user_id)` / `db.session.get(Task, task_id)` where compatible with the application's session setup.
- **Example (Python):** `datetime.utcnow()` is deprecated starting in Python 3.12; prefer timezone-aware `datetime.now(timezone.utc)` only after verifying datetime storage/serialization compatibility. Do not automatically classify it as deprecated without the relevant runtime context.
- **Impact:** Warnings, migration cost, future breakage.
- **Remedy:** Use the documented modern API with compatibility tests; avoid broad dependency upgrades solely to remove a warning.
- **Nuance:** Deprecated transitive dependencies in `package-lock.json` are a dependency-maintenance observation, not proof of direct deprecated API use.

## Targeted inspection hints (examples, not mandatory commands)

| Question                    | Search leads                                                         | Confirm by reading                            |
| --------------------------- | -------------------------------------------------------------------- | --------------------------------------------- |
| Is SQL user-controlled?     | `execute(`, `raw(`, `f"SELECT`, template literals, concatenation     | Input source → query sink → parameterization  |
| Are secrets exposed?        | `SECRET_KEY`, `password`, `smtp`, `console.log`, `print`, `health`   | Real value use, log/response destination      |
| Are guards present?         | `before_request`, decorators, `middleware`, `auth`, `jwt`, `session` | Route registration and actual guard execution |
| Are responsibilities mixed? | routes, handlers, `query`, `commit`, business calculations           | Concrete flow and imports                     |
| Are queries repeated?       | `for`, `.map`, `.forEach`, `.all()`, `.get()`                        | Loop body and database call behavior          |
| Are APIs legacy?            | warnings, `query.get`, release docs                                  | Version + callsite + documented replacement   |

## Audit selection and refactoring priorities

1. **Audit breadth:** Inspect enough distinct evidence-backed categories to reach at least five findings where they exist, including ≥1 CRITICAL/HIGH, ≥2 MEDIUM, and ≥2 LOW when genuinely supported. The minimum is a reporting target, not a license to invent findings.
2. **Refactoring depth:** Propose approximately five high-value fixes **when feasible**; prioritize critical security, authorization, credential handling, transaction safety, and genuine MVC separation. A single cohesive fix may address multiple findings; do not force five unrelated patches.
3. **Architecture:** At minimum, verify route/view, controller, model/domain, service and repository responsibilities where justified, clear entry point/configuration, and centralized errors. Existing well-separated layers should be reused.
4. **Preservation:** Capture endpoints and baseline before edits. Do not keep unsafe endpoints accessible solely to preserve compatibility; document intentional 401/403/404 changes and test them.
5. **Deferred work:** Record remaining findings and verification limits explicitly. Never claim zero anti-patterns or full test coverage without evidence.

## Audit quality gate before requesting approval

- Every finding has a unique ID, a real root cause, current path/line, and non-sensitive evidence.
- Counts match the findings; severity ordering is correct; no duplicates used to inflate totals.
- At least five distinct findings if available; the assignment severity distribution is checked and shortfalls explained.
- Deprecated API check is recorded even if none is confirmed.
- Proposed MVC changes are specific to observed architecture, not folder creation for its own sake.
- Phase 3 plan is scoped, ranked, testable, and distinguishes required security behavior changes.
- Phase 2 creates only the Markdown audit report and **stops for explicit approval**.
