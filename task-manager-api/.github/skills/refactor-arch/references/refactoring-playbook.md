# Refactoring Playbook — Technology-Agnostic MVC

## Purpose and execution limits

Use this reference **only in Phase 3 after explicit approval**. Apply only transformations named in the approved audit plan. Favor minimal, reversible patches over wholesale rewrites. Each transformation must link to a verified finding, preserve legitimate endpoint contracts, and include a verification step. Examples are illustrative; inspect the actual framework, versions, database, and code before adapting them. Never paste sample credentials into production code.

## Budget-conscious execution

1. Reuse Phase 1 route inventory and Phase 2 evidence. Re-read only changed files and immediate dependencies.
2. Inspect Git status and capture baseline startup/tests before editing. Use a disposable DB and sanitized fixtures.
3. Implement critical security and configuration fixes first, then persistence, services, controllers, routes, and error handling. Keep edits small.
4. Prefer existing framework facilities and installed libraries; add dependencies only when necessary and justified.
5. After each cohesive patch, run the narrowest relevant check. Run the complete boot/endpoint suite at the end.
6. Never silently skip failing checks or claim unexecuted tests passed. Report resolved, partial, deferred, and unverified findings.
7. When applicable, add or update reproducible regression tests before the final validation. Tests must use disposable data or sanitized fixtures, document setup and teardown, and provide commands that can be rerun locally. Record the exact test command and observed result in the Phase 3 report.

## Safe Phase 3 commit gate

Only after every required validation has passed may the approved changes be committed locally.

1. Identify the exact files implementing the approved refactoring, regression tests, and directly related documentation.
2. Inspect `git status` and the unstaged diff. Reconfirm that the relevant changes can be separated from pre-existing or unrelated work. Never overwrite or revert unrelated modifications.
3. Stage only the explicitly identified relevant files. Do not use broad staging commands and do not stage directories merely to include everything beneath them unless every contained file is in scope.
4. Verify the staged file list and full staged diff. Exclude secrets or credentials, databases, generated/build outputs, caches, virtual environments, environment files, dependency/vendor trees, and unrelated modifications.
5. If any staged content is unsafe or the approved scope cannot be isolated cleanly, unstage it and do not create a commit. Report the isolation problem in the Phase 3 result.
6. Create one local commit only when the staged diff is verified safe and complete. Use a clear message scoped to the refactoring.
7. Record the commit hash and exact message in the Phase 3 report. Never push, publish, create a remote branch, open a pull request, or amend commits automatically.
8. A `PARCIALMENTE_CONCLUIDA` status does not automatically prevent a local Git commit when all required validation checks for the implemented changes have passed, remaining limitations are documented, and the staged changes are safe and within the approved scope. A `FALHOU` status, failed required validation checks, or unsafe staging must prevent the commit. The commit must still follow all other safety requirements defined in this playbook.

## Transformation 1 — SQL injection -> parameterized queries (CRITICAL)

**Signal:** untrusted input interpolated or concatenated into SQL text. Parameters protect _values_, not dynamic identifiers; allowlist any identifiers.

**Before (Python):**

```python
sql = f"SELECT * FROM products WHERE name = '{name}'"
rows = conn.execute(sql).fetchall()
```

**After (Python):**

```python
rows = conn.execute(
    "SELECT * FROM products WHERE name = ?", (name,)
).fetchall()
```

**Before (Node sqlite3):**

```javascript
db.get(`SELECT * FROM users WHERE email = '${email}'`, callback);
```

**After (Node sqlite3):**

```javascript
db.get("SELECT * FROM users WHERE email = ?", [email], callback);
```

**Verify:** benign lookup still works; injection-shaped input is treated as data; no string-built SQL from request fields remains in affected paths.

## Transformation 2 — Arbitrary SQL/admin access -> domain operations and authorization (CRITICAL)

**Before (Flask):**

```python
@app.post('/admin/query')
def query():
    return jsonify(db.execute(request.json['sql']).fetchall())
```

