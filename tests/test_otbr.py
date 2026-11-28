import pytest
from custom_components.threadsense.collectors.otbr import OTBRDiagnosticCollector


@pytest.mark.asyncio
async def test_otbr_never_claims_measurement_support():
    status = await OTBRDiagnosticCollector("http://otbr.local").async_status()
    assert not status.available
    assert not status.measured_signal_supported
    assert "not implemented" in status.message


@pytest.mark.asyncio
async def test_otbr_unconfigured_is_diagnostic_only():
    status = await OTBRDiagnosticCollector().async_status()
    assert status.mode == "diagnostic_only"
    assert "No OTBR" in status.message
