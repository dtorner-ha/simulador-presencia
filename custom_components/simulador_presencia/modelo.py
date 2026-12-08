"""Modelo de datos: perfiles, franjas, ritmo y luces.

Un perfil se guarda como un diccionario simple (serializable en JSON):

    {
      "id": "vacaciones",
      "nombre": "Vacaciones",
      "icono": "mdi:bag-suitcase",
      "franjas": [
        {
          "id": "noche",
          "nombre": "Noche",
          "inicio_tipo": "puesta_sol",      # o "fijo"
          "inicio_hora": "20:30",           # solo con inicio fijo
          "inicio_desfase_min": 15,         # solo con puesta de sol (+/-)
          "inicio_variacion_min": 10,       # azar +/- sobre el inicio
          "fin_hora": "01:30",
          "fin_variacion_min": 20,          # azar +/- sobre el fin
          "apagar_al_fin": True,            # False: la franja solo limita cuándo
                                            # se encienden; pueden seguir después
          "dias": [0, 1, 2, 3, 4, 5, 6]     # 0 = lunes
        }
      ],
      "ritmo": {
        "encendido_min": 5, "encendido_max": 40,
        "pausa_min": 2, "pausa_max": 15,
        "simultaneas_max": 2
      },
      "luces": [
        {
          "entidad": "light.salon",
          "peso": 3,                 # 0 = nunca, 5 = muy a menudo
          "franjas": [],             # vacío = todas las franjas del perfil
          "duracion_min": None,      # minutos; None = usa el ritmo del perfil
          "duracion_max": None,
          "brillo": None,            # 1-100 %; None = sin indicar
          "veces_min": None,         # encendidos que se intentan garantizar por noche
          "veces_max": None          # encendidos máximos por noche
        }
      ],
      "apagar_al_detener": True      # al desactivar el perfil apaga sus luces
    }
"""

from __future__ import annotations

from copy import deepcopy
import re
from typing import Any
import unicodedata
from uuid import uuid4

import voluptuous as vol

from .const import DOMINIOS_LUCES, INICIO_FIJO, TIPOS_INICIO

_HORA = re.compile(r"^([01]\d|2[0-3]):[0-5]\d$")


def _hora(valor: Any) -> str:
    """Valida una hora HH:MM."""
    texto = str(valor).strip()
    if len(texto) == 8 and texto.count(":") == 2:  # HH:MM:SS -> HH:MM
        texto = texto[:5]
    if not _HORA.match(texto):
        raise vol.Invalid(f"Hora no válida: {valor}")
    return texto


def _entidad(valor: Any) -> str:
    texto = str(valor).strip().lower()
    dominio, _, objeto = texto.partition(".")
    if dominio not in DOMINIOS_LUCES or not objeto:
        raise vol.Invalid(f"Entidad no admitida: {valor}")
    return texto


def _min_opcional(maximo: int):
    return vol.Any(None, vol.All(vol.Coerce(int), vol.Range(min=1, max=maximo)))


ESQUEMA_FRANJA = vol.Schema(
    {
        vol.Optional("id"): vol.All(str, vol.Length(min=1, max=40)),
        vol.Optional("nombre", default=""): vol.All(str, vol.Length(max=60)),
        vol.Optional("inicio_tipo", default=INICIO_FIJO): vol.In(TIPOS_INICIO),
        vol.Optional("inicio_hora", default="20:00"): _hora,
        vol.Optional("inicio_desfase_min", default=0): vol.All(
            vol.Coerce(int), vol.Range(min=-180, max=180)
        ),
        vol.Optional("inicio_variacion_min", default=0): vol.All(
            vol.Coerce(int), vol.Range(min=0, max=120)
        ),
        vol.Optional("fin_hora", default="23:30"): _hora,
        vol.Optional("fin_variacion_min", default=0): vol.All(
            vol.Coerce(int), vol.Range(min=0, max=120)
        ),
        vol.Optional("apagar_al_fin", default=True): bool,
        vol.Optional("dias", default=lambda: list(range(7))): vol.All(
            [vol.All(vol.Coerce(int), vol.Range(min=0, max=6))],
            vol.Length(min=1),
        ),
    },
    extra=vol.REMOVE_EXTRA,
)

ESQUEMA_RITMO = vol.Schema(
    {
        vol.Optional("encendido_min", default=5): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=720)
        ),
        vol.Optional("encendido_max", default=40): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=720)
        ),
        vol.Optional("pausa_min", default=2): vol.All(vol.Coerce(int), vol.Range(min=0, max=240)),
        vol.Optional("pausa_max", default=15): vol.All(vol.Coerce(int), vol.Range(min=0, max=240)),
        vol.Optional("simultaneas_max", default=2): vol.All(
            vol.Coerce(int), vol.Range(min=1, max=20)
        ),
    },
    extra=vol.REMOVE_EXTRA,
)