**After (Flask):**

```python
# Remove the arbitrary-query endpoint entirely.
@products_bp.get('/products/<int:product_id>')
def get_product(product_id):
    return product_controller.get_product(product_id)
```

**Verify:** former arbitrary-SQL route returns 404/405 as appropriate; authorized domain endpoints work. If retaining a legitimate admin feature, require explicit role checks and fixed, parameterized operations. A route being hidden or renamed is not authorization.

## Transformation 3 — Hardcoded secrets/debug -> environment configuration (CRITICAL/HIGH)

**Before (Flask):**

```python
app.secret_key = 'fixed-secret'
app.run(debug=True, host='0.0.0.0')
```

**After (Flask):**

```python
import os
secret = os.environ.get('SECRET_KEY')
if not secret:
    raise RuntimeError('SECRET_KEY must be configured')
app.config['SECRET_KEY'] = secret
# Development runner is explicitly opt-in; production uses a WSGI server.
```

**Before (Node):**

```javascript
const smtpPassword = "example-password";
```

**After (Node):**

```javascript
const smtpPassword = process.env.SMTP_PASSWORD;
if (!smtpPassword) throw new Error("SMTP_PASSWORD is required");
```

**Verify:** app starts with a test-only environment; missing required config fails clearly; no secrets leak in health endpoints/logs. Document required environment variables without their values. Rotate genuinely exposed credentials through the appropriate provider.

## Transformation 4 — Plaintext/MD5/Base64 passwords -> adaptive password hashing (CRITICAL/HIGH)

**Before (Python):**

```python
stored_password = password  # or hashlib.md5(password.encode()).hexdigest()
```

**After (Flask/Werkzeug):**

```python
from werkzeug.security import generate_password_hash, check_password_hash
stored_password = generate_password_hash(password)
assert check_password_hash(stored_password, password)
```

**Before (Node):**

```javascript
const stored = Buffer.from(password).toString("base64");
```

**After (Node, illustrative, using built-in scrypt):**

```javascript
const { scryptSync, randomBytes, timingSafeEqual } = require("node:crypto");
const salt = randomBytes(16);
const digest = scryptSync(password, salt, 64);
const stored = `${salt.toString("hex")}:${digest.toString("hex")}`;
// Verify by parsing both parts, recomputing scrypt, and using timingSafeEqual.
```

**Verify:** new passwords are never stored reversibly or returned by serializers; correct/wrong password tests pass. Plan legacy-hash migration or reset; do not lock out existing users silently. Do not assume the illustrative Node snippet is a complete authentication module.

## Transformation 5 — Missing authentication/authorization -> guarded resource operations (CRITICAL/HIGH)

**Before (Express):**

```javascript
app.delete("/users/:id", (req, res) => manager.deleteUser(req.params.id, res));
```

**After (Express):**

```javascript
router.delete(
  "/users/:id",
  requireAuthentication,
  requireAdmin,
  userController.remove,
);
```

**Before (Flask):**

```python
@tasks_bp.delete('/tasks/<int:task_id>')
def delete_task(task_id):
    return task_service.delete(task_id)
```

**After (Flask, illustrative):**

```python
@tasks_bp.delete('/tasks/<int:task_id>')
@login_required
def delete_task(task_id):
    return task_controller.delete_owned_task(task_id, current_user.id)
```

**Implementation rule:** authenticate through a verified session or signed token, then authorize role **and ownership** inside the relevant flow. Do not invent token verification or trust user IDs supplied in the request. A predictable fake token is not authentication.

**Verify:** anonymous access rejected (401), authenticated-but-forbidden access rejected (403), authorized operation succeeds; security contract changes are documented. Do not add dummy guards solely to satisfy folder structure.

### Authentication and legacy-data compatibility gate

When an approved refactoring changes authentication, authorization, password storage, or access to existing resources:

