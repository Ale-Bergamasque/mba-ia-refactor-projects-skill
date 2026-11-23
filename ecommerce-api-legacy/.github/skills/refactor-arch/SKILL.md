---
name: refactor-arch
description: Analyze, audit, and incrementally refactor legacy backend applications into MVC architecture across languages and frameworks. Use when asked to run refactor-arch, audit architecture and security, or perform an approved MVC refactoring.
---

# Refactor Architecture Skill

## Mission

Analyze a legacy backend project, audit architectural/security/quality issues, then refactor high-impact problems into an MVC-based architecture while preserving verified application behavior. Be technology-agnostic: infer conventions from the actual stack, not from a hardcoded project name.

## Non-negotiable rules

1. Run phases in order: Analysis -> Audit -> explicit human approval -> Refactoring/Validation.
2. Phases 1 and 2 are read-only for application source and configuration. Phase 2 may create/update only its audit Markdown report after inspecting the target repository; do not modify application code, dependencies, tests, or runtime data before approval.
3. STOP after Phase 2 and request explicit approval. Do not interpret general instructions to run the skill as approval for Phase 3. If approval is ambiguous, stop.
4. Never invent findings, line numbers, tests, endpoint behavior, or successful validation. A finding needs observed evidence and precise current file/line references.
5. Report at least five distinct verified findings when they exist, including at least one CRITICAL/HIGH, two MEDIUM and two LOW where supported. If fewer exist, report the actual number and mark the minimum unmet. Never split one root cause into duplicates to reach a quota.
6. Prioritize CRITICAL/HIGH security and MVC boundary violations. Aim to resolve at least five high-value findings when feasible, but five fixes are not an acceptance requirement; correctness and application behavior take precedence.
7. Implement genuine MVC separation: routes/views handle HTTP, controllers orchestrate requests, services own business rules, repositories own persistence, models represent domain data, config owns environment settings, and errors are centrally handled. Do not add empty/artificial layers.
8. Preserve existing endpoint routes, request/response contracts and domain behavior unless a security fix requires a documented change. Never preserve an exploitable behavior solely for backward compatibility.
9. Do not claim all problems were fixed. Record resolved, partially resolved, deferred, and unverified findings.
10. Do not print secrets or sensitive payment/personal data in reports or logs. Never commit real credentials.
11. Avoid unrelated changes, wholesale rewrites, broad dependency upgrades, and new dependencies unless necessary and justified.
12. Use minimal targeted reads and commands to conserve agent context and tool budget. Do not repeatedly dump the whole repository.

## Reference loading (progressive disclosure)

Read only the references needed for the current phase, from this skill directory:

- Phase 1: `project-analysis.md`
- Phase 2: `anti-pattern-catalog.md`, `audit-report-template.md`
- Phase 3: `mvc-guidelines.md`, `refactoring-playbook.md`
  If a referenced file is missing, stop and report which file is required; do not improvise its mandatory rules.

## Phase 1 — Project analysis (read-only)

1. Determine repository root and target project root from the current working directory. Never scan sibling projects unless requested.
2. Inspect relevant manifests, entry points, source tree, configuration and database definitions. Exclude `.git`, dependencies, virtual environments, generated files, build outputs, caches and vendored code.
3. Detect language, framework/version (only when evidenced), database/ORM, dependencies, domain, entry point, source-file count, current architecture and existing test commands.
4. Map route -> controller/handler -> business logic -> persistence and list existing HTTP endpoints, methods, authentication assumptions and observable response contracts. Where unknown, mark unknown.
5. Print a concise `PHASE 1: PROJECT ANALYSIS` summary with evidence paths. Do not modify files.

## Phase 2 — Architecture audit (no application changes)

