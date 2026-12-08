"""Configuración común de las pruebas."""

from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def auto_enable_custom_integrations(enable_custom_integrations):
    """Permite cargar custom_components en las pruebas."""
    return


@pytest.fixture(autouse=True)
def sin_frontend(hass):
    """El panel y la tarjeta necesitan el frontend real; aquí se omiten."""
    hass.config.components.update({"frontend", "panel_custom"})
    with patch("custom_components.simulador_presencia._registrar_frontend", return_value=None):
        yield
