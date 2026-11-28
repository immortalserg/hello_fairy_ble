"""Declarative, conservative product profiles for heterogeneous Hello Fairy devices.

Unknown products retain generic light controls. Native/DIY commands remain gated
by their own existing verified-device checks; profiles do not authorize writes.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class ProductProfile:
    product_id: str
    family: str
    matrix_width: int | None = None
    matrix_height: int | None = None
    verified_native_controls: bool = False
    reported_firmware: str | None = None
    reported_dimensions: tuple[int, int] | None = None


UNKNOWN_PROFILE = ProductProfile(product_id="unknown", family="generic")

# Verified profile from the existing integration. Do not infer protocol
# compatibility or matrix dimensions for other PIDs from product names alone.
KNOWN_PROFILES: dict[str, ProductProfile] = {
    "25025": ProductProfile(
        product_id="25025",
        family="curtain",
        matrix_width=20,
        matrix_height=20,
    ),
}


def resolve_profile(device_info: Mapping[str, object] | None) -> ProductProfile:
    """Resolve a model without guessing support for unfamiliar controllers."""
    if not device_info:
        return UNKNOWN_PROFILE

    model = device_info.get("model")
    if model is None:
        return UNKNOWN_PROFILE

    firmware = device_info.get("firmware")
    columns, rows = device_info.get("columns"), device_info.get("rows")
    dimensions = (
        (columns, rows)
        if (type(columns) is int and type(rows) is int and columns > 0 and rows > 0)
        else None
    )
    generic = ProductProfile(
        product_id=str(model),
        family="generic",
        reported_firmware=str(firmware) if firmware is not None else None,
        reported_dimensions=dimensions,
    )
    profile = KNOWN_PROFILES.get(str(model))
    if profile is None:
        return generic

    # The PID alone does not prove dimensions; previous versions reported
    # different hardware in some firmware variations. Fall back when explicit
    # device telemetry conflicts with this profile.
    expected = (profile.matrix_width, profile.matrix_height)
    actual = (device_info.get("columns"), device_info.get("rows"))
    for received, wanted in zip(actual, expected, strict=True):
        if received is not None and received != wanted:
            return generic
    return replace(
        profile,
        reported_firmware=generic.reported_firmware,
        reported_dimensions=generic.reported_dimensions,
    )