1. Read `anti-pattern-catalog.md` and inspect the relevant source ranges. Check architecture, SOLID, security, transactions, input validation, performance, error handling, quality, and deprecated APIs.
2. Classify findings as CRITICAL, HIGH, MEDIUM, LOW using the catalog and the actual impact. Identify deprecated API usage separately from merely outdated/transitive dependencies.
3. Each finding must contain: unique ID, severity, title, exact relative path and line/range, observed evidence (redacted if sensitive), risk/impact, concrete recommendation, and confidence/verification limits where relevant.
4. Consolidate duplicate manifestations of the same root cause when appropriate. Sort by severity, then impact.
5. Produce a focused MVC target design and a prioritized Phase 3 plan: what will change, what will stay unchanged, expected contract/security changes, risks, and tests. Identify approximately five high-value fixes where feasible; do not promise to fix every finding.
6. Save the audit report following `audit-report-template.md`. If the repository is the three-project assignment, place reports at the parent repository's `reports/audit-project-1.md`, `audit-project-2.md`, or `audit-project-3.md` according to the current project. Otherwise use `reports/audit-<project-name>.md` in the repository root. Create only the report directory/file in this phase.
7. Display summary counts and the proposed plan, then ask: `Phase 2 concluída. Aprova executar a Fase 3 conforme o plano apresentado? (sim/não)`.
8. STOP. No code edits, dependency installation, migrations, test-data writes or destructive commands until the user explicitly approves.

## Phase 3 — Incremental MVC refactoring (only after explicit approval)

1. Read `mvc-guidelines.md` and `refactoring-playbook.md`. Verify the approved plan and current Git working tree. Do not overwrite unrelated user changes. If code changed since the audit, recheck affected evidence and scope.
2. Capture baseline behavior before editing where feasible: startup command, route inventory, response/status expectations, and available automated tests. Use isolated test data; avoid destructive tests against real databases.
3. Apply small, cohesive changes in dependency order: configuration/secrets and critical security; data access/transactions; services/domain logic; controllers; routes/views; central errors. Adapt to existing framework and retain useful existing structure.
4. For each change, trace the finding(s) addressed and keep the patch minimal. If a fix requires an incompatible contract change, document it and seek approval if outside the approved plan.
5. Verify MVC boundaries by checking actual imports/calls, not only folder names. Controllers must not directly execute SQL; routes must not contain substantive business logic; repositories must not own HTTP responses.
6. Validate using available project-specific tools: syntax/build/import checks, application boot, endpoint smoke tests, and tests of both authorized and rejected security cases. When a regression depends on setup or external state, add or update reproducible automated regression tests with explicit setup, fixtures, commands, and teardown. For endpoints requiring data, use safe fixtures or a disposable database. Do not claim an endpoint passed without executing it.
7. If validation fails, diagnose and make bounded corrections. If still failing, report the failure, affected endpoints, and rollback guidance; never print a success banner.
8. After validation succeeds, create one safe local Git commit for the approved refactoring, reproducible regression tests, and directly related documentation. Never commit when validation fails or the relevant changes cannot be safely isolated.
9. Before staging, inspect and isolate the intended scope. Stage only relevant files explicitly; do not use broad commands such as `git add .` or stage unrelated modifications. Verify the complete staged diff and status, and exclude secrets, credentials, databases, generated/build files, caches, environment files, and unrelated changes. Do not amend, rewrite history, or stage content outside the approved scope.
10. Commit locally with a clear, scoped message describing the refactoring. Never push automatically and do not create remote branches or pull requests. If staging or isolation verification reveals secrets, excluded artifacts, or unrelated changes, stop and report that no commit was created.
11. Produce `PHASE 3: REFACTORING RESULT` with structure before/after, findings fixed/deferred, validation command/results, reproducible regression test commands and results when applicable, endpoint coverage, known regressions, final status `CONCLUIDA`, `PARCIALMENTE_CONCLUIDA`, or `FALHOU`, and, if a commit was created, the full commit hash and exact commit message. If no commit was created, state that explicitly and give the reason.

## Completion criteria

- Phase 1 accurately describes the stack, domain, source count and architecture.
- Phase 2 includes at least five verified distinct findings where supported, with exact lines and a saved report; deprecated APIs are checked, and approval is requested.
- Phase 3 establishes actual MVC responsibilities, safe configuration, central error handling, a clear entry point, and documented startup/endpoint validation.
- Security behavior is explicitly tested where changed; original supported endpoints remain functional or justified contract changes are documented.
- Any unmet requirement is visibly marked as pending, never silently reported as completed.
