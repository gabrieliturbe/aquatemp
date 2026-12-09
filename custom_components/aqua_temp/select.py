from abc import ABC
import logging

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant

from .common.base_entity import BaseEntity, async_setup_base_entry
from .common.entity_descriptions import (
    AquaTempSelectEntityDescription,
    AquaTempTimerHourSelectEntityDescription,
)
from .managers.aqua_temp_coordinator import AquaTempCoordinator

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities
):
    await async_setup_base_entry(
        hass,
        entry,
        Platform.SELECT,
        _create_select_entity,
        async_add_entities,
    )


class AquaTempSelectEntity(BaseEntity, SelectEntity, ABC):
    """Representation of a sensor."""

    def __init__(
        self,
        entity_description: AquaTempSelectEntityDescription,
        coordinator: AquaTempCoordinator,
        device_code: str,
    ):
        super().__init__(entity_description, coordinator, device_code)

        self._attr_current_option = self._get_temperature_unit()

    def _get_temperature_unit(self):
        coordinator = self.local_coordinator
        temperature_unit = coordinator.get_temperature_unit(self._device_code)

        return temperature_unit

    async def async_select_option(self, option: str) -> None:
        """Change the selected option."""
        await self.local_coordinator.set_temperature_unit(self._device_code, option)

    def _handle_coordinator_update(self) -> None:
        """Fetch new state parameters for the sensor."""
        self._attr_current_option = self._get_temperature_unit()

        self.async_write_ha_state()


def _create_select_entity(
    entity_description: AquaTempSelectEntityDescription,
    coordinator: AquaTempCoordinator,
    device_code: str,
):
    if isinstance(entity_description, AquaTempTimerHourSelectEntityDescription):
        return AquaTempTimerHourSelectEntity(
            entity_description, coordinator, device_code
        )

    return AquaTempSelectEntity(entity_description, coordinator, device_code)


class AquaTempTimerHourSelectEntity(BaseEntity, SelectEntity, ABC):
    """On or off time of the pump's local timer, in whole hours."""

    entity_description: AquaTempTimerHourSelectEntityDescription

    def __init__(
        self,
        entity_description: AquaTempTimerHourSelectEntityDescription,
        coordinator: AquaTempCoordinator,
        device_code: str,
    ):
        super().__init__(entity_description, coordinator, device_code)

        self._update_state()

    def _update_state(self):
        device_data = self.local_coordinator.get_device_data(self.device_code) or {}
        hour = device_data.get(self.entity_description.key)

        option = None
        try:
            if hour is not None:
                option = f"{int(float(hour)):02d}:00"
        except ValueError:
            option = None

        self._attr_available = option is not None
        self._attr_current_option = (
            option if option in self.entity_description.options else None
        )

    async def async_select_option(self, option: str) -> None:
        hour = int(option.split(":")[0])

        await self.local_coordinator.set_protocol_values(
            self.device_code,
            {
                self.entity_description.write_code: str(hour),
                self.entity_description.minute_write_code: "0",
            },
            {
                self.entity_description.write_code: self.entity_description.key,
                self.entity_description.minute_write_code: (
                    self.entity_description.minute_code
                ),
            },
        )

    def _handle_coordinator_update(self) -> None:
        self._update_state()

        self.async_write_ha_state()
