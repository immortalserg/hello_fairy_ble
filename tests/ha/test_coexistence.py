"""Ensure a BLE controller belongs to at most one integration."""
from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

import pytest
from homeassistant.exceptions import ConfigEntryNotReady
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.hello_fairy_universal import async_setup_entry
from custom_components.hello_fairy_universal.api import HelloFairyAPI
from custom_components.hello_fairy_universal.coexistence import (
    controlled_by_original,
)
from custom_components.hello_fairy_universal.const import DOMAIN

ADDRESS = "BE:29:71:00:13:2A"


def test_original_configured_device_is_detected(hass):
    original = MockConfigEntry(
        domain="hello_fairy_ble",
        title="Original Hello Fairy",
        unique_id=ADDRESS,
        data={"address": ADDRESS.lower()},
    )
    original.add_to_hass(hass)

    assert controlled_by_original(hass, ADDRESS)
    assert controlled_by_original(hass, ADDRESS.lower())
    assert not controlled_by_original(hass, "AA:BB:CC:DD:EE:FF")


def test_independent_devices_are_allowed(hass):
    assert not controlled_by_original(hass, ADDRESS)


async def test_universal_refuses_original_device_before_ble_connect(hass):
    original = MockConfigEntry(
        domain="hello_fairy_ble",
        title="Original Hello Fairy",
        unique_id=ADDRESS,
        data={"address": ADDRESS},
    )
    original.add_to_hass(hass)
    universal = MockConfigEntry(
        domain=DOMAIN,
        title="Universal Hello Fairy",
        unique_id=ADDRESS,
        data={"address": ADDRESS, "name": "Curtain Lights"},
    )
    universal.add_to_hass(hass)

    with patch(
        "custom_components.hello_fairy_universal.HelloFairyCoordinator"
    ) as coordinator:
        with pytest.raises(ConfigEntryNotReady, match="already configured"):
            await async_setup_entry(hass, universal)
        coordinator.assert_not_called()


async def test_later_original_claim_blocks_even_existing_universal_api(hass):
    api = HelloFairyAPI(
        None,
        lambda: None,
        ownership_conflict=lambda: controlled_by_original(hass, ADDRESS),
    )
    api._assert_exclusive_ownership()
    original = MockConfigEntry(
        domain="hello_fairy_ble",
        title="Original Hello Fairy",
        unique_id=ADDRESS,
        data={"address": ADDRESS},
    )
    original.add_to_hass(hass)

    with pytest.raises(ConnectionError, match="also owns this Bluetooth controller"):
        await api._write_packet_locked(bytes.fromhex("aa020101ae"))


async def test_later_original_claim_releases_existing_ble_link(hass):
    api = HelloFairyAPI(
        None,
        lambda: None,
        ownership_conflict=lambda: controlled_by_original(hass, ADDRESS),
    )
    client = SimpleNamespace(is_connected=True, disconnect=AsyncMock())
    api._client = client
    original = MockConfigEntry(
        domain="hello_fairy_ble",
        title="Original Hello Fairy",
        unique_id=ADDRESS,
        data={"address": ADDRESS},
    )
    original.add_to_hass(hass)

    with pytest.raises(ConnectionError, match="also owns this Bluetooth controller"):
        await api._write_packet_locked(bytes.fromhex("aa020101ae"))

    client.disconnect.assert_awaited_once()
    assert api._client is None
