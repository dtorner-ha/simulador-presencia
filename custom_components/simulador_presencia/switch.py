"""Interruptor del modo simulación (registra sin tocar ninguna luz)."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import EntradaSimulador
from .entidad import EntidadSimulador


async def async_setup_entry(
    hass: HomeAssistant,
    entrada: EntradaSimulador,
    agregar: AddConfigEntryEntitiesCallback,
) -> None:
    agregar([InterruptorSimulacion(entrada.runtime_data, entrada.entry_id, "simulacion", "switch")])


class InterruptorSimulacion(EntidadSimulador, SwitchEntity):
    """Encendido: el simulador decide y lo apunta en el registro, pero no toca luces."""

    @property
    def is_on(self) -> bool:
        return self.motor.simulacion

    async def async_turn_on(self, **kwargs: Any) -> None:
        await self.motor.async_poner_simulacion(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.motor.async_poner_simulacion(False)
