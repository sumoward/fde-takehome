#!/usr/bin/env python3
"""Helper utilities and CLI for validating, creating, and updating Fides Systems.

Zero third-party dependencies (Python standard library only).
Never hardcode credentials — pass FIDES_BASE_URL, FIDES_USERNAME, FIDES_PASSWORD
via environment variables.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import re
import sys
import urllib.error
import urllib.request
from typing import Any

FIDES_KEY_PATTERN = re.compile(r"^[a-zA-Z0-9_.-]+$")


def validate_system_payload(
    payload: dict[str, Any],
    known_system_keys: set[str] | None = None,
) -> list[str]:
    """Validate a Fides System JSON payload before sending it to POST/PUT /api/v1/system.

    Catches common customer mistakes including:
    - Stringified "null" for list fields like egress/ingress
    - Non-dot-delimited Fideslang data_categories (e.g. "user/contact/email")
    - Unresolved DataFlow fides_key references when known_system_keys is provided
    """
    errors: list[str] = []

    for required in ("fides_key", "organization_fides_key", "system_type"):
        val = payload.get(required)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"'{required}' must be a non-empty string.")

    fides_key = payload.get("fides_key")
    if isinstance(fides_key, str) and fides_key and not FIDES_KEY_PATTERN.match(fides_key):
        errors.append(
            f"'fides_key' ({fides_key!r}) contains invalid characters; "
            "use letters, digits, '_', '.', or '-'."
        )

    for flow_field in ("ingress", "egress"):
        flows = payload.get(flow_field)
        if flows is None:
            continue
        if not isinstance(flows, list):
            errors.append(
                f"'{flow_field}' must be a JSON list of DataFlow objects or null "
                f"(got {type(flows).__name__}: {flows!r})."
            )
            continue

        for idx, flow in enumerate(flows):
            if not isinstance(flow, dict):
                errors.append(f"'{flow_field}[{idx}]' must be an object.")
                continue

            ref_key = flow.get("fides_key")
            if not isinstance(ref_key, str) or not FIDES_KEY_PATTERN.match(ref_key):
                errors.append(f"'{flow_field}[{idx}].fides_key' must be a valid FidesKey.")
            elif (
                known_system_keys is not None
                and flow.get("type") == "system"
                and ref_key not in known_system_keys
            ):
                errors.append(
                    f"'{flow_field}[{idx}].fides_key' ({ref_key!r}) does not match "
                    "any existing system in the inventory."
                )

            cats = flow.get("data_categories")
            if cats is not None:
                if not isinstance(cats, list):
                    errors.append(f"'{flow_field}[{idx}].data_categories' must be a list.")
                else:
                    for c_idx, cat in enumerate(cats):
                        if not isinstance(cat, str) or "/" in cat or not FIDES_KEY_PATTERN.match(cat):
                            errors.append(
                                f"'{flow_field}[{idx}].data_categories[{c_idx}]' ({cat!r}) "
                                "must use Fideslang dot notation (e.g. 'user.contact.email')."
                            )

    declarations = payload.get("privacy_declarations")
    if declarations is not None and not isinstance(declarations, list):
        errors.append("'privacy_declarations' must be a list.")

    return errors


def append_data_flow(
    system: dict[str, Any],
    direction: str,
    flow: dict[str, Any],
) -> dict[str, Any]:
    """Return a copy of `system` with `flow` safely appended to `ingress` or `egress`."""
    if direction not in ("ingress", "egress"):
        raise ValueError("direction must be 'ingress' or 'egress'")

    updated = copy.deepcopy(system)
    existing = updated.get(direction)
    if existing is None:
        existing = []
    if not isinstance(existing, list):
        raise ValueError(f"Existing '{direction}' field is not a list: {existing!r}")

    # Avoid duplicating an identical (fides_key, type) flow; merge categories instead.
    for item in existing:
        if item.get("fides_key") == flow.get("fides_key") and item.get("type") == flow.get("type"):
            merged = sorted(
                set(item.get("data_categories") or [])
                | set(flow.get("data_categories") or [])
            )
            item["data_categories"] = merged
            updated[direction] = existing
            return updated

    existing.append(flow)
    updated[direction] = existing
    return updated


class FidesClient:
    """Minimal HTTP client for the Fides System Inventory API."""

    def __init__(self, base_url: str, token: str | None = None) -> None:
        self.base_url = base_url.rstrip("/")
        self.token = token

    def _request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | list[Any] | None = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        headers = {"Accept": "application/json"}
        data: bytes | None = None

        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")

        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                raw = resp.read().decode("utf-8")
                return json.loads(raw) if raw else None
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"HTTP {exc.code} {method} {path}: {detail}") from exc

    def login(self, username: str, password: str) -> str:
        resp = self._request("POST", "/api/v1/login", {"username": username, "password": password})
        token = resp.get("token_data", {}).get("access_token")
        if not token:
            raise RuntimeError(f"Login succeeded but no access_token found in response: {resp}")
        self.token = token
        return token

    def list_systems(self) -> list[dict[str, Any]]:
        return self._request("GET", "/api/v1/system")

    def get_system(self, fides_key: str) -> dict[str, Any]:
        return self._request("GET", f"/api/v1/system/{fides_key}")

    def create_system(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("POST", "/api/v1/system", payload)

    def update_system(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._request("PUT", "/api/v1/system", payload)

    def add_flow_to_system(
        self,
        fides_key: str,
        direction: str,
        flow: dict[str, Any],
    ) -> dict[str, Any]:
        """Safe GET -> modify -> PUT workflow to add an ingress or egress flow."""
        current = self.get_system(fides_key)
        updated = append_data_flow(current, direction, flow)
        errors = validate_system_payload(updated)
        if errors:
            raise ValueError("Validation failed: " + "; ".join(errors))
        return self.update_system(updated)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and manage Fides Systems via API.")
    sub = parser.add_subparsers(dest="command", required=True)

    val_p = sub.add_parser("validate", help="Validate a System JSON file locally.")
    val_p.add_argument("file", help="Path to System JSON file.")

    create_p = sub.add_parser("create", help="Validate and POST a System JSON file to Fides.")
    create_p.add_argument("file", help="Path to System JSON file.")

    args = parser.parse_args(argv)

    with open(args.file, encoding="utf-8") as fh:
        payload = json.load(fh)

    errors = validate_system_payload(payload)
    if errors:
        print("Validation errors:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    if args.command == "validate":
        print(f"OK: {args.file} passed local Fides System validation.")
        return 0

    base_url = os.environ.get("FIDES_BASE_URL", "https://fides-ethyca-interview.us.fides.ethyca.com")
    username = os.environ.get("FIDES_USERNAME")
    password = os.environ.get("FIDES_PASSWORD")
    if not username or not password:
        print("Set FIDES_USERNAME and FIDES_PASSWORD env vars to call the live API.", file=sys.stderr)
        return 2

    client = FidesClient(base_url)
    client.login(username, password)
    known = {s["fides_key"] for s in client.list_systems() if "fides_key" in s}
    ref_errors = validate_system_payload(payload, known_system_keys=known)
    if ref_errors:
        print("Inventory reference errors:", file=sys.stderr)
        for err in ref_errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    created = client.create_system(payload)
    print(json.dumps(created, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
