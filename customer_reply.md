# Email Reply to Cookie House Engineering

**Subject:** Re: Help creating Analytics Database system via Fides API (`POST /api/v1/system`)

Hi Jane,

Thanks for reaching out — great to see the team already authenticating and querying `GET /api/v1/system`!

I took a close look at the JSON payload you shared and spotted the immediate cause of the `"value is not a valid list"` error, along with two additional details that would trip up the request right after fixing that first error.

---

## 1. What's Causing the Error (and Two Follow-Up Fixes)

### A. `"egress": "null"` (causes `"value is not a valid list"`)
In the Fides System schema, both `egress` and `ingress` expect a JSON **array** of data flow objects (or JSON `null` / omitted). In your payload, `"egress": "null"` is quoted as a **string**, so Fides rejects it with `"value is not a valid list"`.

- **Fix:** Change `"egress": "null"` to `"egress": []` (or remove the quotes to use JSON `null`, or omit `egress` until you have outbound flows to declare).

### B. `"data_categories": ["user/contact/email"]` (slashes instead of dots)
Fideslang data category keys use **dot notation** (`.`), not forward slashes (`/`). Once the `egress` error is fixed, `"user/contact/email"` will fail `FidesKey` validation.

- **Fix:** Use `"user.contact.email"` (you can verify the exact taxonomy keys enabled in your instance by calling `GET /api/v1/data_category`).

### C. Verify the upstream `fides_key` (`"postgres"`)
In your `ingress` entry, `"fides_key": "postgres"` needs to match the **exact** `fides_key` of your main Postgres system as stored in Fides (for example, `cookie_house_postgresql_database` or similar — you can grab the exact value from the `GET /api/v1/system` response you already ran). If the key doesn't match an existing system, the Data Map won't connect the two systems properly.

> **Tip on `privacy_declarations`:** Leaving `"privacy_declarations": []` is valid and will let you create the system, but adding at least one privacy declaration (specifying `data_categories`, `data_use`, and `data_subjects`) is what populates your GDPR Article 30 compliance reports. I've included an optional example below.

---

## 2. Corrected `POST /api/v1/system` Payload

Replace `<YOUR_POSTGRES_FIDES_KEY>` with the exact `fides_key` of your main Postgres database from `GET /api/v1/system`:

```json
{
  "fides_key": "cookie_house_analytics_database",
  "organization_fides_key": "default_organization",
  "name": "Cookie House Analytics Database",
  "description": "Analytics database for Cookie House metrics.",
  "system_type": "Database",
  "egress": [],
  "ingress": [
    {
      "fides_key": "<YOUR_POSTGRES_FIDES_KEY>",
      "type": "system",
      "data_categories": ["user.contact.email"]
    }
  ],
  "privacy_declarations": [
    {
      "name": "Analytics Metrics",
      "data_categories": ["user.contact.email"],
      "data_use": "analytics.reporting.system",
      "data_subjects": ["customer"]
    }
  ],
  "administrating_department": "Engineering"
}
```

Example `curl`:

```bash
curl -X POST "https://fides-ethyca-interview.us.fides.ethyca.com/api/v1/system" \
  -H "Authorization: Bearer $FIDES_TOKEN" \
  -H "Content-Type: application/json" \
  -d @analytics_system.json
```

---

## 3. How to Edit a System (Adding More Ingress / Egress Flows)

To update an existing system in Fides, use **`PUT /api/v1/system`** (or **`POST /api/v1/system/upsert`** if you want an idempotent create-or-update call for automation/CI).

**Important:** `PUT /api/v1/system` performs a **full replacement** of the system resource, not a partial `PATCH`. If you send only the new `egress` field without including existing `ingress` flows or `privacy_declarations`, those omitted fields will be cleared.

The safest pattern is **GET → modify → PUT**:

1. **Fetch the current system definition:**
   ```bash
   curl -s "https://fides-ethyca-interview.us.fides.ethyca.com/api/v1/system/cookie_house_analytics_database" \
     -H "Authorization: Bearer $FIDES_TOKEN" > system.json
   ```
2. **Append your new `ingress` or `egress` flow(s)** to the arrays in `system.json` (for example, adding a BI tool to `egress`):
   ```json
   "egress": [
     {
       "fides_key": "cookie_house_bi_dashboard",
       "type": "system",
       "data_categories": ["user.contact.email"]
     }
   ]
   ```
3. **Send the complete updated object back via `PUT /api/v1/system`:**
   ```bash
   curl -X PUT "https://fides-ethyca-interview.us.fides.ethyca.com/api/v1/system" \
     -H "Authorization: Bearer $FIDES_TOKEN" \
     -H "Content-Type: application/json" \
     -d @system.json
   ```

I've also attached a small helper script (`scripts/fides_system_manager.py`) and `curl` cheatsheet (`scripts/examples.sh`) that automate the GET → modify → PUT workflow and pre-validate payloads before sending them.

Let me know if you hit any other snags or want to hop on a quick call to wire this into your CI pipeline!

Best,  
Forward Deployed Privacy Engineering  
Ethyca
