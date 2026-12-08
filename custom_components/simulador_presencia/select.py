"""Selector del perfil activo ("Apagado" detiene la simulación)."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import EntradaSimulador
from .const import OPCION_APAGADO
from .entidad import EntidadSimulador


async def async_setup_entry(
    hass: HomeAssistant,
    entrada: EntradaSimulador,
    agregar: AddConfigEntryEntitiesCallback,
) -> None:
    agregar([SelectorPerfil(entrada.runtime_data, entrada.entry_id, "perfil", "select")])


class SelectorPerfil(EntidadSimulador, SelectEntity):
    """Permite cambiar de perfil desde automatizaciones o el panel."""

    @property
    def options(self) -> list[str]:
        return self.motor.opciones_selector

    @property
    def current_option(self) -> str:
        return self.motor.nombre_perfil_activo or OPCION_APAGADO

    @property
    def icon(self) -> str | None:
        perfil = self.motor.perfiles.get(self.motor.perfil_activo or "")
        return perfil.get("icono") if perfil else "mdi:home-off-outline"

    async def async_select_option(self, option: str) -> None:
        await self.motor.async_activar(None if option == OPCION_APAGADO else option)
