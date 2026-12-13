---
title: "Wiki Home — Ethyca FDPE Take-Home (Fides API Troubleshooting)"
company: ethyca
repo: sumoward/fde-takehome
upstream: ethyca/fde-takehome
role: "Forward Deployed Privacy Engineer (FDPE)"
languages:
  - Python
  - Bash
  - JSON
updated: 2026-12-13
tags:
  - coding-test
  - wiki
  - ethyca
---

# Ethyca FDPE Take-Home — Wiki

Troubleshooting solution for Cookie House Engineering's Fides `POST /api/v1/system` error, including a customer email reply, zero-dependency Python validator/client, `curl` workflow examples, suggested internal Ethyca tickets, and unit tests.

## Pages in This Wiki

- **[Lessons Learned](Lessons-Learned.md)** — What we learned about AI, Python/Bash API tooling, and the nature of non-coding/FDE take-home challenges.
- **[Customer Email Reply](../customer_reply.md)** — Full response to Jane Doe (Cookie House Engineering).
- **[Suggested Internal Tickets](../suggested_tickets.md)** — Four actionable API, validation, and docs improvement tickets.

## Solution Snapshot

| Aspect | Details |
| --- | --- |
| Upstream challenge | [ethyca/fde-takehome](https://github.com/ethyca/fde-takehome) |
| Core task | Diagnose customer's `POST /api/v1/system` error, explain `PUT /api/v1/system` updates, write reply & tickets |
| Stack | Python 3.12 (stdlib `urllib`, `unittest`), Bash (`curl` + `jq`), JSON |
| Verification | `python3 scripts/fides_system_manager.py validate ...`, `unittest` (4 tests), `bash -n scripts/examples.sh` |

## Sibling Ethyca Solution Wikis

- [sumoward/typescript-takehome](https://github.com/sumoward/typescript-takehome/blob/master/wiki/Home.md) — Open Source Engineer (TypeScript)
- [sumoward/frontend-takehome](https://github.com/sumoward/frontend-takehome/blob/master/wiki/Home.md) — Frontend Engineer (TypeScript)
- [sumoward/fde-takehome](https://github.com/sumoward/fde-takehome/blob/master/wiki/Home.md) — Forward Deployed Privacy Engineer (FDPE)
- [sumoward/python-takehome-2](https://github.com/sumoward/python-takehome-2/blob/main/wiki/Home.md) — Open Source Engineer (Python)
- [sumoward/SDET-takehome](https://github.com/sumoward/SDET-takehome/blob/main/wiki/Home.md) — Software Development Engineer in Test (SDET)
