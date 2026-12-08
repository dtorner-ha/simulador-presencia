"""Simulador de presencia: enciende y apaga luces como si hubiera alguien en casa."""

from __future__ import annotations

from pathlib import Path

import voluptuous as vol

from homeassistant.components import frontend, panel_custom
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import (
    DOMINIO,
    OPC_BARRA_LATERAL,
    OPC_SOLO_ADMIN,
    OPCIONES_POR_DEFECTO,
    PANEL_ELEMENTO,
    PANEL_ICONO,
    PANEL_RUTA,
    PANEL_TITULO,
    URL_ESTATICOS,
    VERSION,
)
from .motor import Motor
from .websocket import async_registrar_websocket

PLATAFORMAS: list[Platform] = [Platform.SELECT, Platform.SENSOR, Platform.SWITCH]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMINIO)

type EntradaSimulador = ConfigEntry[Motor]

SERVICIO_ACTIVAR = "activar"
SERVICIO_DETENER = "detener"
ESQUEMA_ACTIVAR = vol.Schema({vol.Required("perfil"): cv.string})

_CLAVE_ESTATICOS = f"{DOMINIO}_estaticos"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Registra acciones, websocket y ficheros estáticos (una sola vez)."""

    async def _activar(llamada: ServiceCall) -> None:
        await _motor(hass).async_activar(llamada.data["perfil"])

    async def _detener(_llamada: ServiceCall) -> None:
        await _motor(hass).async_activar(None)

    hass.services.async_register(DOMINIO, SERVICIO_ACTIVAR, _activar, ESQUEMA_ACTIVAR)
    hass.services.async_register(DOMINIO, SERVICIO_DETENER, _detener)
    async_registrar_websocket(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entrada: EntradaSimulador) -> bool:
    opciones = {**OPCIONES_POR_DEFECTO, **entrada.options}
    motor = Motor(hass, opciones)
    await motor.async_cargar()
    entrada.runtime_data = motor

    await hass.config_entries.async_forward_entry_setups(entrada, PLATAFORMAS)
    await _registrar_frontend(hass, opciones)
    motor.async_iniciar()
    return True


async def async_unload_entry(hass: HomeAssistant, entrada: EntradaSimulador) -> bool:
    descargado = await hass.config_entries.async_unload_platforms(entrada, PLATAFORMAS)
    if descargado:
        await entrada.runtime_data.async_detener()
        frontend.async_remove_panel(hass, PANEL_RUTA, warn_if_unknown=False)
    return descargado


async def _registrar_frontend(hass: HomeAssistant, opciones: dict) -> None:
    """Panel lateral y tarjeta de Lovelace."""
    if not hass.data.get(_CLAVE_ESTATICOS):
        carpeta = Path(__file__).parent / "frontend"
        await hass.http.async_register_static_paths(
            [StaticPathConfig(URL_ESTATICOS, str(carpeta), cache_headers=False)]
        )
        # La tarjeta se carga sola en todos los paneles de Lovelace
        frontend.add_extra_js_url(hass, f"{URL_ESTATICOS}/tarjeta.js?v={VERSION}")
        hass.data[_CLAVE_ESTATICOS] = True

    visible = opciones.get(OPC_BARRA_LATERAL, True)
    await panel_custom.async_register_panel(
        hass,
        frontend_url_path=PANEL_RUTA,
        webcomponent_name=PANEL_ELEMENTO,
        sidebar_title=PANEL_TITULO if visible else None,
        sidebar_icon=PANEL_ICONO if visible else None,
        module_url=f"{URL_ESTATICOS}/panel.js?v={VERSION}",
        require_admin=opciones.get(OPC_SOLO_ADMIN, True),
        config={},
    )


@callback
def _motor(hass: HomeAssistant) -> Motor:
    for entrada in hass.config_entries.async_loaded_entries(DOMINIO):
        return entrada.runtime_data
    raise ServiceValidationError(translation_domain=DOMINIO, translation_key="no_cargado")


@callback
def motor_cargado(hass: HomeAssistant) -> Motor | None:
    """Motor de la entrada cargada, si la hay (para el websocket)."""
    for entrada in hass.config_entries.async_loaded_entries(DOMINIO):
        return entrada.runtime_data
    return None
