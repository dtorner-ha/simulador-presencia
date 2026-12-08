"""Sensor con el estado de la simulación."""

from __future__ import annotations

from typing import Any, ClassVar

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from . import EntradaSimulador
from .const import ESTADOS
from .entidad import EntidadSimulador


async def async_setup_entry(
    hass: HomeAssistant,
    entrada: EntradaSimulador,
    agregar: AddConfigEntryEntitiesCallback,
) -> None:
    agregar([SensorEstado(entrada.runtime_data, entrada.entry_id, "estado", "sensor")])


class SensorEstado(EntidadSimulador, SensorEntity):
    """inactivo / esperando / activo / simulando, con el detalle en atributos."""

    _attr_device_class = SensorDeviceClass.ENUM
    _attr_options: ClassVar[list[str]] = list(ESTADOS)
    # Los atributos que cambian a menudo no se guardan en el historial
    _unrecorded_attributes = frozenset({"luces", "proxima_franja", "franja"})

    @property
    def native_value(self) -> str:
        return self.motor.estado

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        activas = [self.motor.ventana_json(v) for v in self.motor.activas]
        return {
            "perfil": self.motor.nombre_perfil_activo,
            "modo_simulacion": self.motor.simulacion,
            "franja": activas[0] if activas else None,
            "proxima_franja": self.motor.ventana_json(self.motor.proxima),
            "luces": [
                {"entidad": l["entidad"], "hasta": l["hasta"]}
                for l in self.motor.luces_encendidas()
            ],
        }
