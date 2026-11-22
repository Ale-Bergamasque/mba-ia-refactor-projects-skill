# Project Analysis Reference

## Purpose

Guide Phase 1 of `refactor-arch` using read-only, evidence-based inspection. Work with the technology and architecture actually present. Never assume a particular project name, language, framework, or directory layout.

## Inspection budget and scope

1. Resolve the current project root from the working directory and its nearest relevant manifest/entry point. Do not inspect sibling applications by default.
2. Inspect the shallow source tree and primary manifests first. Then read only entry points, route registrations, domain modules, database setup, configuration, and test definitions necessary to understand execution and contracts.
3. Exclude `.git/`, `node_modules/`, `.venv/`, `venv/`, `__pycache__/`, `.pytest_cache/`, `dist/`, `build/`, `coverage/`, generated assets, vendor folders, binary databases, and lockfile internals unless needed to verify a specific dependency claim.
4. Avoid recursive full-file dumps. Prefer filenames, targeted searches, and bounded source ranges. Reuse already collected evidence in Phase 2.
5. Phase 1 must not change application files, install packages, launch migrations, write test data, or invoke destructive commands.

## Stack detection: evidence hierarchy

Use this order: manifest and lockfile declarations; imports and entry-point setup; runtime command/configuration; installed version output only when safely available. Report a version only when directly evidenced. Distinguish declared from installed versions.

| Signal                                                 | Likely interpretation | Verification                                   |
| ------------------------------------------------------ | --------------------- | ---------------------------------------------- |
| `requirements.txt`, `pyproject.toml`, `Pipfile`        | Python                | Check imports and entry points                 |
| `from flask import ...`, `Flask(__name__)`, blueprints | Flask                 | Verify manifest/version if present             |
| `django` settings and URL config                       | Django                | Verify manifest and actual routing             |
| `fastapi`, `APIRouter`                                 | FastAPI               | Verify manifest and entry point                |
| `package.json` and `.js`/`.ts` sources                 | Node.js/TypeScript    | Inspect scripts and dependencies               |
| `express()`, `express.Router()`                        | Express               | Verify `package.json` and route mounting       |
| `@nestjs/*`                                            | NestJS                | Inspect modules/controllers                    |
| `pom.xml`, `build.gradle`, `.java`                     | Java                  | Inspect framework annotations and dependencies |
| Spring Boot annotations                                | Spring Boot           | Verify build manifest and boot class           |

This table is illustrative, not an exhaustive list or a requirement to force one of these stacks.

## Database and persistence detection

Look for connection configuration, ORM initialization, migrations, schema definitions, and SQL usage. Examples: `sqlite3`, `SQLAlchemy`/`Flask-SQLAlchemy`, `sequelize`, `prisma`, `knex`, `pg`, `mysql`, `mongoose`, JDBC/JPA. Distinguish database engine from ORM and distinguish in-memory, local-file, and externally hosted databases when supported. Never expose connection strings, passwords, tokens, or private keys.

## Domain and architecture mapping

Derive the application domain from routes, data entities, and business workflows, not solely the repository name. Map the actual call chain:

`HTTP route/view -> controller or handler -> service/business logic -> repository/ORM/SQL -> database`

For each layer, record whether it exists, is mixed with another layer, or is absent. Do not treat directory names alone as evidence of correct MVC separation. Identify the entry point/composition root, cross-cutting middleware, configuration, authentication/authorization, error handling, and external integrations.

A partially organized project should be described as such. Do not recommend recreating functioning layers just to satisfy a folder template.

## Endpoint and behavior inventory

Collect a compact baseline table for each endpoint discovered:

| Field            | Description                                                        |
| ---------------- | ------------------------------------------------------------------ |
| Method + path    | Include router/blueprint prefixes and dynamic path parameters      |
| Handler location | Relative source file and relevant line(s)                          |
| Authentication   | Explicitly enforced, apparently absent, or unknown                 |
| Request          | Known required body/query/path fields; otherwise unknown           |
| Response         | Known status and response shape from code/tests; otherwise unknown |
| Dependencies     | Database, services, external systems, and side effects             |

Account for dynamically registered routes and middleware when possible. Never claim that an endpoint was exercised in Phase 1 merely because its implementation was read. Mark any unverified behavior as inferred or unknown. Preserve this inventory for Phase 3 baseline and regression checks.

## Counting analyzed files

Count unique application source files actually inspected for analysis, not all files found in the tree. State the counting scope and separately mention manifests/config/tests if inspected. Do not count ignored generated or dependency files. If a complete source count is needed, report discovered source count separately from inspected count.

## Testing and startup discovery

Identify existing startup and test commands from project documentation and manifests, for example `flask --app ... run`, `python app.py`, `npm start`, `npm test`, `pytest`, or build scripts. These are examples only: do not run guessed commands, and do not assert a command works until executed in Phase 3. Identify safe disposable database/fixture options and likely environmental prerequisites without exposing secrets.

## Phase 1 output contract

Print a concise summary in this shape, in Brazilian Portuguese for explanatory values while preserving technical identifiers:

```text
================================
PHASE 1: PROJECT ANALYSIS
================================
Project root: <relative or absolute path>
Language: <detected; evidence path>
Framework: <name and evidenced version, or unknown>
Database / ORM: <detected; evidence path>
Dependencies: <key direct dependencies>
Domain: <evidence-based summary>
Architecture: <current layout and boundary issues>
Entry point: <file / command if evidenced>
Source files: <N inspected; M discovered if known>
Endpoints: <N identified; details in compact inventory>
Tests / startup: <known commands or unknown>
Unknowns: <important verification gaps>
================================
```

Follow with a concise endpoint inventory and a layer map. Cite paths and source lines for material claims where practical. Phase 1 must not include unsupported findings, fabricated versions, or an assertion that the application boots successfully.

## Handoff to Phase 2

Reuse the discovered file inventory, architecture map, endpoint list, and relevant evidence. Phase 2 should investigate suspected anti-patterns with targeted source reads rather than scanning the project again from scratch. Do not classify or count a vulnerability as verified until its code evidence has been examined.
