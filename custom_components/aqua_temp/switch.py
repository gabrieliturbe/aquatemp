from abc import ABC
import logging
from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .common.base_entity import BaseEntity, async_setup_base_entry
from .common.entity_descriptions import AquaTempSwitchEntityDescription
from .managers.aqua_temp_coordinator import AquaTempCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
):
    await async_setup_base_entry(
        hass,
        entry,
        Platform.SWITCH,
        AquaTempSwitchEntity,
        async_add_entities,
    )


class AquaTempSwitchEntity(BaseEntity, SwitchEntity, ABC):
    """An on/off flag stored on the pump, such as a local timer switch."""

    entity_description: AquaTempSwitchEntityDescription

    def __init__(
        self,
        entity_description: AquaTempSwitchEntityDescription,
        coordinator: AquaTempCoordinator,
        device_code: str,
    ):
        super().__init__(entity_description, coordinator, device_code)

        self._update_state()

    def _update_state(self):
        device_data = self.local_coordinator.get_device_data(self.device_code) or {}
        value = device_data.get(self.entity_description.key)

        self._attr_available = value is not None
        self._attr_is_on = (
            None if value is None else str(value) == self.entity_description.on_value
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.local_coordinator.set_protocol_values(
            self.device_code,
            {self.entity_description.write_code: self.entity_description.on_value},
            {self.entity_description.write_code: self.entity_description.key},
        )

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.local_coordinator.set_protocol_values(
            self.device_code,
            {self.entity_description.write_code: self.entity_description.off_value},
            {self.entity_description.write_code: self.entity_description.key},
        )

    def _handle_coordinator_update(self) -> None:
        self._update_state()

        self.async_write_ha_state()
