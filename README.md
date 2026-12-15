# Ethyca Technical Challenge — Forward Deployed Privacy Engineer (FDPE)

[![CI](https://github.com/sumoward/fde-takehome/actions/workflows/ci.yml/badge.svg)](https://github.com/sumoward/fde-takehome/actions/workflows/ci.yml) [![Python](https://img.shields.io/badge/python-3.12-3776ab.svg)](scripts/fides_system_manager.py)

Solution repository for the Ethyca FDPE take-home challenge.

> **Wiki & Reflections:** See [`wiki/Home.md`](wiki/Home.md) and [`wiki/Lessons-Learned.md`](wiki/Lessons-Learned.md) for lessons learned on AI, Python/Bash API tooling, and Ethyca's take-home challenges.

## Deliverables

1. **[`customer_reply.md`](customer_reply.md)** — Customer email response to Jane Doe (Cookie House Engineering) diagnosing the immediate `POST /api/v1/system` error (`"egress": "null"`), proactively catching two follow-up issues (slash-delimited `user/contact/email` instead of Fideslang dot notation, and verifying the upstream `postgres` `fides_key`), providing a corrected JSON payload, and explaining safe system updates via **GET → modify → `PUT /api/v1/system`** (and `POST /api/v1/system/upsert`).
2. **[`scripts/`](scripts/)** — Reusable tooling and examples:
   - `scripts/fides_system_manager.py`: Zero-dependency Python CLI and client that pre-validates Fides System payloads locally, authenticates via `POST /api/v1/login`, creates systems, and executes safe GET → modify → PUT updates.
   - `scripts/analytics_system.json`: Corrected Cookie House Analytics Database payload.
   - `scripts/examples.sh`: Copy-pasteable `curl` + `jq` workflow (uses environment variables; no credentials committed).
3. **[`suggested_tickets.md`](suggested_tickets.md)** — Four internal Ethyca tickets (API validation clarity, partial `PATCH` / DataFlow sub-resource support, DataFlow reference validation, and end-to-end API documentation).
4. **[`tests/test_fides_system_manager.py`](tests/test_fides_system_manager.py)** — Automated unit tests verifying that the validator catches all three bugs in the customer's original payload, accepts the corrected payload, and preserves existing fields during GET → modify → PUT updates.

## Quick Start

### Validate the Corrected Payload Locally
```bash
python3 scripts/fides_system_manager.py validate scripts/analytics_system.json
```

### Run Unit Tests
```bash
python3 -m unittest discover -s tests -v
```

### Run Against a Live Fides Instance
```bash
export FIDES_BASE_URL="https://fides-ethyca-interview.us.fides.ethyca.com"
export FIDES_USERNAME="<your-username>"
export FIDES_PASSWORD="<your-password>"

python3 scripts/fides_system_manager.py create scripts/analytics_system.json
```

## Summary

- **Time spent**: ~1.5 hours (payload analysis against Fides/Fideslang schemas, customer email write-up, internal tickets, Python/curl helper scripts, and unit tests).
- **Assumptions made**:
  - The interview Fides Cloud instance (`fides-ethyca-interview.us.fides.ethyca.com`) is ephemeral/credential-gated and did not resolve publicly at the time of writing, so schema checks and workflows were verified against the Fides / Fideslang OpenAPI specification and unit-tested locally.
  - Replaced `"postgres"` in the corrected sample payload with a placeholder (`cookie_house_postgresql_database`) and explicitly instructed the customer to confirm the exact `fides_key` from `GET /api/v1/system`.
  - Used Fideslang v2 dot notation (`user.contact.email`) while noting how to check enabled keys via `GET /api/v1/data_category` in case the instance runs an older taxonomy.
- **Tricky issues noticed**:
  - The customer's payload has **layered errors**: fixing `"egress": "null"` alone would immediately uncover `"user/contact/email"` (invalid slash delimiter in `FidesKey`) and potentially an unlinked `"postgres"` `fides_key`. Addressing all three in one reply avoids frustrating back-and-forth emails.
  - Because `PUT /api/v1/system` is a full replacement rather than a partial patch, it is critical to warn the customer to fetch the full system first so they don't overwrite existing `privacy_declarations` or flows.
- **Feedback on this challenge**: Great realistic FDPE scenario! Embedding multiple subtle payload issues (JSON type error, Fideslang key syntax, and system key lookup) alongside a follow-up lifecycle question closely mirrors real customer troubleshooting.

## Documentation

- [Project wiki](https://github.com/sumoward/fde-takehome/wiki)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of Conduct](CODE_OF_CONDUCT.md)

## Licence

MIT — see [LICENSE](LICENSE).
