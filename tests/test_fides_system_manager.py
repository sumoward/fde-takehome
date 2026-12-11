"""Unit tests for fides_system_manager.py."""

from __future__ import annotations

import json
import pathlib
import unittest
from unittest.mock import patch

from scripts.fides_system_manager import (
    FidesClient,
    append_data_flow,
    validate_system_payload,
)

CUSTOMER_BROKEN_PAYLOAD = {
    "fides_key": "cookie_house_analytics_database",
    "organization_fides_key": "default_organization",
    "name": "Cookie House Analytics Database",
    "description": "Analytics database for Cookie House metrics.",
    "system_type": "Database",
    "egress": "null",
    "ingress": [
        {
            "fides_key": "postgres",
            "type": "system",
            "data_categories": ["user/contact/email"],
        }
    ],
    "privacy_declarations": [],
    "administrating_department": "Engineering",
}


class TestFidesSystemManager(unittest.TestCase):
    def test_catches_all_customer_payload_issues(self) -> None:
        known = {"cookie_house_postgresql_database", "cookie_house"}
        errors = validate_system_payload(CUSTOMER_BROKEN_PAYLOAD, known_system_keys=known)
        joined = "\n".join(errors)

        self.assertIn("'egress' must be a JSON list", joined)
        self.assertIn("does not match any existing system", joined)
        self.assertIn("Fideslang dot notation", joined)
        self.assertEqual(len(errors), 3)

    def test_corrected_analytics_system_json_is_valid(self) -> None:
        sample_path = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "analytics_system.json"
        payload = json.loads(sample_path.read_text(encoding="utf-8"))
        known = {"cookie_house_postgresql_database"}
        self.assertEqual(validate_system_payload(payload, known_system_keys=known), [])

    def test_append_data_flow_adds_and_merges_without_clobbering(self) -> None:
        sample_path = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "analytics_system.json"
        payload = json.loads(sample_path.read_text(encoding="utf-8"))

        updated = append_data_flow(
            payload,
            "egress",
            {
                "fides_key": "cookie_house_bi_dashboard",
                "type": "system",
                "data_categories": ["user.contact.email"],
            },
        )
        self.assertEqual(len(updated["egress"]), 1)
        self.assertEqual(len(updated["ingress"]), 1)
        # Original dict untouched
        self.assertEqual(payload["egress"], [])

        # Appending another category to the same target merges instead of duplicating
        merged = append_data_flow(
            updated,
            "egress",
            {
                "fides_key": "cookie_house_bi_dashboard",
                "type": "system",
                "data_categories": ["user.device.cookie_id"],
            },
        )
        self.assertEqual(len(merged["egress"]), 1)
        self.assertEqual(
            merged["egress"][0]["data_categories"],
            ["user.contact.email", "user.device.cookie_id"],
        )

    def test_add_flow_to_system_performs_get_modify_put(self) -> None:
        sample_path = pathlib.Path(__file__).resolve().parent.parent / "scripts" / "analytics_system.json"
        existing = json.loads(sample_path.read_text(encoding="utf-8"))
        client = FidesClient("https://example.fides.ethyca.com", token="fake-token")

        with patch.object(client, "get_system", return_value=existing) as mock_get, patch.object(
            client, "update_system", side_effect=lambda p: p
        ) as mock_put:
            res = client.add_flow_to_system(
                "cookie_house_analytics_database",
                "egress",
                {
                    "fides_key": "cookie_house_bi_dashboard",
                    "type": "system",
                    "data_categories": ["user.contact.email"],
                },
            )
            mock_get.assert_called_once_with("cookie_house_analytics_database")
            mock_put.assert_called_once()
            self.assertEqual(res["egress"][0]["fides_key"], "cookie_house_bi_dashboard")
            self.assertEqual(len(res["privacy_declarations"]), 1)


if __name__ == "__main__":
    unittest.main()
