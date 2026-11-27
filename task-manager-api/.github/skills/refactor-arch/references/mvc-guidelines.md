# MVC Architecture Guidelines

## Purpose

Define technology-neutral, testable architectural boundaries for Phase 3 of `refactor-arch`. Apply these rules to the _observed_ application and the explicitly approved audit plan. Do not treat directory names alone as evidence of MVC compliance.

## 1. Target responsibilities

| Layer                               | Owns                                                                                                                                     | Must not own                                                                 |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| Routes / Views (HTTP adapters)      | Route registration, request parsing, authentication middleware integration, calling controllers, response serialization and status codes | SQL, business decisions, multi-step domain workflows                         |
| Controllers                         | Coordinating a request/use case, calling services, selecting HTTP-facing outcomes through adapters                                       | Raw SQL, direct DB connections, complex domain rules                         |
| Services                            | Business rules, authorization decisions, cross-entity workflows, transaction coordination, calls to repositories or external gateways    | Framework-specific HTTP request/response objects, route registration         |
| Repositories                        | Database queries, ORM operations, persistence and transactional primitives                                                               | HTTP responses, user-facing formatting, business pricing or permission rules |
| Models / Domain                     | Entities, relationships, domain invariants and simple domain behavior                                                                    | Route registration, HTTP responses, ad hoc infrastructure setup              |
| Config / Composition root           | Environment-derived settings, dependency wiring, application initialization                                                              | Embedded secrets, domain workflows                                           |
| Middleware / Error handlers         | Cross-cutting authentication enforcement, request validation hooks, error-to-HTTP mapping, safe logging                                  | Domain workflows or unrestricted exception suppression                       |
| Schemas / Serializers (when useful) | Input shape validation and safe output representation                                                                                    | Database writes, authorization policy                                        |

`Routes/Views` means HTTP endpoints for backend APIs; it does not require server-rendered HTML templates. Services and repositories are supporting layers for robust MVC, not separate architectural patterns that replace MVC.

## 2. Allowed dependency direction

Preferred flow: `HTTP route -> controller -> service -> repository -> model/database`.

- A controller may call a small domain/model operation when appropriate, but must not issue raw SQL or open a database connection.
- A service may depend on repository interfaces, models and domain helpers, but not on HTTP route modules.
- Repositories may depend on the ORM, database adapter and models, but not on controllers, services or HTTP response helpers.
- Dependency injection can be constructor-based, factory-based or explicit composition; do not force a new DI framework.
- Avoid circular imports and hidden global mutable state. Keep application initialization in one clear composition root.
- Framework-required integration (e.g. ORM models registered at app startup) is permitted when documented; do not impose rigid layering that breaks framework behavior.

## 3. Minimal, proportional MVC migration

1. Map the existing entry point, routes, business operations, persistence, config, and errors before moving code.
2. Keep existing folders and modules that already satisfy the boundaries. Rename or move only when necessary.
3. Introduce `controllers/`, `services/`, `repositories/`, `config/`, `schemas/` or `middlewares/` only when a real responsibility needs extraction. Avoid empty modules and boilerplate.
4. Prefer one coherent domain slice at a time (e.g. products, checkout, tasks). Preserve public function/route contracts through adapters when feasible.
5. Extract SQL and database connections from routes/controllers into repositories; extract workflow decisions into services; keep routes thin.
6. Isolate environment configuration and replace hardcoded secrets with required environment values or safe development-only defaults. Do not generate or commit real secrets.
7. Add central exception handling with correct HTTP status codes and sanitized error responses. Keep actionable diagnostic details in safe logs.
8. Keep existing ORM and database technology unless the approved plan explicitly requires change. Avoid unrelated package upgrades.

## 4. Security and transaction boundaries

- Authenticate before privileged actions; authorize each resource operation at an appropriate boundary. Ownership checks belong in a service or policy component, with enforcement integrated into the HTTP flow.
- Passwords must use a password-specific salted hash with an appropriate work factor; never use plaintext, Base64 or MD5 for new passwords. Legacy hash migration must be explicitly planned and tested, not assumed complete.
- Never include password hashes, secrets, full card numbers or other sensitive fields in HTTP serializers, reports or logs.
- Parameterize SQL and constrain dynamic identifiers to explicit allowlists; never interpolate untrusted values into SQL syntax.
- For multi-step writes, define a single transaction boundary and rollback behavior; ensure database and framework semantics are understood. For external payment gateways, do not claim atomicity across network calls and database transactions—document idempotency/compensation needs.
- A security correction may legitimately change unauthorized responses (e.g. 200 to 401/403). Record this as an intentional contract change and test both authorized and unauthorized cases.

## 5. Framework adaptation without hardcoding

### Python / Flask

- Routes/Blueprints remain HTTP adapters; Flask application factory or equivalent serves as composition root when beneficial.
- SQLAlchemy repositories may use sessions and ORM queries; raw `sqlite3` repositories must use parameter binding and controlled transaction scopes.
- Preserve Flask endpoint paths, methods, CORS behavior where safe, response shapes and database initialization semantics.
- For SQLAlchemy 2.x, prefer supported session APIs when a deprecated legacy API is confirmed; verify versions before changing code.

### Node.js / Express

- Routers register endpoints and delegate to controllers; controllers invoke services; repositories encapsulate `sqlite3`/ORM calls.
- Express error middleware handles errors centrally; account for asynchronous errors and the installed Express version.
- Preserve module format (CommonJS vs ESM), startup command, async callback/promise behavior and HTTP contracts.
- Ensure asynchronous database operations complete before success responses; transactional boundaries must account for the selected database driver.

These are examples, not stack detection shortcuts. Infer the actual stack and conventions from Phase 1 evidence.

## 6. Verification gates (mandatory)

For each approved refactoring slice, inspect the resulting code and answer:

- [ ] Are routes thin, with no substantive business logic or raw SQL?
- [ ] Do controllers orchestrate without directly executing SQL or opening database connections?
- [ ] Do services own domain decisions and authorization, without HTTP request/response dependencies?
- [ ] Do repositories isolate queries, persistence and database-specific concerns?
- [ ] Are models focused on entities/invariants, without exposing sensitive fields through default serialization?
- [ ] Is config environment-driven, with no committed secrets?
- [ ] Are errors handled centrally without false success responses or secret leakage?
- [ ] Are dependency directions sensible, without newly introduced circular imports?
- [ ] Does the application boot, and have the original endpoints been exercised using safe test data?
- [ ] Have changed security behaviors been tested with both permitted and rejected requests?

Do not mark a gate as passed based solely on a directory existing. Report `PASS`, `FAIL`, or `NOT VERIFIED` with evidence. A partial result must be labeled `PARCIALMENTE_CONCLUIDA`, not complete.

## 7. Scope and efficiency guardrails

- Follow the findings and acceptance criteria approved in the Phase 2 report. Target approximately five meaningful fixes where feasible, but do not manufacture fixes or risk application stability to hit a number.
- Prefer minimal patches over full rewrites. Reuse existing libraries, tests and infrastructure.
- Avoid re-reading the full repository; inspect only affected modules and their callers/dependencies.
- Run focused syntax/import checks after each cohesive slice, then boot and endpoint smoke tests at the end.
- Track each changed file against one or more approved findings; defer unrelated cleanups.
- Do not report zero remaining anti-patterns unless a sufficiently comprehensive re-audit actually supports that claim.
