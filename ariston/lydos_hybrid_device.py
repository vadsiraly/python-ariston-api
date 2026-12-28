"""Lydos hybrid device class for Ariston module."""
from __future__ import annotations

import logging
from typing import Optional

from .const import (
    ConsumptionTimeInterval,
    ConsumptionType,
    LydosPlantMode,
    PlantData,
    SeDeviceSettings,
    LydosHybridDeviceProperties,
)
from .evo_lydos_device import AristonEvoLydosDevice

_LOGGER = logging.getLogger(__name__)


class AristonLydosHybridDevice(AristonEvoLydosDevice):
    """Class representing a physical device, it's state and properties."""

    @property
    def plant_data(self) -> PlantData:
        """Final string to get plant data"""
        return PlantData.Se

    @property
    def anti_legionella_on_off(self) -> str:
        """Final string to get anti-legionella-on-off"""
        return SeDeviceSettings.SE_ANTILEGIONELLA_ON_OFF

    @property
    def consumption_type(self) -> str:
        """String to get consumption type"""
        return "DhwHeatingPumpElec%2CDhwResistorElec"

    @property
    def water_heater_mode(self) -> type[LydosPlantMode]:
        """Return the water heater mode class"""
        return LydosPlantMode

    @property
    def _is_boost_mode(self) -> bool:
        """Return True when the device is in boost or permanent boost mode."""
        return self.water_heater_mode_value in (LydosPlantMode.BOOST.value, 8)

    @property
    def water_heater_current_mode_text(self) -> str:
        """Get the current mode text, including the permanent boost readback."""
        if self.water_heater_mode_value == 8:
            return LydosPlantMode.BOOST.name
        return super().water_heater_current_mode_text

    @property
    def max_setpoint_temp(self) -> str:
        return SeDeviceSettings.SE_MAX_SETPOINT_TEMPERATURE

    @property
    def water_heater_maximum_setpoint_temperature_minimum(self) -> Optional[float]:
        """Get water heater maximum setpoint temperature minimum"""
        return self.plant_settings.get(
            SeDeviceSettings.SE_MAX_SETPOINT_TEMPERATURE_MIN, None
        )

    @property
    def water_heater_maximum_setpoint_temperature_maximum(self) -> Optional[float]:
        """Get water heater maximum setpoint maximum temperature"""
        return self.plant_settings.get(
            SeDeviceSettings.SE_MAX_SETPOINT_TEMPERATURE_MAX, None
        )

    @property
    def water_heater_maximum_green_temperature(self) -> Optional[float]:
        """Get water heater maximum green temperature"""
        return self.plant_settings.get(
            SeDeviceSettings.SE_MAX_GREEN_SETPOINT_TEMPERATURE, None
        )

    @property
    def water_heater_maximum_temperature(self) -> Optional[float]:
        """Get water heater maximum temperature"""
        if self.water_heater_mode_value == LydosPlantMode.GREEN.value:
            max_green = self.water_heater_maximum_green_temperature
            return max_green if max_green is not None else 53.0
        if self._is_boost_mode:
            max_boost = self.water_heater_maximum_setpoint_temperature_maximum
            if max_boost is not None:
                return max_boost
        return super().water_heater_maximum_temperature

    @property
    def water_heater_target_temperature(self) -> Optional[float]:
        """Get water heater target temperature"""
        if self._is_boost_mode:
            boost_temp = self.boost_req_temp_value
            if boost_temp is not None:
                return boost_temp
        target_temp = super().water_heater_target_temperature
        if (
            self.water_heater_mode_value == LydosPlantMode.GREEN.value
            and target_temp is not None
        ):
            max_green = self.water_heater_maximum_temperature
            if max_green is not None:
                return min(target_temp, max_green)
        return target_temp

    @property
    def electric_consumption_for_water_last_two_hours(self) -> int:
        """Get electric consumption for water last value"""
        return self._get_consumption_sequence_last_value(
            ConsumptionType.DOMESTIC_HOT_WATER_HEATING_PUMP_ELECTRICITY,
            ConsumptionTimeInterval.LAST_DAY,
        )

    @property
    def permanent_boost_value(self) -> int:
        """Get permanent boost value"""
        return self.plant_settings.get(SeDeviceSettings.SE_PERMANENT_BOOST_ON_OFF, 0)

    @property
    def anti_cooling_value(self) -> int:
        """Get anti cooling value"""
        return self.plant_settings.get(SeDeviceSettings.SE_ANTI_COOLING_ON_OFF, 0)

    @property
    def anti_cooling_temperature_value(self) -> int:
        """Get anti cooling temperature value"""
        return self.plant_settings.get(SeDeviceSettings.SE_ANTI_COOLING_TEMPERATURE, 0)

    @property
    def anti_cooling_temperature_maximum(self) -> int:
        """Get anti cooling temperature maximum"""
        return self.plant_settings.get(SeDeviceSettings.SE_ANTI_COOLING_TEMPERATURE_MAX, 0)

    @property
    def anti_cooling_temperature_minimum(self) -> int:
        """Get anti cooling temperature minimum"""
        return self.plant_settings.get(SeDeviceSettings.SE_ANTI_COOLING_TEMPERATURE_MIN, 0)

    @property
    def night_mode_value(self) -> int:
        """Get night mode value"""
        return self.plant_settings.get(SeDeviceSettings.SE_NIGHT_MODE_ON_OFF, 0)

    @property
    def night_mode_begin_as_minutes_value(self) -> int:
        """Get night mode begin as minutes value"""
        return self.plant_settings.get(SeDeviceSettings.SE_NIGHT_BEGIN_AS_MINUTES, 0)

    @property
    def night_mode_begin_max_as_minutes_value(self) -> int:
        """Get night mode begin max as minutes value"""
        return self.plant_settings.get(SeDeviceSettings.SE_NIGHT_BEGIN_MAX_AS_MINUTES, 0)

    @property
    def night_mode_begin_min_as_minutes_value(self) -> int:
        """Get night mode begin min as minutes value"""
        return self.plant_settings.get(SeDeviceSettings.SE_NIGHT_BEGIN_MIN_AS_MINUTES, 0)

    @property
    def night_mode_end_as_minutes_value(self) -> int:
        """Get night mode end as minutes value"""
        return self.plant_settings.get(SeDeviceSettings.SE_NIGHT_END_AS_MINUTES, 0)

    @property
    def night_mode_end_max_as_minutes_value(self) -> int:
        """Get night mode end max as minutes value"""
        return self.plant_settings.get(SeDeviceSettings.SE_NIGHT_END_MAX_AS_MINUTES, 0)

    @property
    def night_mode_end_min_as_minutes_value(self) -> int:
        """Get night mode end min as minutes value"""
        return self.plant_settings.get(SeDeviceSettings.SE_NIGHT_END_MIN_AS_MINUTES, 0)

    def set_water_heater_operation_mode(self, operation_mode: str):
        """Set water heater operation mode"""
        self.api.set_lydos_mode(self.gw, LydosPlantMode[operation_mode])
        self.data[LydosHybridDeviceProperties.MODE] = LydosPlantMode[operation_mode].value

    async def async_set_water_heater_operation_mode(self, operation_mode: str):
        """Async set water heater operation mode"""
        await self.api.async_set_lydos_mode(self.gw, LydosPlantMode[operation_mode])
        self.data[LydosHybridDeviceProperties.MODE] = LydosPlantMode[operation_mode].value

    def set_water_heater_temperature(self, temperature: float):
        """Set water heater temperature"""
        if self._is_boost_mode:
            self.set_water_heater_boost_req_temp(temperature)
            return
        if self.water_heater_mode_value == LydosPlantMode.GREEN.value:
            max_green = self.water_heater_maximum_temperature
            if max_green is not None and temperature > max_green:
                temperature = max_green
        self.api.set_lydos_temperature(self.gw, temperature)
        self.data[LydosHybridDeviceProperties.REQ_TEMP] = temperature

    async def async_set_water_heater_temperature(self, temperature: float):
        """Async set water heater temperature"""
        if self._is_boost_mode:
            await self.async_set_water_heater_boost_req_temp(temperature)
            return
        if self.water_heater_mode_value == LydosPlantMode.GREEN.value:
            max_green = self.water_heater_maximum_temperature
            if max_green is not None and temperature > max_green:
                temperature = max_green
        await self.api.async_set_lydos_temperature(self.gw, temperature)
        self.data[LydosHybridDeviceProperties.REQ_TEMP] = temperature

    @property
    def boost_req_temp_value(self) -> Optional[float]:
        """Get water heater boost requested temperature"""
        return self.data.get(LydosHybridDeviceProperties.BOOST_REQ_TEMP, None)

    def set_water_heater_boost_req_temp(self, temperature: float):
        """Set water heater boost requested temperature"""
        max_boost = self.water_heater_maximum_setpoint_temperature_maximum
        if max_boost is not None and temperature > max_boost:
            temperature = max_boost
        self.api.set_lydos_boost_temperature(self.gw, temperature)
        self.data[LydosHybridDeviceProperties.BOOST_REQ_TEMP] = temperature

    async def async_set_water_heater_boost_req_temp(self, temperature: float):
        """Async set water heater boost requested temperature"""
        max_boost = self.water_heater_maximum_setpoint_temperature_maximum
        if max_boost is not None and temperature > max_boost:
            temperature = max_boost
        await self.api.async_set_lydos_boost_temperature(self.gw, temperature)
        self.data[LydosHybridDeviceProperties.BOOST_REQ_TEMP] = temperature

    def set_permanent_boost_value(self, boost: float) -> None:
        """Set permanent boost value"""
        self.api.set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_PERMANENT_BOOST_ON_OFF,
            1.0 if boost else 0.0,
            1.0 if self.permanent_boost_value else 0.0,
        )
        self.plant_settings[SeDeviceSettings.SE_PERMANENT_BOOST_ON_OFF] = boost

    async def async_set_permanent_boost_value(self, boost: float) -> None:
        """Async set permanent boost value"""
        await self.api.async_set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_PERMANENT_BOOST_ON_OFF,
            1.0 if boost else 0.0,
            1.0 if self.permanent_boost_value else 0.0,
        )
        self.plant_settings[SeDeviceSettings.SE_PERMANENT_BOOST_ON_OFF] = boost

    def set_anti_cooling_value(self, anti_cooling: float) -> None:
        """Set anti cooling value"""
        self.api.set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_ANTI_COOLING_ON_OFF,
            1.0 if anti_cooling else 0.0,
            1.0 if self.anti_cooling_value else 0.0,
        )
        self.plant_settings[SeDeviceSettings.SE_ANTI_COOLING_ON_OFF] = anti_cooling

    async def async_set_anti_cooling_value(self, anti_cooling: float) -> None:
        """Async set anti cooling value"""
        await self.api.async_set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_ANTI_COOLING_ON_OFF,
            1.0 if anti_cooling else 0.0,
            1.0 if self.anti_cooling_value else 0.0,
        )
        self.plant_settings[SeDeviceSettings.SE_ANTI_COOLING_ON_OFF] = anti_cooling

    def set_cooling_temperature_value(self, temperature: float) -> None:
        """Set cooling temperature value"""
        self.api.set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_ANTI_COOLING_TEMPERATURE,
            temperature,
            self.anti_cooling_temperature_value,
        )
        self.plant_settings[SeDeviceSettings.SE_ANTI_COOLING_TEMPERATURE] = temperature

    async def async_set_cooling_temperature_value(self, temperature: float) -> None:
        """Async set cooling temperature value"""
        await self.api.async_set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_ANTI_COOLING_TEMPERATURE,
            temperature,
            self.anti_cooling_temperature_value,
        )
        self.plant_settings[SeDeviceSettings.SE_ANTI_COOLING_TEMPERATURE] = temperature

    def set_night_mode_value(self, night_mode: float) -> None:
        """Set night mode value"""
        self.api.set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_NIGHT_MODE_ON_OFF,
            1.0 if night_mode else 0.0,
            1.0 if self.night_mode_value else 0.0,
        )
        self.plant_settings[SeDeviceSettings.SE_NIGHT_MODE_ON_OFF] = night_mode

    async def async_set_night_mode_value(self, night_mode: float) -> None:
        """Async set night mode value"""
        await self.api.async_set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_NIGHT_MODE_ON_OFF,
            1.0 if night_mode else 0.0,
            1.0 if self.night_mode_value else 0.0,
        )
        self.plant_settings[SeDeviceSettings.SE_NIGHT_MODE_ON_OFF] = night_mode

    def set_night_mode_begin_as_minutes_value(self, night_mode_begin_as_minutes: int) -> None:
        """Set night mode begin as minutes value"""
        self.api.set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_NIGHT_BEGIN_AS_MINUTES,
            night_mode_begin_as_minutes,
            self.night_mode_begin_as_minutes_value,
        )
        self.plant_settings[SeDeviceSettings.SE_NIGHT_BEGIN_AS_MINUTES] = night_mode_begin_as_minutes

    async def async_set_night_mode_begin_as_minutes_value(self, night_mode_begin_as_minutes: int) -> None:
        """Async set night mode begin as minutes value"""
        await self.api.async_set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_NIGHT_BEGIN_AS_MINUTES,
            night_mode_begin_as_minutes,
            self.night_mode_begin_as_minutes_value,
        )
        self.plant_settings[SeDeviceSettings.SE_NIGHT_BEGIN_AS_MINUTES] = night_mode_begin_as_minutes

    def set_night_mode_end_as_minutes_value(self, night_mode_end_as_minutes: int) -> None:
        """Set night mode end as minutes value"""
        self.api.set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_NIGHT_END_AS_MINUTES,
            night_mode_end_as_minutes,
            self.night_mode_end_as_minutes_value,
        )
        self.plant_settings[SeDeviceSettings.SE_NIGHT_END_AS_MINUTES] = night_mode_end_as_minutes

    async def async_set_night_mode_end_as_minutes_value(self, night_mode_end_as_minutes: int) -> None:
        """Async set night mode end as minutes value"""
        await self.api.async_set_velis_plant_setting(
            self.plant_data,
            self.gw,
            SeDeviceSettings.SE_NIGHT_END_AS_MINUTES,
            night_mode_end_as_minutes,
            self.night_mode_end_as_minutes_value,
        )
        self.plant_settings[SeDeviceSettings.SE_NIGHT_END_AS_MINUTES] = night_mode_end_as_minutes
