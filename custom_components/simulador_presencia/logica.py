"""Cálculos puros del simulador (sin dependencias de Home Assistant).

Todo lo que implica azar recibe un ``random.Random`` para poder probarlo.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, tzinfo
import random
from typing import Any

from .const import DURACION_MINIMA_MIN, INICIO_PUESTA_SOL, MARGEN_FIN_MIN

# Una franja cuyo fin es anterior al inicio pasa al día siguiente solo si el
# fin cae antes de mediodía (p. ej. 23:00 -> 06:00). Si no, la franja queda
# vacía ese día (p. ej. "puesta de sol -> 21:30" en pleno verano).
_MEDIODIA = time(12, 0)

PuestaSol = Callable[[date], datetime | None]


@dataclass(frozen=True, slots=True)
class Ventana:
    """Una franja concreta en una fecha concreta, ya sorteada."""

    franja_id: str
    clave: str
    inicio: datetime
    fin: datetime
    apagar_al_fin: bool = True

    def contiene(self, instante: datetime) -> bool:
        return self.inicio <= instante < self.fin


def _hora(texto: str) -> time:
    h, m = texto.split(":")[:2]
    return time(int(h), int(m))


def clave_sorteo(perfil_id: str, franja_id: str, fecha: date) -> str:
    return f"{perfil_id}|{franja_id}|{fecha.isoformat()}"


def ventana_base(
    franja: dict[str, Any], fecha: date, puesta_sol: PuestaSol, zona: tzinfo
) -> tuple[datetime, datetime] | None:
    """Inicio y fin teóricos (sin azar) de una franja en una fecha."""
    if fecha.weekday() not in franja.get("dias", range(7)):
        return None

    inicio: datetime | None = None
    if franja.get("inicio_tipo") == INICIO_PUESTA_SOL:
        puesta = puesta_sol(fecha)
        if puesta is not None:
            inicio = puesta.astimezone(zona) + timedelta(
                minutes=franja.get("inicio_desfase_min", 0)
            )
    if inicio is None:  # inicio fijo, o sin puesta de sol (latitudes polares)
        inicio = datetime.combine(fecha, _hora(franja.get("inicio_hora", "20:00")), zona)

    hora_fin = _hora(franja.get("fin_hora", "23:30"))
    fin = datetime.combine(fecha, hora_fin, zona)
    if fin <= inicio:
        if hora_fin >= _MEDIODIA:
            return None
        fin = datetime.combine(fecha + timedelta(days=1), hora_fin, zona)
    return inicio, fin


def sortear_ventana(
    perfil_id: str,
    franja: dict[str, Any],
    fecha: date,
    puesta_sol: PuestaSol,
    zona: tzinfo,
    rng: random.Random,
) -> Ventana | None:
    """Aplica las variaciones aleatorias a la ventana teórica."""
    base = ventana_base(franja, fecha, puesta_sol, zona)
    if base is None:
        return None
    inicio, fin = base
    var_ini = franja.get("inicio_variacion_min", 0)
    var_fin = franja.get("fin_variacion_min", 0)
    if var_ini:
        inicio += timedelta(minutes=rng.randint(-var_ini, var_ini))
    if var_fin:
        fin += timedelta(minutes=rng.randint(-var_fin, var_fin))
    if fin - inicio < timedelta(minutes=DURACION_MINIMA_MIN):
        return None
    return Ventana(
        franja["id"],
        clave_sorteo(perfil_id, franja["id"], fecha),
        inicio,
        fin,
        franja.get("apagar_al_fin", True),
    )


def ventanas_perfil(
    perfil: dict[str, Any],
    fechas: Iterable[date],
    sorteos: dict[str, Any],
    puesta_sol: PuestaSol,
    zona: tzinfo,
    rng: random.Random,
) -> list[Ventana]:
    """Ventanas del perfil en las fechas dadas.

    Cada ventana se sortea una sola vez y se guarda en ``sorteos`` para que
    no cambie entre comprobaciones ni tras un reinicio. Las fechas sin
    ventana se guardan como ``None``.
    """
    resultado: list[Ventana] = []
    for fecha in fechas:
        for franja in perfil.get("franjas", []):
            clave = clave_sorteo(perfil["id"], franja["id"], fecha)
            if clave in sorteos:
                guardado = sorteos[clave]
                if guardado is None:
                    continue
                ventana = Ventana(
                    franja["id"],
                    clave,
                    datetime.fromisoformat(guardado["inicio"]),
                    datetime.fromisoformat(guardado["fin"]),
                    franja.get("apagar_al_fin", True),
                )
            else:
                ventana = sortear_ventana(perfil["id"], franja, fecha, puesta_sol, zona, rng)
                sorteos[clave] = (
                    None
                    if ventana is None
                    else {"inicio": ventana.inicio.isoformat(), "fin": ventana.fin.isoformat()}
                )
                if ventana is None:
                    continue
            resultado.append(ventana)
    resultado.sort(key=lambda v: v.inicio)
    return resultado


def ventanas_activas(ventanas: Iterable[Ventana], ahora: datetime) -> list[Ventana]:
    return [v for v in ventanas if v.contiene(ahora)]


def proxima_ventana(ventanas: Iterable[Ventana], ahora: datetime) -> Ventana | None:
    futuras = [v for v in ventanas if v.inicio > ahora]
    return min(futuras, key=lambda v: v.inicio) if futuras else None


def limpiar_sorteos(sorteos: dict[str, Any], desde: date) -> None:
    """Olvida los sorteos de fechas anteriores a ``desde``."""
    for clave in list(sorteos):
        try:
            fecha = date.fromisoformat(clave.rsplit("|", 1)[1])
        except (IndexError, ValueError):
            fecha = date.min
        if fecha < desde:
            del sorteos[clave]


def luces_de_ventanas(
    perfil: dict[str, Any], activas: list[Ventana]
) -> dict[str, tuple[dict[str, Any], datetime | None]]:
    """Luces que pueden encenderse ahora y hasta cuándo pueden durar.

    El límite es el fin de su ventana activa más larga, o ``None`` si alguna
    de sus ventanas activas no obliga a apagar al terminar.
    """
    resultado: dict[str, tuple[dict[str, Any], datetime | None]] = {}
    for luz in perfil.get("luces", []):
        if luz.get("peso", 0) <= 0:
            continue
        propias = luz.get("franjas") or None
        suyas = [v for v in activas if propias is None or v.franja_id in propias]
        if not suyas:
            continue
        limite = None if any(not v.apagar_al_fin for v in suyas) else max(v.fin for v in suyas)
        resultado[luz["entidad"]] = (luz, limite)
    return resultado


def elegir_luz(
    candidatas: list[dict[str, Any]],
    rng: random.Random,
    veces: dict[str, int] | None = None,
) -> dict[str, Any] | None:
    """Elección aleatoria ponderada por el peso de cada luz.

    Si alguna luz no ha llegado aún a sus ``veces_min`` de la noche, se elige
    entre esas primero.
    """
    validas = [luz for luz in candidatas if luz.get("peso", 0) > 0]
    if veces is not None:
        pendientes = [
            luz
            for luz in validas
            if luz.get("veces_min") and veces.get(luz["entidad"], 0) < luz["veces_min"]
        ]
        validas = pendientes or validas
    if not validas:
        return None
    return rng.choices(validas, weights=[luz["peso"] for luz in validas], k=1)[0]


def calcular_apagado(
    luz: dict[str, Any],
    ritmo: dict[str, Any],
    ahora: datetime,
    fin_ventana: datetime | None,
    rng: random.Random,
) -> datetime | None:
    """Momento de apagado de una luz que se enciende ahora.

    La duración sale de la propia luz o, si no la tiene, del ritmo del
    perfil. Si hay ``fin_ventana``, nunca lo pasa: se apaga entre 1 y 5
    minutos antes, para que las luces no se apaguen todas a la vez. Si el
    tiempo disponible es demasiado corto, devuelve ``None``.
    """
    minimo = luz.get("duracion_min") or ritmo["encendido_min"]
    maximo = luz.get("duracion_max") or ritmo["encendido_max"]
    if minimo > maximo:
        minimo, maximo = maximo, minimo
    duracion = timedelta(minutes=rng.uniform(minimo, maximo))
    hasta = ahora + duracion
    if fin_ventana is not None:
        hasta = min(hasta, fin_ventana - timedelta(minutes=rng.uniform(*MARGEN_FIN_MIN)))
    if hasta - ahora < timedelta(minutes=min(DURACION_MINIMA_MIN, minimo)):
        return None
    return hasta


def calcular_pausa(ritmo: dict[str, Any], rng: random.Random) -> timedelta:
    return timedelta(minutes=rng.uniform(ritmo["pausa_min"], ritmo["pausa_max"]))


def noche_de(instante: datetime) -> date:
    """La "noche" a la que pertenece un instante (cambia a mediodía)."""
    return (instante - timedelta(hours=12)).date()