ESQUEMA_LUZ = vol.Schema(
    {
        vol.Required("entidad"): _entidad,
        vol.Optional("peso", default=3): vol.All(vol.Coerce(int), vol.Range(min=0, max=5)),
        vol.Optional("franjas", default=list): [str],
        vol.Optional("duracion_min", default=None): _min_opcional(720),
        vol.Optional("duracion_max", default=None): _min_opcional(720),
        vol.Optional("brillo", default=None): vol.Any(
            None, vol.All(vol.Coerce(int), vol.Range(min=1, max=100))
        ),
        vol.Optional("veces_min", default=None): vol.Any(
            None, vol.All(vol.Coerce(int), vol.Range(min=1, max=50))
        ),
        vol.Optional("veces_max", default=None): vol.Any(
            None, vol.All(vol.Coerce(int), vol.Range(min=1, max=50))
        ),
    },
    extra=vol.REMOVE_EXTRA,
)

ESQUEMA_PERFIL = vol.Schema(
    {
        vol.Optional("id"): vol.Any(None, vol.All(str, vol.Length(max=60))),
        vol.Required("nombre"): vol.All(str, vol.Strip, vol.Length(min=1, max=40)),
        vol.Optional("icono", default="mdi:home-lightbulb-outline"): vol.All(
            str, vol.Length(max=60)
        ),
        vol.Optional("franjas", default=list): [ESQUEMA_FRANJA],
        vol.Optional("ritmo", default=dict): ESQUEMA_RITMO,
        vol.Optional("luces", default=list): [ESQUEMA_LUZ],
        vol.Optional("apagar_al_detener", default=True): bool,
    },
    extra=vol.REMOVE_EXTRA,
)


def crear_slug(texto: str) -> str:
    """Convierte un nombre en un identificador sencillo."""
    normal = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "_", normal.lower()).strip("_")
    return slug or "perfil"


def normalizar_perfil(datos: dict[str, Any], ids_existentes: set[str]) -> dict[str, Any]:
    """Valida un perfil y completa identificadores y coherencias.

    - Asigna id al perfil (a partir del nombre) y a cada franja.
    - Ordena mínimos y máximos si vienen al revés.
    - Elimina luces repetidas y referencias a franjas que no existen.
    """
    perfil = ESQUEMA_PERFIL(deepcopy(datos))

    if not perfil.get("id"):
        base = crear_slug(perfil["nombre"])
        nuevo, n = base, 2
        while nuevo in ids_existentes:
            nuevo, n = f"{base}_{n}", n + 1
        perfil["id"] = nuevo

    ids_franjas: set[str] = set()
    for franja in perfil["franjas"]:
        if not franja.get("id") or franja["id"] in ids_franjas:
            franja["id"] = uuid4().hex[:8]
        ids_franjas.add(franja["id"])
        franja["dias"] = sorted(set(franja["dias"]))

    ritmo = perfil["ritmo"]
    for clave in ("encendido", "pausa"):
        mn, mx = ritmo[f"{clave}_min"], ritmo[f"{clave}_max"]
        if mn > mx:
            ritmo[f"{clave}_min"], ritmo[f"{clave}_max"] = mx, mn

    vistas: set[str] = set()
    luces = []
    for luz in perfil["luces"]:
        if luz["entidad"] in vistas:
            continue
        vistas.add(luz["entidad"])
        luz["franjas"] = [f for f in luz["franjas"] if f in ids_franjas]
        mn, mx = luz["duracion_min"], luz["duracion_max"]
        if mn is not None and mx is None:
            luz["duracion_max"] = mn
        elif mx is not None and mn is None:
            luz["duracion_min"] = mx
        elif mn is not None and mx is not None and mn > mx:
            luz["duracion_min"], luz["duracion_max"] = mx, mn
        vmin, vmax = luz["veces_min"], luz["veces_max"]
        if vmin is not None and vmax is not None and vmin > vmax:
            luz["veces_min"], luz["veces_max"] = vmax, vmin
        luces.append(luz)
    perfil["luces"] = luces
    return perfil


def perfil_vacio(nombre: str) -> dict[str, Any]:
    """Perfil nuevo con una franja de tarde-noche por defecto."""
    return {
        "nombre": nombre,
        "franjas": [
            {
                "nombre": "Tarde-noche",
                "inicio_tipo": "puesta_sol",
                "inicio_desfase_min": 15,
                "inicio_variacion_min": 15,
                "fin_hora": "23:30",
                "fin_variacion_min": 20,
            }
        ],
    }
