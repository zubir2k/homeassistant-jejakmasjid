"""Tests for Jejak Masjid diagnostics."""
from __future__ import annotations

from unittest.mock import patch

from homeassistant.components.diagnostics import REDACTED
from homeassistant.core import HomeAssistant
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.jejakmasjid.const import CONF_RADIUS, DOMAIN
from custom_components.jejakmasjid.diagnostics import (
    async_get_config_entry_diagnostics,
)


async def test_diagnostics_redacts_locations(
    hass: HomeAssistant, mock_fetch_nearby
) -> None:
    """Test diagnostics redacts coordinates and nearby place lists."""
    hass.states.async_set(
        "zone.home", "0", {"latitude": 3.14440, "longitude": 101.69170}
    )

    entry = MockConfigEntry(
        domain=DOMAIN,
        title="Jejak Masjid",
        unique_id=DOMAIN,
        data={},
        options={CONF_RADIUS: 3},
    )
    entry.add_to_hass(hass)

    with patch("custom_components.jejakmasjid.card_registration.async_register_card"):
        assert await hass.config_entries.async_setup(entry.entry_id)
        await hass.async_block_till_done()

    diag = await async_get_config_entry_diagnostics(hass, entry)

    assert diag["last_update_success"] is True
    assert diag["options"][CONF_RADIUS] == 3
    serialized = str(diag)
    assert "3.1444" not in serialized
    assert "101.6917" not in serialized
    assert "Surau Al-Falah" not in serialized
    assert REDACTED in serialized