1. Identify legitimate user flows and endpoint contracts that must remain functional after the security changes.
2. Define how authorized test users and required roles will be provisioned using isolated fixtures or test-only configuration. Never introduce hardcoded production credentials or authentication bypasses.
3. Assess existing credential formats and legacy data before changing password verification or storage. Choose a safe migration, rehash-on-login, or password-reset strategy as appropriate; do not silently lock out existing users.
4. Document any required migration, compatibility limitation, or intentional contract change before implementation. Destructive migration requires explicit approval and a recovery plan.
5. Verify both negative and positive paths: anonymous access is rejected, insufficient permissions are rejected, and valid authenticated users can complete the permitted operations. Test valid and invalid login when applicable.
6. Do not mark authentication or authorization changes as fully resolved based only on 401/403 responses. If valid-user flows or legacy compatibility cannot be verified, record the limitation and report the finding as partial or unverified.

Apply this gate only when relevant to the audited project and within the approved Phase 2 plan. If the plan lacks essential migration, test-user provisioning, or compatibility decisions, request clarification or renewed approval before implementing the affected changes.

## Transformation 6 — Fat route/controller or God Class -> MVC + service + repository (HIGH)

**Before (Express):**

```javascript
app.post("/orders", (req, res) => {
  // parse HTTP, calculate total, execute SQL, and build response here
});
```

**After (Express, abbreviated):**

```javascript
// routes/orders.js
router.post("/orders", orderController.create);
// controllers/order-controller.js
async function create(req, res, next) {
  try {
    res.status(201).json(await orderService.create(req.body, req.user));
  } catch (err) {
    next(err);
  }
}
// services/order-service.js
async function create(input, actor) {
  const validated = validateOrder(input);
  return orderRepository.createForUser(validated, actor.id);
}
// repositories/order-repository.js
// Implements parameterized SQL; no HTTP request/response objects.
```

**Verify:** routes contain HTTP binding only; controllers orchestrate; services own business decisions; repositories own queries/transactions. Trace actual imports/calls rather than checking directory names. In partially organized projects, move only misplaced logic.

## Transformation 7 — Multi-write checkout/stock update -> atomic transaction (MEDIUM/HIGH)

**Before (Python):**

```python
insert_order(conn, order)
conn.commit()
decrease_stock(conn, items)
conn.commit()
```

**After (Python sqlite3, illustrative):**

```python
try:
    conn.execute('BEGIN IMMEDIATE')
    insert_order(conn, order)
    decrease_stock_conditionally(conn, items)  # e.g. UPDATE ... WHERE stock >= qty
    conn.commit()
except Exception:
    conn.rollback()
    raise
```

**Node rule:** sqlite3 callback APIs require an explicit sequential transaction on the **same connection**; do not assume `BEGIN`/`COMMIT` around concurrently scheduled callbacks guarantees atomicity. Await or serialize each operation; rollback on error. External payment gateway calls cannot be rolled back by SQLite: use idempotency and explicit failure/compensation handling.

**Verify:** simulate an intermediate failure; no partial DB writes remain. For stock, test insufficient stock and concurrency where feasible.

## Transformation 8 — N+1 queries -> join/eager load/aggregation (MEDIUM)

**Before (Flask-SQLAlchemy):**

```python
tasks = Task.query.all()
for task in tasks:
    user = User.query.get(task.user_id)
```

**After (SQLAlchemy 2.x):**

```python
from sqlalchemy import select
from sqlalchemy.orm import joinedload
tasks = db.session.scalars(select(Task).options(joinedload(Task.user))).all()
```

**Before (SQL report):**

```python
for user in users:
    count = Task.query.filter_by(user_id=user.id).count()
```

**After (SQL aggregation):**

```sql
SELECT user_id, COUNT(*) AS task_count FROM tasks GROUP BY user_id;
```

**Verify:** same output for empty/small fixtures; query count does not grow linearly with result count. Adapt relationship names and SQL dialect.

## Transformation 9 — Inconsistent validation -> shared request schema (MEDIUM)

**Before (Python):**

```python
# create checks quantity > 0; update assigns quantity without checks
product.quantity = request.json['quantity']
```

