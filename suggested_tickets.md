# Suggested Internal Ethyca Tickets

Issues and developer-experience improvements surfaced while troubleshooting Cookie House's `POST /api/v1/system` integration.

---

## Ticket 1 — [API / DX] Include full field path and schema example in 422 validation errors
- **Type:** Enhancement / DX
- **Priority:** Medium
- **Component:** Fides API (`POST /api/v1/system`, `PUT /api/v1/system`)

### Problem
When a customer sends `"egress": "null"` (quoted string instead of `[]` or `null`), the Pydantic error message `"value is not a valid list"` is easy to miss or misinterpret if the client only reads the `msg` string without inspecting `loc`.

### Proposed Improvement
- Ensure validation error responses consistently include a clear human-readable summary combining `loc` and `msg` (e.g., `egress: expected a JSON array of DataFlow objects or null, received string "null"`).
- Document common 422 payloads in the Fides API troubleshooting guide.

---

## Ticket 2 — [API / Feature] Add partial update endpoint (`PATCH /api/v1/system/{fides_key}`) or dedicated DataFlow endpoints
- **Type:** Feature Request
- **Priority:** High
- **Component:** Fides API — System Inventory

### Problem
`PUT /api/v1/system` requires sending the complete `System` payload. Customers programmatically adding an `ingress`/`egress` flow must implement a read-modify-write loop (`GET` → mutate → `PUT`), which is error-prone and risks accidentally wiping `privacy_declarations` or concurrent edits.

### Proposed Improvement
- Support `PATCH /api/v1/system/{fides_key}` (JSON Merge Patch) or dedicated sub-resource endpoints (`POST /api/v1/system/{fides_key}/ingress`, `POST /api/v1/system/{fides_key}/egress`) so engineering teams can safely append data flows without replacing the whole system object.

---

## Ticket 3 — [API / Validation] Validate or warn on unresolved `DataFlow.fides_key` references
- **Type:** Enhancement / Data Integrity
- **Priority:** Medium
- **Component:** Fides API — Data Map / System Inventory

### Problem
When a customer specifies `"ingress": [{"fides_key": "postgres", "type": "system", ...}]` and `"postgres"` does not match an existing system's `fides_key` (e.g. `cookie_house_postgresql_database`), the resulting Data Map graph either fails to link the nodes or creates confusing orphaned references.

### Proposed Improvement
- Return a structured warning (or optional strict validation query param `?validate_references=true`) when a `DataFlow` references a `fides_key` not currently in the inventory.
- Add a clear callout in the OpenAPI schema description for `DataFlow.fides_key` explaining that it must match an existing system's `fides_key`.

---

## Ticket 4 — [Docs] Add end-to-end "Create & Update System with Data Flows" recipe to Fides API Docs
- **Type:** Documentation
- **Priority:** Medium
- **Component:** Ethyca Developer Docs (`ethyca.com/docs/dev-docs/api`)

### Problem
The OpenAPI reference shows individual fields for `System`, `DataFlow`, and `PrivacyDeclaration`, but customers onboarding to programmatic inventory management need a copy-pasteable end-to-end example covering:
1. Authenticating via `POST /api/v1/login`
2. Discovering existing `fides_key` values (`GET /api/v1/system`) and valid dot-delimited Fideslang categories (`GET /api/v1/data_category`)
3. Creating a system with `ingress`/`egress` (`POST /api/v1/system`)
4. Safely updating a system via GET → modify → `PUT /api/v1/system` (and `POST /api/v1/system/upsert` for CI/CD)

### Proposed Improvement
Publish a short "Managing Systems via the Fides API" guide with working `curl` and Python snippets and link to it from the `/datamap` UI and OpenAPI `/docs` description.
