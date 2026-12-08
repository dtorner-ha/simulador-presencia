"""API websocket para el panel y la tarjeta."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

import voluptuous as vol

from homeassistant.components import websocket_api
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.dispatcher import async_dispatcher_connect

from .const import DOMINIO, SENAL_CAMBIO

if TYPE_CHECKING:
    from .motor import Motor


@callback
def async_registrar_websocket(hass: HomeAssistant) -> None:
    for comando in (
        ws_suscribir,
        ws_guardar,
        ws_borrar,
        ws_duplicar,
        ws_ordenar,
        ws_activar,
        ws_probar_luz,
        ws_recargar,
        ws_simulacion,
        ws_borrar_registro,
    ):
        websocket_api.async_register_command(hass, comando)


def _motor(hass: HomeAssistant) -> Motor | None:
    for entrada in hass.config_entries.async_loaded_entries(DOMINIO):
        return entrada.runtime_data
    return None


def _sin_motor(conexion: websocket_api.ActiveConnection, iden: int) -> None:
    conexion.send_error(iden, "no_cargado", "El simulador de presencia no está cargado")


async def _ejecutar(conexion, msg, accion) -> None:
    """Ejecuta una acción del motor y responde con su resultado o error."""
    motor = _motor(conexion.hass)
    if motor is None:
        _sin_motor(conexion, msg["id"])
        return
    try:
        resultado = await accion(motor)
    except vol.Invalid as err:
        conexion.send_error(msg["id"], "no_valido", str(err))
    except HomeAssistantError as err:
        conexion.send_error(msg["id"], "error", str(err))
    else:
        conexion.send_result(msg["id"], resultado)


@websocket_api.websocket_command({vol.Required("type"): f"{DOMINIO}/suscribir"})
@callback
def ws_suscribir(
    hass: HomeAssistant, conexion: websocket_api.ActiveConnection, msg: dict[str, Any]
) -> None:
    """Envía el estado completo ahora y cada vez que cambie."""
    motor = _motor(hass)
    if motor is None:
        _sin_motor(conexion, msg["id"])
        return

    @callback
    def _enviar() -> None:
        actual = _motor(hass)
        if actual is not None:
            conexion.send_message(websocket_api.event_message(msg["id"], actual.instantanea()))

    conexion.subscriptions[msg["id"]] = async_dispatcher_connect(hass, SENAL_CAMBIO, _enviar)
    conexion.send_result(msg["id"])
    _enviar()


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMINIO}/perfil/guardar", vol.Required("perfil"): dict}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_guardar(hass, conexion, msg) -> None:
    await _ejecutar(conexion, msg, lambda m: m.async_guardar_perfil(msg["perfil"]))


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMINIO}/perfil/borrar", vol.Required("perfil_id"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_borrar(hass, conexion, msg) -> None:
    await _ejecutar(conexion, msg, lambda m: m.async_borrar_perfil(msg["perfil_id"]))


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMINIO}/perfil/duplicar", vol.Required("perfil_id"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_duplicar(hass, conexion, msg) -> None:
    await _ejecutar(conexion, msg, lambda m: m.async_duplicar_perfil(msg["perfil_id"]))


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMINIO}/perfil/ordenar", vol.Required("orden"): [str]}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_ordenar(hass, conexion, msg) -> None:
    await _ejecutar(conexion, msg, lambda m: m.async_ordenar_perfiles(msg["orden"]))


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMINIO}/activar", vol.Optional("perfil"): vol.Any(None, str)}
)
@websocket_api.async_response
async def ws_activar(hass, conexion, msg) -> None:
    await _ejecutar(conexion, msg, lambda m: m.async_activar(msg.get("perfil")))


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMINIO}/probar_luz", vol.Required("entidad"): str}
)
@websocket_api.require_admin
@websocket_api.async_response
async def ws_probar_luz(hass, conexion, msg) -> None:
    await _ejecutar(conexion, msg, lambda m: m.async_probar_luz(msg["entidad"]))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMINIO}/recargar"})
@websocket_api.require_admin
@callback
def ws_recargar(hass, conexion, msg) -> None:
    """Vuelve a cargar la integración (perfiles y estado guardados) sin reiniciar."""
    entradas = hass.config_entries.async_entries(DOMINIO)
    if not entradas:
        _sin_motor(conexion, msg["id"])
        return
    hass.config_entries.async_schedule_reload(entradas[0].entry_id)
    conexion.send_result(msg["id"])


@websocket_api.websocket_command(
    {vol.Required("type"): f"{DOMINIO}/simulacion", vol.Required("activar"): bool}
)
@websocket_api.async_response
async def ws_simulacion(hass, conexion, msg) -> None:
    await _ejecutar(conexion, msg, lambda m: m.async_poner_simulacion(msg["activar"]))


@websocket_api.websocket_command({vol.Required("type"): f"{DOMINIO}/registro/borrar"})
@websocket_api.require_admin
@websocket_api.async_response
async def ws_borrar_registro(hass, conexion, msg) -> None:
    await _ejecutar(conexion, msg, lambda m: m.async_borrar_registro())
