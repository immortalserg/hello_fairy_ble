"""Pure BLE advertisement matching for Hello Fairy controllers.

Some controllers advertise a MAC-derived service UUID instead of the device name.
Do not accept arbitrary devices solely because they share the 49535343 prefix.
"""

from __future__ import annotations

import re

from .const import DISCOVERY_NAMES, SERVICE_UUID

_MAC_RE = re.compile(r"^[0-9A-F]{2}(?::[0-9A-F]{2}){5}$", re.IGNORECASE)
_UUID_RE = re.compile(
    r"^49535343-([0-9a-f]{4})-([0-9a-f]{4})-([0-9a-f]{4})-9fafd205e455$",
    re.IGNORECASE,
)


def matches_hello_fairy(
    name: str | None, address: str, service_uuids: list[str] | tuple[str, ...] | None
) -> bool:
    """Recognize named controllers, standard service and MAC-derived service.

    For derived UUIDs, the advertised UUID's middle 48 bits must match all
    six bytes of the Bluetooth address (not just the 49535343 vendor prefix).
    """
    if name and any(name.startswith(prefix) for prefix in DISCOVERY_NAMES):
        return True

    uuids = {str(uuid).lower() for uuid in (service_uuids or ())}
    if SERVICE_UUID.lower() in uuids:
        return True

    if not _MAC_RE.fullmatch(address):
        return False

    mac = address.replace(":", "").lower()
    for uuid in uuids:
        match = _UUID_RE.fullmatch(uuid)
        if match and "".join(match.groups()) == mac:
            return True
    return False
