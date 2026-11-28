"""Verify that the HA loader opens the real Entity Audit setup form."""

import pytest
from homeassistant import config_entries
from homeassistant.data_entry_flow import FlowResultType


@pytest.mark.asyncio
async def test_entity_audit_opens_setup_form(hass, enable_custom_integrations):
    """Open setup via the config-entry manager without accessing printers."""
    result = await hass.config_entries.flow.async_init(
        "entity_audit", context={"source": config_entries.SOURCE_USER}
    )

    assert result["type"] is FlowResultType.FORM
    assert result["step_id"] == "user"
    assert "brother_ql_host" in result["data_schema"].schema
    assert "brother_vc_host" in result["data_schema"].schema
    hass.config_entries.flow.async_abort(result["flow_id"])
