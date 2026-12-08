# Simulador de presencia — notas para asistentes

Integración personalizada de Home Assistant (dominio `simulador_presencia`), instalable con HACS.

## Normas

- Todo el código, los nombres y los comentarios van en español. No se reutiliza código de
  otros proyectos; Lights Simulator es solo inspiración (ver README).
- Nada de secretos, nombres de usuario, dominios personales ni rutas de NAS en el repositorio.
  Las IP de ejemplo son genéricas (192.168.1.x).
- Respetar las licencias (MIT).
- La interfaz (panel y tarjeta) NO sigue el lenguaje visual común de las otras apps: usa el tema
  activo de Home Assistant (variables CSS de HA, sin fuentes ni temas propios). Mantiene las
  ayudas en globo junto a una «i».
- Sin dependencias externas en el frontend (JS vanilla, sin CDN).

## Estructura

- `logica.py`: cálculos puros (ventanas, sorteos, elección ponderada, duraciones). Probados en `tests/test_logica.py`.
- `motor.py`: estado, persistencia (`Store`), temporizadores y llamadas a servicios.
- `modelo.py`: esquemas voluptuous y normalización de perfiles.
- `websocket.py`: API del panel y la tarjeta (`simulador_presencia/*`).
- `select.py`, `sensor.py`: las entidades, con entity_id fijo.
- `frontend/panel.js`, `frontend/tarjeta.js`: la interfaz.

## Versiones

Para publicar una versión:

1. Sube `version` en `manifest.json` y `VERSION` en `const.py` (deben coincidir).
2. Añade el apartado `## X.Y.Z` en `CHANGELOG.md`.

Al hacer push a `main`, `.github/workflows/publicar.yml` crea la etiqueta y la versión.

## Pruebas

```bash
pip install -r requirements_test.txt
ruff check . && ruff format --check . && pytest -q
```
