"""OTBR diagnostic-only adapter. No undocumented RSSI or CSI APIs are assumed."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CollectorStatus:
    available: bool
    mode: str
    message: str
    measured_signal_supported: bool = False


class OTBRDiagnosticCollector:
    """Reports configuration/readiness; intentionally does not invent samples."""

    def __init__(self, url: str | None = None) -> None:
        self.url = url

    async def async_status(self) -> CollectorStatus:
        if not self.url:
            return CollectorStatus(False, "diagnostic_only", "No OTBR endpoint configured")
        return CollectorStatus(False, "diagnostic_only",
                               "OTBR signal collection is not implemented; no verified raw RF feed is available",
                               measured_signal_supported=False)
