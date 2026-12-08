"""Pruebas de los cálculos puros."""

from datetime import date, datetime, timedelta
import random
from zoneinfo import ZoneInfo

import pytest
import voluptuous as vol

from custom_components.simulador_presencia import logica
from custom_components.simulador_presencia.modelo import normalizar_perfil

ZONA = ZoneInfo("Europe/Madrid")
LUNES = date(2026, 12, 7)


def _puesta(fecha: date) -> datetime:
    return datetime.combine(fecha, datetime.min.time(), ZONA).replace(hour=17, minute=30)


def _sin_puesta(_fecha: date) -> None:
    return None


def _franja(**extra):
    base = {"id": "f1", "inicio_tipo": "fijo", "inicio_hora": "20:00", "fin_hora": "23:00"}
    base.update(extra)
    return base


def test_franja_fija_mismo_dia():
    inicio, fin = logica.ventana_base(_franja(), LUNES, _puesta, ZONA)
    assert (inicio.hour, fin.hour, fin.date()) == (20, 23, LUNES)


def test_franja_que_cruza_medianoche():
    inicio, fin = logica.ventana_base(
        _franja(inicio_hora="23:00", fin_hora="06:00"), LUNES, _puesta, ZONA
    )
    assert inicio.date() == LUNES
    assert fin == datetime(2026, 12, 8, 6, 0, tzinfo=ZONA)


def test_fin_antes_de_inicio_por_la_tarde_deja_franja_vacia():
    # Puesta de sol a las 17:30 + 4 h = 21:30, fin a las 21:00 -> vacía
    franja = _franja(inicio_tipo="puesta_sol", inicio_desfase_min=240, fin_hora="21:00")
    assert logica.ventana_base(franja, LUNES, _puesta, ZONA) is None


def test_inicio_con_puesta_de_sol_y_desfase():
    franja = _franja(inicio_tipo="puesta_sol", inicio_desfase_min=-15)
    inicio, _ = logica.ventana_base(franja, LUNES, _puesta, ZONA)
    assert (inicio.hour, inicio.minute) == (17, 15)


def test_sin_puesta_de_sol_usa_la_hora_fija():
    franja = _franja(inicio_tipo="puesta_sol", inicio_hora="19:00")
    inicio, _ = logica.ventana_base(franja, LUNES, _sin_puesta, ZONA)
    assert inicio.hour == 19


def test_dias_de_la_semana():
    franja = _franja(dias=[5, 6])
    assert logica.ventana_base(franja, LUNES, _puesta, ZONA) is None
    assert logica.ventana_base(franja, LUNES + timedelta(days=5), _puesta, ZONA)


def test_variacion_dentro_de_limites():
    franja = _franja(inicio_variacion_min=10, fin_variacion_min=20)
    rng = random.Random(1)
    for _ in range(200):
        v = logica.sortear_ventana("p", franja, LUNES, _puesta, ZONA, rng)
        assert timedelta(minutes=-10) <= v.inicio - datetime(2026, 12, 7, 20, tzinfo=ZONA)
        assert v.inicio - datetime(2026, 12, 7, 20, tzinfo=ZONA) <= timedelta(minutes=10)
        assert abs(v.fin - datetime(2026, 12, 7, 23, tzinfo=ZONA)) <= timedelta(minutes=20)


def test_sorteo_se_guarda_y_no_cambia():
    perfil = {"id": "p", "franjas": [_franja(inicio_variacion_min=30)]}
    sorteos: dict = {}
    a = logica.ventanas_perfil(perfil, [LUNES], sorteos, _puesta, ZONA, random.Random(1))
    b = logica.ventanas_perfil(perfil, [LUNES], sorteos, _puesta, ZONA, random.Random(99))
    assert a == b
    assert "p|f1|2026-12-07" in sorteos


def test_limpiar_sorteos():
    sorteos = {"p|f|2026-12-01": None, "p|f|2026-12-07": None}
    logica.limpiar_sorteos(sorteos, LUNES)
    assert list(sorteos) == ["p|f|2026-12-07"]


def test_luces_segun_franja():
    perfil = {
        "luces": [
            {"entidad": "light.a", "peso": 3, "franjas": []},
            {"entidad": "light.b", "peso": 3, "franjas": ["f2"]},
            {"entidad": "light.c", "peso": 0, "franjas": []},
        ]
    }
    v = logica.Ventana(
        "f1", "k", datetime(2026, 12, 7, 20, tzinfo=ZONA), datetime(2026, 12, 7, 23, tzinfo=ZONA)
    )
    assert list(logica.luces_de_ventanas(perfil, [v])) == ["light.a"]


