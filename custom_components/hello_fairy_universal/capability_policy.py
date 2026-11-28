"""Conservative capability policy independent of Android category identifiers."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass


@dataclass(frozen=True)
class CapabilityPolicy:
    basic_light: bool = True
    native_controls: bool = False
    matrix_studio: bool = False


def resolve_capabilities(info: Mapping[str, object] | None) -> CapabilityPolicy:
    """Only enable researched extensions for the exact observed hardware tuple."""
    if not info:
        return CapabilityPolicy()
    signature = tuple(
        info.get(key)
        for key in ("model", "firmware", "led_count", "columns", "rows", "diy_type")
    )
    verified = signature == ("25025", "4.6.0", 400, 20, 20, 3)
    return CapabilityPolicy(native_controls=verified, matrix_studio=verified)