**After (Python):**

```python
def validate_quantity(value):
    if not isinstance(value, int) or isinstance(value, bool) or value < 0:
        raise ValueError('quantity must be a non-negative integer')
    return value
# Both create and update call the same validator.
```

**Verify:** create and update reject equivalent invalid values with expected 4xx responses; partial updates remain supported if previously supported.

## Transformation 10 — Swallowed errors -> centralized HTTP error handling (MEDIUM/LOW)

**Before (Express):**

```javascript
db.run(sql, params, (err) => res.json({ ok: true }));
```

**After (Express):**

```javascript
db.run(sql, params, function (err) {
  if (err) return next(err);
  res.json({ ok: true });
});
// Last middleware:
app.use((err, req, res, next) => {
  console.error("Request failed", { message: err.message });
  res.status(500).json({ error: "Internal server error" });
});
```

**Verify:** simulated DB error returns a non-success status; response does not expose SQL, secrets, stack traces, or sensitive data. Preserve known domain-error statuses.

## Transformation 11 — Deprecated/legacy API -> documented supported API (LOW/MEDIUM)

**Before (Flask-SQLAlchemy / SQLAlchemy 2.x):**

```python
user = User.query.get(user_id)
```

**After:**

```python
user = db.session.get(User, user_id)
```

**Verify:** installed ORM version supports replacement, lookup behavior remains equivalent, and targeted tests pass. Distinguish directly used deprecated APIs from deprecated transitive dependencies; do not upgrade packages wholesale merely to eliminate warnings.

## Transformation 12 — Magic numbers/duplication -> named policy and reusable logic (LOW)

**Before (Python):**

```python
if amount > 500: discount = amount * 0.1
```

**After (Python):**

```python
DISCOUNT_THRESHOLD = 500
DISCOUNT_RATE = 0.10
if amount > DISCOUNT_THRESHOLD:
    discount = amount * DISCOUNT_RATE
```

**Verify:** boundary values produce identical outputs; extract only duplicated rules that are in the approved scope. Do not prioritize cosmetic edits over security and MVC.

## Final Phase 3 verification gate

- [ ] Every changed behavior maps to approved finding(s); unapproved scope is deferred.
- [ ] Real MVC boundaries verified by imports and call paths; no direct SQL in controllers or business logic in routes.
- [ ] Config externalized; no secrets in code, HTTP responses, or logs.
- [ ] Application syntax/import/build checks actually executed and results recorded.
- [ ] Application boots using safe test configuration and disposable data.
- [ ] All inventoried endpoints are exercised where feasible; record method/path/status and why any were not tested.
- [ ] Authentication and authorization changes verified with positive and negative flows, including valid test-user provisioning, permitted operations, denied access, and legacy credential compatibility when applicable.
- [ ] Transaction failure/rollback tested when changed; legacy data migration caveats recorded.
- [ ] Reproducible regression tests were added or updated when applicable, with safe fixtures/setup and rerunnable commands recorded.
- [ ] Audit report remains an original Phase 2 snapshot; Phase 3 results separately mark resolved/partial/deferred/unverified.
- [ ] Final status is `CONCLUIDA`, `PARCIALMENTE_CONCLUIDA`, or `FALHOU` based on evidence, not optimism.
- [ ] Validation passed before any commit was considered.
- [ ] Relevant refactoring, regression tests, and documentation were staged explicitly and isolated from secrets, databases, generated files, and unrelated modifications.
- [ ] The staged diff was fully reviewed; unsafe or unisolatable changes produced no commit.
- [ ] If committed, the full commit hash and exact message are included in the report. No push or remote operation was performed.

## Completion output (Brazilian Portuguese)

Report: approved scope, before/after directory summary, finding IDs addressed, exact validation commands/results, reproducible regression test commands/results when applicable, endpoint coverage, known regressions, remaining risks, commit status, full commit hash and exact commit message if created, and a statement that no push was performed. Never commit after failed validation or unsafe/unisolatable changes.
