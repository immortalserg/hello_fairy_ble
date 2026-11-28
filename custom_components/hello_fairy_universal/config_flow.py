from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_ADDRESS, CONF_NAME
from homeassistant.data_entry_flow import FlowResult

from .coexistence import controlled_by_original
from .const import DOMAIN
from .discovery import matches_hello_fairy


class HelloFairyConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle Hello Fairy config flow."""

    VERSION = 1

    def __init__(self) -> None:
        """Initialize the config flow."""
        self._discovery_info: BluetoothServiceInfoBleak | None = None
        self._discovered_devices: dict[str, BluetoothServiceInfoBleak] = {}

    async def async_step_bluetooth(self, discovery_info: BluetoothServiceInfoBleak) -> FlowResult:
        """Handle the bluetooth discovery step."""
        if not matches_hello_fairy(
            discovery_info.name, discovery_info.address, discovery_info.service_uuids
        ):
            return self.async_abort(reason="not_supported")

        if controlled_by_original(self.hass, discovery_info.address):
            return self.async_abort(reason="already_configured_in_original")

        await self.async_set_unique_id(discovery_info.address.upper())
        self._abort_if_unique_id_configured()

        self._discovery_info = discovery_info
        return await self.async_step_bluetooth_confirm()

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> FlowResult:
        """Handle the user step to pick discovered device."""
        if user_input is not None:
            address = user_input[CONF_ADDRESS]
            if controlled_by_original(self.hass, address):
                return self.async_abort(reason="already_configured_in_original")
            self._discovery_info = self._discovered_devices[address]
            return await self.async_step_bluetooth_confirm()

        current_addresses = self._async_current_ids()
        for discovery_info in async_discovered_service_info(self.hass, False):
            address = discovery_info.address
            if (
                address.upper() in current_addresses
                or address in self._discovered_devices
                or controlled_by_original(self.hass, address)
            ):
                continue
            if not matches_hello_fairy(
                discovery_info.name, discovery_info.address, discovery_info.service_uuids
            ):
                continue
            self._discovered_devices[address] = discovery_info

        if not self._discovered_devices:
            return self.async_abort(reason="no_devices_found")

        device_list = {}
        for address, discovery_info in self._discovered_devices.items():
            device_list[address] = discovery_info.name or address

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_ADDRESS): vol.In(device_list)}),
        )

    async def async_step_bluetooth_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> FlowResult:
        """Confirm discovery."""
        assert self._discovery_info is not None
        discovery_info = self._discovery_info

        if user_input is not None:
            if controlled_by_original(self.hass, discovery_info.address):
                return self.async_abort(reason="already_configured_in_original")
            return self.async_create_entry(
                title=discovery_info.name or discovery_info.address,
                data={
                    CONF_ADDRESS: discovery_info.address.upper(),
                    CONF_NAME: discovery_info.name or discovery_info.address,
                },
            )

        # Show confirmation form for Hello Fairy device
        return self.async_show_form(
            step_id="bluetooth_confirm",
            description_placeholders={
                "name": discovery_info.name or discovery_info.address,
                "address": discovery_info.address,
            },
        )
