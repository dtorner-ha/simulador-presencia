"""Alta de la integración y opciones."""

from __future__ import annotations

from typing import Any

import voluptuous as vol

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlowWithReload,
)
from homeassistant.core import callback

from .const import (
    DOMINIO,
    NOMBRE,
    OPC_APAGAR_AL_DETENER,
    OPC_BARRA_LATERAL,
    OPC_SOLO_ADMIN,
    OPCIONES_POR_DEFECTO,
)


class FlujoSimulador(ConfigFlow, domain=DOMINIO):
    """Una sola entrada; los perfiles se configuran en el panel."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(title=NOMBRE, data={}, options=OPCIONES_POR_DEFECTO)
        return self.async_show_form(step_id="user")

    @staticmethod
    @callback
    def async_get_options_flow(entrada: ConfigEntry) -> FlujoOpciones:
        return FlujoOpciones()


class FlujoOpciones(OptionsFlowWithReload):
    """Barra lateral, permisos y comportamiento al detener."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        actuales = {**OPCIONES_POR_DEFECTO, **self.config_entry.options}
        esquema = vol.Schema(
            {
                vol.Required(OPC_BARRA_LATERAL, default=actuales[OPC_BARRA_LATERAL]): bool,
                vol.Required(OPC_SOLO_ADMIN, default=actuales[OPC_SOLO_ADMIN]): bool,
                vol.Required(OPC_APAGAR_AL_DETENER, default=actuales[OPC_APAGAR_AL_DETENER]): bool,
            }
        )
        return self.async_show_form(step_id="init", data_schema=esquema)
