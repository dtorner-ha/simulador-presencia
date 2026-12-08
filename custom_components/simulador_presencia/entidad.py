"""Base común de las entidades del simulador."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.entity import Entity

from .const import DOMINIO, NOMBRE, SENAL_CAMBIO, VERSION
from .motor import Motor


class EntidadSimulador(Entity):
    """Entidad ligada al motor; se refresca con cada cambio."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, motor: Motor, id_entrada: str, clave: str, dominio: str) -> None:
        self.motor = motor
        # entity_id fijo, sea cual sea el idioma del sistema
        self.entity_id = f"{dominio}.{DOMINIO}_{clave}"
        self._attr_translation_key = clave
        self._attr_unique_id = f"{id_entrada}_{clave}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMINIO, id_entrada)},
            name=NOMBRE,
            manufacturer="dtorner-ha",
            model="Simulador de presencia",
            sw_version=VERSION,
            entry_type=DeviceEntryType.SERVICE,
        )

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(
            async_dispatcher_connect(self.hass, SENAL_CAMBIO, self.async_write_ha_state)
        )
