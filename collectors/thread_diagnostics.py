"""Compatibility shim: canonical parser lives in the self-contained integration."""
from custom_components.threadsense.core.thread_diagnostics import (
    diagnostic_capability_summary,
    parse_neighbor_table,
)

__all__ = ["diagnostic_capability_summary", "parse_neighbor_table"]
