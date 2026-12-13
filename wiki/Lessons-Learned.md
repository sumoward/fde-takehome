---
title: "Lessons Learned — Ethyca FDPE Take-Home (Fides API Troubleshooting)"
company: ethyca
repo: sumoward/fde-takehome
upstream: ethyca/fde-takehome
role: "Forward Deployed Privacy Engineer (FDPE)"
languages:
  - Python
  - Bash
  - JSON
stack:
  - Python stdlib (urllib, unittest)
  - curl + jq
  - Fides REST API / Fideslang
challenge_type: api-troubleshooting
updated: 2026-12-13
tags:
  - coding-test
  - lessons-learned
  - ai
  - ethyca
---

# Lessons Learned — FDPE Fides API Troubleshooting (`fde-takehome`)

## What We Learned About AI

- **AI must separate verified live behavior from schema-based inference.** The interview Fides Cloud host (`fides-ethyca-interview.us.fides.ethyca.com`) did not resolve publicly. Rather than fabricating live API responses, we tested connectivity first, explicitly documented that the staging tenant was offline, and built a local validator (`scripts/fides_system_manager.py`) + `unittest` suite to prove our diagnosis deterministically.
- **Look past the first error message — AI is great at layered payload audits when prompted systematically.** A naive pass fixes only `"egress": "null"` (which triggers `"value is not a valid list"`). Auditing every field in the customer's JSON surfaced two more real failures waiting right behind it: `"user/contact/email"` (slashes instead of Fideslang dot notation) and `"fides_key": "postgres"` (likely not matching the actual Postgres system key in the inventory), plus the strategic gap of `"privacy_declarations": []`.
- **AI-generated customer replies need empathy and zero jargon overload.** Framing the response as "here is the immediate fix, here are two follow-ups you'll hit next, here is a copy-pasteable payload, and here is the safe GET -> modify -> PUT pattern" is far more useful than a dry list of Pydantic schema rules.

## What We Learned About the Languages & Stack

- **Zero-dependency Python (`urllib.request`, `json`, `argparse`, `unittest`) is ideal for customer-facing FDE scripts.** Customers running a troubleshooting helper during an onboarding call shouldn't have to wrestle with `pip`, virtualenvs, or dependency conflicts. Standard-library Python runs anywhere Python 3.10+ is installed, and `unittest` + `unittest.mock.patch` gives clean offline verification of the GET -> modify -> PUT workflow.
- **Bash + `curl` + `jq` is still the universal lingua franca for REST API debugging.** Pairing a Python helper with `scripts/examples.sh` (validated with `bash -n` and strict `set -euo pipefail`, reading credentials strictly from env vars) gives customers immediate copy-pasteable verification.
- **Full-replacement `PUT` semantics are a classic API footgun.** In Fides, `PUT /api/v1/system` replaces the entire `System` resource rather than merging fields; any automation that omits existing `ingress`, `egress`, or `privacy_declarations` silently wipes them. Building `append_data_flow()` as a pure non-mutating helper (`copy.deepcopy`) that merges categories on duplicate `(fides_key, type)` pairs prevents accidental data loss.

## The Nature of These Coding Tests

- **Not every "coding test" is about building an app.** Ethyca explicitly notes "This isn't a programming interview — it's designed to help us understand how you navigate an unknown technical product and use your troubleshooting skills." The real deliverable is communication clarity, product empathy, and turning a single customer ticket into durable internal improvements (`suggested_tickets.md`).
- **Ephemeral cloud sandboxes age out quickly.** Unlike self-contained take-homes (`typescript-takehome`, `frontend-takehome`, `python-takehome-2`), cloud-hosted challenges (`fde-takehome`, `SDET-takehome`) depend on time-limited interview tenants. Making solutions self-testable offline via mocks and schema validators keeps them reproducible and portfolio-ready long after the sandbox expires.
- **Preventing round-trips is the hallmark of strong FDE work.** Catching all three layered payload bugs in one email and warning about `PUT` full-replacement semantics shows how an engineer thinks about customer time, not just closing a ticket.

## Key Takeaways for Future Challenges

1. Never stop at the first validation error in a broken customer payload — inspect every field for follow-up failures.
2. When an external sandbox is unreachable, state that honestly and provide deterministic local validation/tests instead of guessing live output.
3. Pair customer-facing solutions with concrete internal product/docs tickets to close the feedback loop.
