"""Pruebas de la integración completa dentro de Home Assistant."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from freezegun.api import FrozenDateTimeFactory
import pytest
from pytest_homeassistant_custom_component.common import (
    MockConfigEntry,
    async_fire_time_changed,
    async_mock_service,
)

from custom_components.simulador_presencia.const import DOMINIO
from homeassistant.config_entries import ConfigEntryState
from homeassistant.core import Context, HomeAssistant
from homeassistant.exceptions import ServiceValidationError

ZONA = ZoneInfo("Europe/Madrid")
SELECTOR = "select.simulador_presencia_perfil"
SENSOR = "sensor.simulador_presencia_estado"

PERFIL = {
    "nombre": "Vacaciones",
    "franjas": [
        {"id": "tarde", "inicio_hora": "20:00", "fin_hora": "23:00"},
        {"id": "noche", "inicio_hora": "23:00", "fin_hora": "06:00"},
    ],
    "ritmo": {
        "encendido_min": 20,
        "encendido_max": 30,
        "pausa_min": 1,
        "pausa_max": 2,
        "simultaneas_max": 1,
    },
    "luces": [
        {"entidad": "light.salon", "peso": 5, "franjas": ["tarde"]},
        {"entidad": "light.pasillo", "peso": 5, "franjas": ["noche"]},
    ],
}


def _motor_de(hass: HomeAssistant):
    return hass.config_entries.async_entries(DOMINIO)[0].runtime_data


async def _preparar(hass: HomeAssistant, freezer: FrozenDateTimeFactory, hora: datetime):
    await hass.config.async_set_time_zone("Europe/Madrid")
    freezer.move_to(hora)
    hass.states.async_set("light.salon", "off")
    hass.states.async_set("light.pasillo", "off")
    encender = async_mock_service(hass, "light", "turn_on")
    apagar = async_mock_service(hass, "light", "turn_off")
    entrada = MockConfigEntry(domain=DOMINIO, title="Simulador de presencia")
    entrada.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entrada.entry_id)
    await hass.async_block_till_done()
    motor = entrada.runtime_data
    await motor.async_guardar_perfil(PERFIL)
    return entrada, motor, encender, apagar


async def test_carga_y_entidades(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    entrada, _motor, _e, _a = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 12, 0, tzinfo=ZONA)
    )
    assert entrada.state is ConfigEntryState.LOADED
    await hass.async_block_till_done()
    assert hass.states.get(SENSOR).state == "inactivo"
    assert hass.states.get(SELECTOR).attributes["options"] == ["Apagado", "Vacaciones"]


async def test_enciende_en_franja_y_apaga_al_detener(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
):
    _entrada, motor, encender, apagar = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 21, 0, tzinfo=ZONA)
    )
    await hass.services.async_call(
        "select", "select_option", {"entity_id": SELECTOR, "option": "Vacaciones"}, blocking=True
    )
    await hass.async_block_till_done()
    assert hass.states.get(SENSOR).state == "activo"
    assert [c.data["entity_id"] for c in encender] == ["light.salon"]
    assert "light.salon" in motor.propias

    # Solo una simultánea: aunque pase la pausa no enciende otra
    hass.states.async_set("light.salon", "on", context=Context(id=motor._contextos[-1]))
    freezer.tick(timedelta(minutes=3))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert len(encender) == 1

    await hass.services.async_call(DOMINIO, "detener", blocking=True)
    await hass.async_block_till_done()
    assert [c.data["entity_id"] for c in apagar] == ["light.salon"]
    assert hass.states.get(SENSOR).state == "inactivo"


async def test_no_toca_luces_encendidas_por_personas(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
):
    _entrada, motor, encender, apagar = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 21, 0, tzinfo=ZONA)
    )
    hass.states.async_set("light.salon", "on")  # la encendió alguien
    await motor.async_activar("vacaciones")
    await hass.async_block_till_done()
    assert encender == []  # el pasillo no está en esta franja

    hass.states.async_set("light.salon", "off")
    freezer.tick(timedelta(minutes=3))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert len(encender) == 1

    # Alguien la apaga a mano: el simulador la suelta y no la vuelve a apagar
    hass.states.async_set("light.salon", "on", context=Context(id=motor._contextos[-1]))
    hass.states.async_set("light.salon", "off")
    await hass.async_block_till_done()
    assert motor.propias == {}
    assert apagar == []


async def test_apaga_al_vencer(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    _entrada, motor, _encender, apagar = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 21, 0, tzinfo=ZONA)
    )
    await motor.async_activar("Vacaciones")
    await hass.async_block_till_done()
    hass.states.async_set("light.salon", "on", context=Context(id=motor._contextos[-1]))
    await hass.async_block_till_done()
    freezer.tick(timedelta(minutes=31))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert [c.data["entity_id"] for c in apagar][:1] == ["light.salon"]


async def test_franja_nocturna_usa_otra_luz(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    _entrada, motor, encender, _a = await _preparar(
        hass, freezer, datetime(2026, 12, 8, 2, 0, tzinfo=ZONA)
    )
    await motor.async_activar("Vacaciones")
    await hass.async_block_till_done()
    assert [c.data["entity_id"] for c in encender] == ["light.pasillo"]


async def test_sigue_tras_recargar(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    entrada, motor, _e, _a = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 21, 0, tzinfo=ZONA)
    )
    await motor.async_activar("Vacaciones")
    await hass.async_block_till_done()
    hass.states.async_set("light.salon", "on", context=Context(id=motor._contextos[-1]))
    hasta = motor.propias["light.salon"]["hasta"]

    assert await hass.config_entries.async_reload(entrada.entry_id)
    await hass.async_block_till_done()
    nuevo = entrada.runtime_data
    assert nuevo is not motor
    assert nuevo.perfil_activo == "vacaciones"
    assert nuevo.propias["light.salon"]["hasta"] == hasta
    assert "light.salon" in nuevo._apagados


async def test_perfil_inexistente(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    await _preparar(hass, freezer, datetime(2026, 12, 7, 12, 0, tzinfo=ZONA))
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMINIO, "activar", {"perfil": "Nada"}, blocking=True)


async def test_websocket(hass: HomeAssistant, freezer: FrozenDateTimeFactory, hass_ws_client):
    cliente = await hass_ws_client(hass)  # antes de mover el reloj (validez del token)
    await _preparar(hass, freezer, datetime(2026, 12, 7, 12, 0, tzinfo=ZONA))
    await cliente.send_json_auto_id({"type": f"{DOMINIO}/suscribir"})
    assert (await cliente.receive_json())["success"]
    evento = await cliente.receive_json()
    assert evento["event"]["perfiles"][0]["nombre"] == "Vacaciones"

    await cliente.send_json_auto_id(
        {"type": f"{DOMINIO}/perfil/duplicar", "perfil_id": "vacaciones"}
    )
    while (respuesta := await cliente.receive_json())["type"] == "event":
        pass
    assert respuesta["success"], respuesta
    assert respuesta["result"]["nombre"] == "Vacaciones (copia)"

    await cliente.send_json_auto_id(
        {"type": f"{DOMINIO}/perfil/guardar", "perfil": {"nombre": "vacaciones"}}
    )
    while (respuesta := await cliente.receive_json())["type"] == "event":
        pass
    assert not respuesta["success"]

    await cliente.send_json_auto_id({"type": f"{DOMINIO}/registro/borrar"})
    while (respuesta := await cliente.receive_json())["type"] == "event":
        pass
    assert respuesta["success"]
    assert list(_motor_de(hass).registro) == []


async def test_perfil_que_no_apaga_al_detener(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    _entrada, motor, encender, apagar = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 21, 0, tzinfo=ZONA)
    )
    await motor.async_guardar_perfil({**PERFIL, "id": "vacaciones", "apagar_al_detener": False})
    await motor.async_activar("Vacaciones")
    await hass.async_block_till_done()
    assert len(encender) == 1
    await motor.async_activar(None)
    await hass.async_block_till_done()
    assert apagar == []
    assert motor.propias == {}


async def test_recargar_por_websocket(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, hass_ws_client
):
    cliente = await hass_ws_client(hass)
    entrada, motor, _e, _a = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 12, 0, tzinfo=ZONA)
    )
    await cliente.send_json_auto_id({"type": f"{DOMINIO}/recargar"})
    assert (await cliente.receive_json())["success"]
    await hass.async_block_till_done()
    assert entrada.runtime_data is not motor
    assert "vacaciones" in entrada.runtime_data.perfiles


async def test_modo_simulacion_no_toca_luces(hass: HomeAssistant, freezer: FrozenDateTimeFactory):
    _entrada, motor, encender, apagar = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 21, 0, tzinfo=ZONA)
    )
    await hass.services.async_call(
        "switch", "turn_on", {"entity_id": "switch.simulador_presencia_simulacion"}, blocking=True
    )
    await motor.async_activar("Vacaciones")
    await hass.async_block_till_done()
    assert hass.states.get(SENSOR).state == "simulando"
    assert encender == []
    assert motor.propias["light.salon"]["simulada"] is True
    assert motor.registro[-1]["simulada"] is True

    # Al vencer se apunta el apagado, sin llamar a ningún servicio
    freezer.tick(timedelta(minutes=31))
    async_fire_time_changed(hass)
    await hass.async_block_till_done()
    assert apagar == []
    assert any(r["tipo"] == "apagado" and r["simulada"] for r in motor.registro)

    # Sigue tras recargar
    assert await hass.config_entries.async_reload(_entrada.entry_id)
    await hass.async_block_till_done()
    assert _entrada.runtime_data.simulacion is True
    assert hass.states.get("switch.simulador_presencia_simulacion").state == "on"


async def test_pasar_a_simulacion_apaga_las_reales(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory
):
    _entrada, motor, _encender, apagar = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 21, 0, tzinfo=ZONA)
    )
    await motor.async_activar("Vacaciones")
    await hass.async_block_till_done()
    hass.states.async_set("light.salon", "on", context=Context(id=motor._contextos[-1]))
    await hass.async_block_till_done()
    await motor.async_poner_simulacion(True)
    await hass.async_block_till_done()
    assert [c.data["entity_id"] for c in apagar] == ["light.salon"]


async def test_estado_se_guarda_al_apagar_home_assistant(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, hass_storage
):
    from homeassistant.const import EVENT_HOMEASSISTANT_FINAL_WRITE

    _entrada, motor, _e, _a = await _preparar(
        hass, freezer, datetime(2026, 12, 7, 12, 0, tzinfo=ZONA)
    )
    await motor.async_poner_simulacion(True)
    await motor.async_activar("Vacaciones")
    await hass.async_block_till_done()
    # Apagado de Home Assistant justo después (antes del guardado diferido)
    hass.bus.async_fire(EVENT_HOMEASSISTANT_FINAL_WRITE)
    await hass.async_block_till_done()
    guardado = hass_storage[f"{DOMINIO}.estado"]["data"]
    assert guardado["perfil_activo"] == "vacaciones"
    assert guardado["simulacion"] is True


async def test_arranque_recupera_perfil_y_modo(
    hass: HomeAssistant, freezer: FrozenDateTimeFactory, hass_storage
):
    from custom_components.simulador_presencia.modelo import normalizar_perfil

    await hass.config.async_set_time_zone("Europe/Madrid")
    freezer.move_to(datetime(2026, 12, 7, 21, 0, tzinfo=ZONA))
    hass.states.async_set("light.salon", "off")
    hass.states.async_set("light.pasillo", "off")
    encender = async_mock_service(hass, "light", "turn_on")
    perfil = normalizar_perfil(PERFIL, set())
    hass_storage[f"{DOMINIO}.perfiles"] = {
        "version": 1,
        "minor_version": 1,
        "key": f"{DOMINIO}.perfiles",
        "data": {"perfiles": [perfil]},
    }
    hass_storage[f"{DOMINIO}.estado"] = {
        "version": 1,
        "minor_version": 1,
        "key": f"{DOMINIO}.estado",
        "data": {"perfil_activo": "vacaciones", "simulacion": True},
    }
    entrada = MockConfigEntry(domain=DOMINIO, title="Simulador de presencia")
    entrada.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entrada.entry_id)
    await hass.async_block_till_done()
    assert hass.states.get(SELECTOR).state == "Vacaciones"
    assert hass.states.get("switch.simulador_presencia_simulacion").state == "on"
    assert hass.states.get(SENSOR).state == "simulando"
    assert encender == []
