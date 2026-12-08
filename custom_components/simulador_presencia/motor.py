"""Motor del simulador: decide qué luz se enciende, cuándo y hasta cuándo."""

from __future__ import annotations

from collections import deque
from copy import deepcopy
from datetime import datetime, timedelta
import logging
import random
from typing import Any

from homeassistant.const import (
    ATTR_ENTITY_ID,
    STATE_OFF,
    STATE_ON,
    SUN_EVENT_SUNSET,
)
from homeassistant.core import (
    CALLBACK_TYPE,
    Context,
    Event,
    EventStateChangedData,
    HomeAssistant,
    callback,
)
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.helpers.event import (
    async_call_later,
    async_track_point_in_time,
    async_track_state_change_event,
    async_track_time_interval,
)
from homeassistant.helpers.start import async_at_started
from homeassistant.helpers.storage import Store
from homeassistant.helpers.sun import get_astral_event_date
from homeassistant.util import dt as dt_util

from . import logica
from .const import (
    ALMACEN_VERSION,
    DOMINIO,
    ESTADO_ACTIVO,
    ESTADO_ESPERANDO,
    ESTADO_INACTIVO,
    ESTADO_SIMULANDO,
    INTERVALO_COMPROBACION_S,
    OPCION_APAGADO,
    PRUEBA_LUZ_S,
    REGISTRO_MAX,
    SENAL_CAMBIO,
)
from .modelo import normalizar_perfil

_LOGGER = logging.getLogger(__name__)

GUARDADO_DIFERIDO_S = 5
DIAS_PREVISION = 7