def test_apagado_limitado_al_fin_de_franja():
    ritmo = {"encendido_min": 60, "encendido_max": 60}
    ahora = datetime(2026, 12, 7, 22, 30, tzinfo=ZONA)
    fin = datetime(2026, 12, 7, 23, 0, tzinfo=ZONA)
    for semilla in range(50):
        hasta = logica.calcular_apagado({}, ritmo, ahora, fin, random.Random(semilla))
        assert fin - timedelta(minutes=5) <= hasta <= fin - timedelta(minutes=1)


def test_duracion_larga_de_la_luz_manda_sobre_el_ritmo():
    ritmo = {"encendido_min": 5, "encendido_max": 10}
    luz = {"duracion_min": 180, "duracion_max": 240}
    ahora = datetime(2026, 12, 24, 20, 0, tzinfo=ZONA)
    fin = datetime(2026, 12, 25, 2, 0, tzinfo=ZONA)
    hasta = logica.calcular_apagado(luz, ritmo, ahora, fin, random.Random(3))
    assert timedelta(hours=3) <= hasta - ahora <= timedelta(hours=4)


def test_sin_tiempo_suficiente_no_enciende():
    ritmo = {"encendido_min": 20, "encendido_max": 30}
    ahora = datetime(2026, 12, 7, 22, 58, tzinfo=ZONA)
    fin = datetime(2026, 12, 7, 23, 0, tzinfo=ZONA)
    assert logica.calcular_apagado({}, ritmo, ahora, fin, random.Random(1)) is None


def test_eleccion_ponderada():
    rng = random.Random(5)
    luces = [{"entidad": "a", "peso": 5}, {"entidad": "b", "peso": 1}, {"entidad": "c", "peso": 0}]
    cuenta = {"a": 0, "b": 0, "c": 0}
    for _ in range(3000):
        cuenta[logica.elegir_luz(luces, rng)["entidad"]] += 1
    assert cuenta["c"] == 0
    assert 4 < cuenta["a"] / cuenta["b"] < 6.5


def test_normalizar_perfil():
    perfil = normalizar_perfil(
        {
            "nombre": "Navidad ñ",
            "franjas": [{"id": "x", "inicio_hora": "19:00:00"}],
            "ritmo": {"encendido_min": 50, "encendido_max": 10},
            "luces": [
                {"entidad": "light.salon", "franjas": ["x", "noexiste"], "duracion_min": 200},
                {"entidad": "light.salon"},
            ],
        },
        {"navidad_n"},
    )
    assert perfil["id"] == "navidad_n_2"
    assert perfil["franjas"][0]["inicio_hora"] == "19:00"
    assert (perfil["ritmo"]["encendido_min"], perfil["ritmo"]["encendido_max"]) == (10, 50)
    assert len(perfil["luces"]) == 1
    assert perfil["luces"][0]["franjas"] == ["x"]
    assert perfil["luces"][0]["duracion_max"] == 200


def test_entidad_no_admitida():
    with pytest.raises(vol.Invalid):
        normalizar_perfil({"nombre": "X", "luces": [{"entidad": "sensor.algo"}]}, set())


def test_version_coincide_con_manifest():
    import json
    from pathlib import Path

    from custom_components.simulador_presencia.const import VERSION

    manifest = Path(__file__).parents[1] / "custom_components/simulador_presencia/manifest.json"
    assert json.loads(manifest.read_text())["version"] == VERSION


def test_franja_que_no_obliga_a_apagar():
    perfil = {"luces": [{"entidad": "light.a", "peso": 3, "franjas": []}]}
    inicio = datetime(2026, 12, 24, 17, 30, tzinfo=ZONA)
    fin = datetime(2026, 12, 24, 20, 0, tzinfo=ZONA)
    estricta = logica.Ventana("f", "k", inicio, fin)
    libre = logica.Ventana("f", "k", inicio, fin, apagar_al_fin=False)
    assert logica.luces_de_ventanas(perfil, [estricta])["light.a"][1] == fin
    assert logica.luces_de_ventanas(perfil, [libre])["light.a"][1] is None
    luz = {"duracion_min": 405, "duracion_max": 465}
    hasta = logica.calcular_apagado(luz, {}, inicio, None, random.Random(2))
    assert timedelta(minutes=405) <= hasta - inicio <= timedelta(minutes=465)


def test_veces_minimas_tienen_prioridad():
    luces = [
        {"entidad": "light.a", "peso": 5},
        {"entidad": "light.b", "peso": 1, "veces_min": 2},
    ]
    rng = random.Random(3)
    for _ in range(50):
        assert logica.elegir_luz(luces, rng, {"light.b": 1})["entidad"] == "light.b"
    assert logica.elegir_luz(luces, rng, {"light.b": 2}) is not None
