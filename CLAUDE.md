# Simulador de presencia — notas para asistentes

Integración personalizada de Home Assistant (dominio `simulador_presencia`), instalable con HACS.

## Normas

- Todo el código, los nombres y los comentarios van en español. No se reutiliza código de
  otros proyectos; Lights Simulator es solo inspiración (ver README).
- Nada de secretos, nombres de usuario, dominios personales ni rutas de NAS en el repositorio.
  Las IP de ejemplo son genéricas (192.168.1.x).
- Respetar las licencias: MIT para el código y OFL 1.1 para las fuentes IBM Plex (no quitar `OFL.txt`).
- La interfaz (panel y tarjeta) sigue el lenguaje visual común:
  - Temas: automático, claro, oscuro y OLED.
  - Tipografía: IBM Plex servida localmente.
  - Radios: 8 px en controles y 12 px en tarjetas; controles de 34 px de alto.
  - Ayudas en globos con una «i» que se pone verde al enfocar el campo.
  - Sin puntos verdes de estado: rojo solo para errores y ámbar para lo que falta configurar.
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
