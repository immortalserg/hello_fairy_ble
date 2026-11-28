"""Dependency-free discovery/profile regression checks.

Run: python -m unittest discover -s tests/unit -v
"""

from __future__ import annotations

import importlib
import sys
import types
import unittest
from pathlib import Path

COMPONENT = Path(__file__).resolve().parents[2] / "custom_components" / "hello_fairy_universal"
package = types.ModuleType("hello_fairy_universal")
package.__path__ = [str(COMPONENT)]
sys.modules.setdefault("hello_fairy_universal", package)

discovery = importlib.import_module("hello_fairy_universal.discovery")
profiles = importlib.import_module("hello_fairy_universal.profiles")


class DiscoveryTests(unittest.TestCase):
    def test_user_curtain_advertisement(self):
        self.assertTrue(
            discovery.matches_hello_fairy(
                "BE:29:71:00:13:2A",
                "BE:29:71:00:13:2A",
                ["49535343-be29-7100-132a-9fafd205e455"],
            )
        )

    def test_mac_case_insensitive(self):
        self.assertTrue(
            discovery.matches_hello_fairy(
                None,
                "be:29:71:00:13:2a",
                ["49535343-BE29-7100-132A-9FAFD205E455"],
            )
        )

    def test_original_named_controllers(self):
        self.assertTrue(
            discovery.matches_hello_fairy(
                "Hello Fairy-Lights", "00:11:22:33:44:55", []
            )
        )

    def test_standard_service(self):
        self.assertTrue(
            discovery.matches_hello_fairy(
                None,
                "00:11:22:33:44:55",
                ["49535343-fe7d-4ae5-8fa9-9fafd205e455"],
            )
        )

    def test_no_vendor_prefix_only_acceptance(self):
        self.assertFalse(
            discovery.matches_hello_fairy(
                None,
                "00:11:22:33:44:55",
                ["49535343-be29-7100-132a-9fafd205e455"],
            )
        )

    def test_reject_malformed_addresses(self):
        self.assertFalse(
            discovery.matches_hello_fairy(
                None,
                "wrong-address",
                ["49535343-be29-7100-132a-9fafd205e455"],
            )
        )

    def test_unrelated_device(self):
        self.assertFalse(
            discovery.matches_hello_fairy(
                "Generic LED",
                "BE:29:71:00:13:2A",
                ["0000180f-0000-1000-8000-00805f9b34fb"],
            )
        )


class ProfileTests(unittest.TestCase):
    def test_unknown_is_safe(self):
        self.assertEqual(profiles.resolve_profile({}).family, "generic")
        self.assertFalse(profiles.resolve_profile({}).verified_native_controls)

    def test_unknown_pid_does_not_grant_features(self):
        profile = profiles.resolve_profile({"model": "40040"})
        self.assertEqual(profile.product_id, "40040")
        self.assertEqual(profile.family, "generic")
        self.assertFalse(profile.verified_native_controls)

    def test_confirmed_dimensions(self):
        profile = profiles.resolve_profile(
            {"model": "25025", "columns": 20, "rows": 20}
        )
        self.assertEqual(
            (profile.family, profile.matrix_width, profile.matrix_height),
            ("curtain", 20, 20),
        )
        self.assertFalse(profile.verified_native_controls)

    def test_conflicting_dimensions(self):
        profile = profiles.resolve_profile(
            {"model": "25025", "columns": 10, "rows": 20}
        )
        self.assertEqual(profile.family, "generic")


if __name__ == "__main__":
    unittest.main()
