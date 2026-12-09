from dataclasses import dataclass

from custom_components.aqua_temp.common.consts import API_STATUS, POWER_MODE_ON
from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntityDescription,
)
from homeassistant.components.climate import ClimateEntityDescription, HVACMode
from homeassistant.components.select import SelectEntityDescription
from homeassistant.components.sensor import SensorEntityDescription
from homeassistant.components.switch import SwitchEntityDescription
from homeassistant.const import EntityCategory, Platform, UnitOfTemperature
from homeassistant.helpers.entity import EntityDescription


@dataclass(frozen=True, kw_only=True)
class AquaTempEntityDescription(EntityDescription):
    platform: Platform | None = None
    is_protocol_code: bool = True


@dataclass(frozen=True, kw_only=True)
class AquaTempClimateEntityDescription(
    ClimateEntityDescription, AquaTempEntityDescription
):
    platform: Platform | None = Platform.CLIMATE
    fan_modes: list[str] | None = None
    hvac_modes: list[HVACMode] | list[str] = None


@dataclass(frozen=True, kw_only=True)
class AquaTempBinarySensorEntityDescription(
    BinarySensorEntityDescription, AquaTempEntityDescription
):
    platform: Platform | None = Platform.BINARY_SENSOR
    on_value: str | bool | None = None
    attributes: list[str] | None = None


@dataclass(frozen=True, kw_only=True)
class AquaTempSensorEntityDescription(
    SensorEntityDescription, AquaTempEntityDescription
):
    platform: Platform | None = Platform.SENSOR


@dataclass(frozen=True, kw_only=True)
class AquaTempSelectEntityDescription(
    SelectEntityDescription, AquaTempEntityDescription
):
    platform: Platform | None = Platform.SELECT


@dataclass(frozen=True, kw_only=True)
class AquaTempSwitchEntityDescription(
    SwitchEntityDescription, AquaTempEntityDescription
):
    """A protocol code that holds an on/off flag and can be written."""

    platform: Platform | None = Platform.SWITCH
    on_value: str = "1"
    off_value: str = "0"
    # The control endpoint accepts the named code but does not apply it;
    # the numeric twin of the same setting does work.
    write_code: str


@dataclass(frozen=True, kw_only=True)
class AquaTempTimerHourSelectEntityDescription(
    SelectEntityDescription, AquaTempEntityDescription
):
    """The hour of a local (on-device) timer, written with its minute code.

    The pump's local timer only keeps whole hours, so the minute is always
    written as 0.
    """

    platform: Platform | None = Platform.SELECT
    minute_code: str
    write_code: str
    minute_write_code: str


TIMER_HOUR_OPTIONS = [f"{hour:02d}:00" for hour in range(24)]

LOCAL_TIMER_ENTITY_DESCRIPTIONS: list[AquaTempEntityDescription] = [
    AquaTempSwitchEntityDescription(
        key="EnTimer1On",
        name="Timer On",
        write_code="1158",
        icon="mdi:timer-play-outline",
    ),
    AquaTempSwitchEntityDescription(
        key="EnTimer1Off",
        name="Timer Off",
        write_code="1159",
        icon="mdi:timer-stop-outline",
    ),
    AquaTempTimerHourSelectEntityDescription(
        key="SetTimer1StartHour",
        name="Timer On Time",
        icon="mdi:clock-start",
        options=TIMER_HOUR_OPTIONS,
        minute_code="SetTimer1StartMinute",
        write_code="1150",
        minute_write_code="1151",
    ),
    AquaTempTimerHourSelectEntityDescription(
        key="SetTimer1StopHour",
        name="Timer Off Time",
        icon="mdi:clock-end",
        options=TIMER_HOUR_OPTIONS,
        minute_code="SetTimer1StopMinute",
        write_code="1152",
        minute_write_code="1153",
    ),
    # Polled so the current minute can be shown, not exposed as entities.
    AquaTempEntityDescription(key="SetTimer1StartMinute", name="Timer On Minute"),
    AquaTempEntityDescription(key="SetTimer1StopMinute", name="Timer Off Minute"),
]

DEFAULT_ENTITY_DESCRIPTIONS: list[AquaTempEntityDescription] = [
    *LOCAL_TIMER_ENTITY_DESCRIPTIONS,
    AquaTempBinarySensorEntityDescription(
        key=API_STATUS,
        name="API Status",
        entity_category=EntityCategory.DIAGNOSTIC,
        is_protocol_code=False,
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        on_value=True,
        translation_key=API_STATUS,
    ),
    AquaTempSelectEntityDescription(
        key="temperature_unit",
        name="Temperature Unit",
        options=[UnitOfTemperature.CELSIUS, UnitOfTemperature.FAHRENHEIT],
        entity_category=EntityCategory.CONFIG,
        is_protocol_code=False,
        translation_key="temperature_unit",
    ),
    AquaTempBinarySensorEntityDescription(
        key="is_fault",
        name="Fault",
        on_value=POWER_MODE_ON,
        is_protocol_code=False,
        device_class=BinarySensorDeviceClass.PROBLEM,
        attributes=["fault"],
        translation_key="is_fault",
    ),
    AquaTempBinarySensorEntityDescription(
        key="device_status",
        name="Status",
        on_value="ONLINE",
        is_protocol_code=False,
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        translation_key="device_status",
    ),
    AquaTempClimateEntityDescription(key="Mode", name=None, translation_key="mode"),
]
