"""Compatibility shim: canonical simulator lives in the self-contained integration."""
from custom_components.threadsense.core.simulator import generate_scenario

__all__ = ["generate_scenario"]