class Motor:
    """Estado y lógica del simulador (una instancia por entrada)."""

    def __init__(self, hass: HomeAssistant, opciones: dict[str, Any]) -> None:
        self.hass = hass
        self.opciones = opciones
        self._almacen_perfiles: Store[dict[str, Any]] = Store(
            hass, ALMACEN_VERSION, f"{DOMINIO}.perfiles"
        )
        self._almacen_estado: Store[dict[str, Any]] = Store(
            hass, ALMACEN_VERSION, f"{DOMINIO}.estado"
        )
        self._rng = random.Random()

        # Configuración
        self.perfiles: dict[str, dict[str, Any]] = {}

        # Estado persistente
        self.perfil_activo: str | None = None
        # Modo simulación: decide y registra como siempre, pero sin tocar ninguna luz
        self.simulacion: bool = False
        self.propias: dict[str, dict[str, str]] = {}
        self.proxima_tentativa: datetime | None = None
        self.sorteos: dict[str, Any] = {}
        self.veces: dict[str, int] = {}
        self.registro: deque[dict[str, Any]] = deque(maxlen=REGISTRO_MAX)

        # Estado calculado
        self.estado: str = ESTADO_INACTIVO
        self.activas: list[logica.Ventana] = []
        self.proxima: logica.Ventana | None = None

        # Internos
        self._contextos: deque[str] = deque(maxlen=200)
        self._apagados: dict[str, CALLBACK_TYPE] = {}
        self._quitar: list[CALLBACK_TYPE] = []
        self._quitar_escucha: CALLBACK_TYPE | None = None
        self._arrancado = False

    # ------------------------------------------------------------------
    # Ciclo de vida
    # ------------------------------------------------------------------

    async def async_cargar(self) -> None:
        """Lee perfiles y estado guardados."""
        datos = await self._almacen_perfiles.async_load() or {}
        for perfil in datos.get("perfiles", []):
            try:
                normal = normalizar_perfil(perfil, set(self.perfiles))
            except Exception as err:
                _LOGGER.warning("Perfil guardado no válido, se ignora: %s", err)
                continue
            self.perfiles[normal["id"]] = normal

        estado = await self._almacen_estado.async_load() or {}
        activo = estado.get("perfil_activo")
        self.perfil_activo = activo if activo in self.perfiles else None
        self.simulacion = bool(estado.get("simulacion", False))
        self.propias = dict(estado.get("propias", {}))
        self.sorteos = dict(estado.get("sorteos", {}))
        self.veces = dict(estado.get("veces", {}))
        self.registro.extend(estado.get("registro", []))
        if tentativa := estado.get("proxima_tentativa"):
            self.proxima_tentativa = dt_util.parse_datetime(tentativa)

    @callback
    def async_iniciar(self) -> None:
        """Arranca el motor cuando Home Assistant ha terminado de iniciarse."""
        self._quitar.append(async_at_started(self.hass, self._al_arrancar))

    async def _al_arrancar(self, _hass: HomeAssistant) -> None:
        self._arrancado = True
        ahora = dt_util.now()
        # Recupera las luces encendidas antes del reinicio
        for entidad, datos in list(self.propias.items()):
            estado = self.hass.states.get(entidad)
            if not datos.get("simulada") and (estado is None or estado.state != STATE_ON):
                self.propias.pop(entidad, None)
                continue
            hasta = dt_util.parse_datetime(datos["hasta"])
            if hasta is None or hasta <= ahora:
                await self._apagar(entidad, "fin tras reinicio")
            else:
                self._programar_apagado(entidad, hasta)
        self._actualizar_escucha()
        self._quitar.append(
            async_track_time_interval(
                self.hass,
                self._tick,
                timedelta(seconds=INTERVALO_COMPROBACION_S),
                name=f"{DOMINIO} comprobación",
            )
        )
        await self.async_comprobar()

    async def async_detener(self) -> None:
        """Libera temporizadores y guarda el estado (no apaga luces)."""
        for quitar in self._quitar:
            quitar()
        self._quitar.clear()
        for quitar in self._apagados.values():
            quitar()
        self._apagados.clear()
        if self._quitar_escucha:
            self._quitar_escucha()
            self._quitar_escucha = None
        await self._almacen_estado.async_save(self._datos_estado())

    # ------------------------------------------------------------------
    # Perfiles
    # ------------------------------------------------------------------

    def perfil_por_nombre(self, nombre: str) -> dict[str, Any] | None:
        buscado = nombre.strip().casefold()
        for perfil in self.perfiles.values():
            if perfil["id"] == nombre or perfil["nombre"].casefold() == buscado:
                return perfil
        return None

    @property
    def opciones_selector(self) -> list[str]:
        return [OPCION_APAGADO, *(p["nombre"] for p in self.perfiles.values())]

    async def async_guardar_perfil(self, datos: dict[str, Any]) -> dict[str, Any]:
        existente = datos.get("id")
        otros = {i for i in self.perfiles if i != existente}
        perfil = normalizar_perfil(datos, otros)
        nombre = perfil["nombre"].casefold()
        if nombre == OPCION_APAGADO.casefold() or any(
            p["nombre"].casefold() == nombre for i, p in self.perfiles.items() if i != perfil["id"]
        ):
            raise ServiceValidationError(
                translation_domain=DOMINIO,
                translation_key="nombre_repetido",
                translation_placeholders={"nombre": perfil["nombre"]},
            )
        self.perfiles[perfil["id"]] = perfil
        # Los cambios se aplican ya: se repiten los sorteos de este perfil
        self.sorteos = {
            k: v for k, v in self.sorteos.items() if not k.startswith(f"{perfil['id']}|")
        }
        await self._guardar_perfiles()
        if perfil["id"] == self.perfil_activo:
            self._actualizar_escucha()
            await self.async_comprobar()
        else:
            self._notificar()
        return perfil

    async def async_borrar_perfil(self, perfil_id: str) -> None:
        if perfil_id not in self.perfiles:
            raise self._error_perfil(perfil_id)
        if perfil_id == self.perfil_activo:
            await self.async_activar(None)
        del self.perfiles[perfil_id]
        await self._guardar_perfiles()
        self._notificar()

    async def async_duplicar_perfil(self, perfil_id: str) -> dict[str, Any]:
        if perfil_id not in self.perfiles:
            raise self._error_perfil(perfil_id)
        copia = deepcopy(self.perfiles[perfil_id])
        copia.pop("id")
        base = f"{copia['nombre']} (copia)"[:40]
        nombre, n = base, 2
        nombres = {p["nombre"].casefold() for p in self.perfiles.values()}
        while nombre.casefold() in nombres:
            nombre, n = f"{base[:36]} {n}", n + 1
        copia["nombre"] = nombre
        return await self.async_guardar_perfil(copia)

    async def async_ordenar_perfiles(self, orden: list[str]) -> None:
        nuevos = {i: self.perfiles[i] for i in orden if i in self.perfiles}
        nuevos.update({i: p for i, p in self.perfiles.items() if i not in nuevos})
        self.perfiles = nuevos
        await self._guardar_perfiles()
        self._notificar()

    async def _guardar_perfiles(self) -> None:
        await self._almacen_perfiles.async_save({"perfiles": list(self.perfiles.values())})

    def _error_perfil(self, perfil: str) -> ServiceValidationError:
        return ServiceValidationError(
            translation_domain=DOMINIO,
            translation_key="perfil_no_existe",
            translation_placeholders={"perfil": perfil},
        )

    # ------------------------------------------------------------------
    # Activación
    # ------------------------------------------------------------------

    async def async_activar(self, perfil: str | None) -> None:
        """Activa un perfil (por id o nombre) o detiene la simulación."""
        nuevo: str | None = None
        if perfil and perfil.casefold() != OPCION_APAGADO.casefold():
            encontrado = self.perfil_por_nombre(perfil)
            if encontrado is None:
                raise self._error_perfil(perfil)
            nuevo = encontrado["id"]
        if nuevo == self.perfil_activo:
            return

        if self.propias:
            saliente = self.perfiles.get(self.perfil_activo or "", {})
            if saliente.get("apagar_al_detener", True):
                for entidad in list(self.propias):
                    await self._apagar(entidad, "cambio de perfil")
            else:
                for entidad in list(self.propias):
                    self._soltar(entidad)

        anterior = self.perfil_activo
        self.perfil_activo = nuevo
        self.proxima_tentativa = None
        if nuevo:
            self._anotar("perfil", texto=f"Perfil activado: {self.perfiles[nuevo]['nombre']}")
        elif anterior in self.perfiles:
            self._anotar(
                "perfil", texto=f"Simulación detenida ({self.perfiles[anterior]['nombre']})"
            )
        self._actualizar_escucha()
        await self.async_comprobar()

    async def async_poner_simulacion(self, activar: bool) -> None:
        """Pasa a modo simulación (sin tocar luces) o vuelve al modo real."""
        if activar == self.simulacion:
            return
        for entidad in list(self.propias):
            if self.propias[entidad].get("simulada"):
                self._soltar(entidad)
            else:
                await self._apagar(entidad, "cambio a modo simulación")
        self.simulacion = activar
        self.proxima_tentativa = None
        self._anotar(
            "modo",
            texto="Modo simulación: se registra sin tocar luces" if activar else "Modo real",
        )
        await self.async_comprobar()

    async def async_borrar_registro(self) -> None:
        """Vacía el registro de actividad."""
        self.registro.clear()
        self._guardar_estado()
        self._notificar()

    # ------------------------------------------------------------------
    # Comprobación periódica
    # ------------------------------------------------------------------

    async def _tick(self, _ahora: datetime) -> None:
        await self.async_comprobar()

    async def async_comprobar(self) -> None:
        """Calcula ventanas, enciende luces si toca y notifica."""
        ahora = dt_util.now()
        perfil = self.perfiles.get(self.perfil_activo or "")
        if perfil is None:
            self.perfil_activo = None
            self.estado, self.activas, self.proxima = ESTADO_INACTIVO, [], None
            self._guardar_estado()
            self._notificar()
            return

        hoy = ahora.date()
        logica.limpiar_sorteos(self.sorteos, hoy - timedelta(days=2))
        self._limpiar_veces(ahora)
        ventanas = logica.ventanas_perfil(
            perfil,
            [hoy + timedelta(days=d) for d in range(-1, DIAS_PREVISION + 1)],
            self.sorteos,
            self._puesta_sol,
            dt_util.get_default_time_zone(),
            self._rng,
        )
        self.activas = logica.ventanas_activas(ventanas, ahora)
        self.proxima = logica.proxima_ventana(ventanas, ahora)

        if not self.activas:
            self.estado = ESTADO_ESPERANDO
            self.proxima_tentativa = None
        else:
            self.estado = ESTADO_SIMULANDO if self.simulacion else ESTADO_ACTIVO
            if self._arrancado and (
                self.proxima_tentativa is None or ahora >= self.proxima_tentativa
            ):
                await self._intentar_encender(perfil, ahora)
                self.proxima_tentativa = ahora + logica.calcular_pausa(perfil["ritmo"], self._rng)

        self._guardar_estado()
        self._notificar()

    async def _intentar_encender(self, perfil: dict[str, Any], ahora: datetime) -> None:
        ritmo = perfil["ritmo"]
        if len(self.propias) >= ritmo["simultaneas_max"]:
            return
        disponibles = logica.luces_de_ventanas(perfil, self.activas)
        noche = logica.noche_de(ahora).isoformat()
        candidatas = []
        for entidad, (luz, _fin) in disponibles.items():
            if entidad in self.propias:
                continue
            estado = self.hass.states.get(entidad)
            if estado is None or estado.state != STATE_OFF:
                continue  # encendida por alguien, o no disponible: no se toca
            if luz.get("veces_max") and self.veces.get(f"{noche}|{entidad}", 0) >= luz["veces_max"]:
                continue
            candidatas.append(luz)

        veces_noche = {
            clave.split("|", 1)[1]: n
            for clave, n in self.veces.items()
            if clave.startswith(f"{noche}|")
        }
        luz = logica.elegir_luz(candidatas, self._rng, veces_noche)
        if luz is None:
            return
        entidad = luz["entidad"]
        hasta = logica.calcular_apagado(luz, ritmo, ahora, disponibles[entidad][1], self._rng)
        if hasta is None:
            return
        await self._encender(luz, ahora, hasta)
        clave = f"{noche}|{entidad}"
        self.veces[clave] = self.veces.get(clave, 0) + 1

    # ------------------------------------------------------------------
    # Encender y apagar
    # ------------------------------------------------------------------

    async def _encender(self, luz: dict[str, Any], ahora: datetime, hasta: datetime) -> None:
        entidad = luz["entidad"]
        dominio = entidad.split(".", 1)[0]
        datos: dict[str, Any] = {ATTR_ENTITY_ID: entidad}
        if dominio == "light" and luz.get("brillo"):
            datos["brightness_pct"] = luz["brillo"]
        self.propias[entidad] = {
            "desde": ahora.isoformat(),
            "hasta": hasta.isoformat(),
        }
        if self.simulacion:
            self.propias[entidad]["simulada"] = True
            self._programar_apagado(entidad, hasta)
            self._anotar("encendido", entidad, f"hasta las {dt_util.as_local(hasta):%H:%M}")
            return
        try:
            await self.hass.services.async_call(
                dominio, "turn_on", datos, blocking=True, context=self._contexto()
            )
        except HomeAssistantError as err:
            self.propias.pop(entidad, None)
            self._anotar("error", entidad, f"No se pudo encender: {err}")
            _LOGGER.warning("No se pudo encender %s: %s", entidad, err)
            return
        self._programar_apagado(entidad, hasta)
        self._actualizar_escucha()
        self._anotar("encendido", entidad, f"hasta las {dt_util.as_local(hasta):%H:%M}")

    async def _apagar(self, entidad: str, motivo: str) -> None:
        simulada = self.propias.get(entidad, {}).get("simulada", False)
        self._soltar(entidad)
        if simulada:
            self._anotar("apagado", entidad, motivo, simulada=True)
            return
        estado = self.hass.states.get(entidad)
        if estado is None or estado.state == STATE_OFF:
            return
        try:
            await self.hass.services.async_call(
                entidad.split(".", 1)[0],
                "turn_off",
                {ATTR_ENTITY_ID: entidad},
                blocking=True,
                context=self._contexto(),
            )
        except HomeAssistantError as err:
            self._anotar("error", entidad, f"No se pudo apagar: {err}")
            _LOGGER.warning("No se pudo apagar %s: %s", entidad, err)
            return
        self._anotar("apagado", entidad, motivo)

    @callback
    def _soltar(self, entidad: str) -> None:
        """Deja de controlar una luz sin tocarla."""
        self.propias.pop(entidad, None)
        if quitar := self._apagados.pop(entidad, None):
            quitar()

    @callback
    def _programar_apagado(self, entidad: str, hasta: datetime) -> None:
        if quitar := self._apagados.pop(entidad, None):
            quitar()

        async def _al_vencer(_ahora: datetime) -> None:
            self._apagados.pop(entidad, None)
            if entidad in self.propias:
                await self._apagar(entidad, "fin del tiempo")
                self._guardar_estado()
                self._notificar()

        self._apagados[entidad] = async_track_point_in_time(self.hass, _al_vencer, hasta)

    def _contexto(self) -> Context:
        contexto = Context()
        self._contextos.append(contexto.id)
        return contexto

    @callback
    def _actualizar_escucha(self) -> None:
        """Vigila las luces del perfil activo para respetar a las personas."""
        if self._quitar_escucha:
            self._quitar_escucha()
            self._quitar_escucha = None
        perfil = self.perfiles.get(self.perfil_activo or "")
        entidades = set(self.propias)
        if perfil:
            entidades.update(luz["entidad"] for luz in perfil["luces"])
        if entidades:
            self._quitar_escucha = async_track_state_change_event(
                self.hass, sorted(entidades), self._al_cambiar_luz
            )

    @callback
    def _al_cambiar_luz(self, evento: Event[EventStateChangedData]) -> None:
        """Si alguien apaga una luz del simulador, deja de ser suya."""
        entidad = evento.data["entity_id"]
        nuevo = evento.data["new_state"]
        if entidad not in self.propias or evento.context.id in self._contextos:
            return
        if self.propias[entidad].get("simulada"):
            return  # la luz real no la controla el simulador
        if nuevo is None or nuevo.state != STATE_ON:
            self._soltar(entidad)
            self._anotar("manual", entidad, "apagada por una persona; se libera")
            self._guardar_estado()
            self._notificar()

    # ------------------------------------------------------------------
    # Prueba de luz
    # ------------------------------------------------------------------

    async def async_probar_luz(self, entidad: str) -> None:
        """Enciende una luz unos segundos para identificarla."""
        estado = self.hass.states.get(entidad)
        if estado is None:
            raise ServiceValidationError(
                translation_domain=DOMINIO,
                translation_key="entidad_no_existe",
                translation_placeholders={"entidad": entidad},
            )
        if estado.state == STATE_ON:
            return
        dominio = entidad.split(".", 1)[0]
        await self.hass.services.async_call(
            dominio, "turn_on", {ATTR_ENTITY_ID: entidad}, blocking=True, context=self._contexto()
        )

        async def _volver(_ahora: datetime) -> None:
            actual = self.hass.states.get(entidad)
            if entidad not in self.propias and actual and actual.state == STATE_ON:
                await self.hass.services.async_call(
                    dominio, "turn_off", {ATTR_ENTITY_ID: entidad}, context=self._contexto()
                )

        self._quitar.append(async_call_later(self.hass, PRUEBA_LUZ_S, _volver))

    # ------------------------------------------------------------------
    # Utilidades
    # ------------------------------------------------------------------

    def _puesta_sol(self, fecha) -> datetime | None:
        return get_astral_event_date(self.hass, SUN_EVENT_SUNSET, fecha)

    def _limpiar_veces(self, ahora: datetime) -> None:
        noche = logica.noche_de(ahora).isoformat()
        self.veces = {k: v for k, v in self.veces.items() if k.startswith(f"{noche}|")}

    def _nombre(self, entidad: str | None) -> str:
        if not entidad:
            return ""
        estado = self.hass.states.get(entidad)
        return estado.name if estado else entidad

    @callback
    def _anotar(
        self,
        tipo: str,
        entidad: str | None = None,
        texto: str = "",
        simulada: bool | None = None,
    ) -> None:
        if simulada is None:
            simulada = self.simulacion and tipo in ("encendido", "apagado")
        self.registro.append(
            {
                "t": dt_util.now().isoformat(timespec="seconds"),
                "tipo": tipo,
                "entidad": entidad,
                "nombre": self._nombre(entidad),
                "texto": texto,
                "simulada": simulada,
            }
        )

    def _datos_estado(self) -> dict[str, Any]:
        return {
            "perfil_activo": self.perfil_activo,
            "simulacion": self.simulacion,
            "propias": self.propias,
            "proxima_tentativa": (
                self.proxima_tentativa.isoformat() if self.proxima_tentativa else None
            ),
            "sorteos": self.sorteos,
            "veces": self.veces,
            "registro": list(self.registro),
        }

    @callback
    def _guardar_estado(self) -> None:
        self._almacen_estado.async_delay_save(self._datos_estado, GUARDADO_DIFERIDO_S)

    @callback
    def _notificar(self) -> None:
        async_dispatcher_send(self.hass, SENAL_CAMBIO)

    # ------------------------------------------------------------------
    # Vista para entidades, panel y tarjeta
    # ------------------------------------------------------------------

    @property
    def nombre_perfil_activo(self) -> str | None:
        perfil = self.perfiles.get(self.perfil_activo or "")
        return perfil["nombre"] if perfil else None

    def _franja(self, franja_id: str) -> dict[str, Any]:
        perfil = self.perfiles.get(self.perfil_activo or "", {})
        for franja in perfil.get("franjas", []):
            if franja["id"] == franja_id:
                return franja
        return {}

    def ventana_json(self, ventana: logica.Ventana | None) -> dict[str, Any] | None:
        if ventana is None:
            return None
        franja = self._franja(ventana.franja_id)
        return {
            "franja": ventana.franja_id,
            "nombre": franja.get("nombre") or "",
            "inicio": ventana.inicio.isoformat(),
            "fin": ventana.fin.isoformat(),
        }

    def luces_encendidas(self) -> list[dict[str, Any]]:
        return [
            {
                "entidad": entidad,
                "nombre": self._nombre(entidad),
                "desde": datos["desde"],
                "hasta": datos["hasta"],
                "simulada": datos.get("simulada", False),
            }
            for entidad, datos in sorted(self.propias.items(), key=lambda x: x[1]["hasta"])
        ]

    def instantanea(self) -> dict[str, Any]:
        """Todo lo que necesitan el panel y la tarjeta."""
        return {
            "estado": self.estado,
            "simulacion": self.simulacion,
            "perfil_activo": self.perfil_activo,
            "perfiles": list(self.perfiles.values()),
            "activas": [self.ventana_json(v) for v in self.activas],
            "proxima": self.ventana_json(self.proxima),
            "luces": self.luces_encendidas(),
            "proxima_tentativa": (
                self.proxima_tentativa.isoformat() if self.proxima_tentativa else None
            ),
            "registro": list(reversed(self.registro)),
            "opciones": dict(self.opciones),
        }
