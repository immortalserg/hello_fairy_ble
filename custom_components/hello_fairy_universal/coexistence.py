"""Avoid simultaneous BLE ownership by the original Hello Fairy integration.

Installation alongside the original integration is supported, but a single
physical BLE controller must only be assigned to one integration.
"""

from __future__ import annotations

from homeassistant.const import CONF_ADDRESS
from homeassistant.core import HomeAssistant

ORIGINAL_DOMAIN = "hello_fairy_ble"


def controlled_by_original(hass: HomeAssistant, address: str) -> bool:
    """Return whether the legacy integration already claims this MAC address."""
    wanted = address.strip().upper()
    for entry in hass.config_entries.async_entries(ORIGINAL_DOMAIN):
        stored = entry.data.get(CONF_ADDRESS) or entry.unique_id
        if isinstance(stored, str) and stored.strip().upper() == wanted:
            return True
    return False
