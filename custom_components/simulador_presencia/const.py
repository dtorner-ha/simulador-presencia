"""Constantes del Simulador de presencia."""

from __future__ import annotations

from typing import Final

DOMINIO: Final = "simulador_presencia"
NOMBRE: Final = "Simulador de presencia"
VERSION: Final = "0.3.0"

# Panel lateral y ficheros estáticos
PANEL_RUTA: Final = "simulador-presencia"
PANEL_TITULO: Final = "Simulador de presencia"
PANEL_ICONO: Final = "mdi:home-lightbulb-outline"
PANEL_ELEMENTO: Final = "simulador-presencia-panel"
TARJETA_ELEMENTO: Final = "simulador-presencia-card"
URL_ESTATICOS: Final = "/simulador_presencia_estaticos"

# Almacenamiento
ALMACEN_CLAVE: Final = DOMINIO
ALMACEN_VERSION: Final = 1

# Señal del dispatcher que avisa de cualquier cambio (estado o configuración)
SENAL_CAMBIO: Final = f"{DOMINIO}_cambio"

# Opciones de la entrada de configuración
OPC_BARRA_LATERAL: Final = "barra_lateral"
OPC_SOLO_ADMIN: Final = "solo_administradores"
OPCIONES_POR_DEFECTO: Final = {
    OPC_BARRA_LATERAL: True,
    OPC_SOLO_ADMIN: True,
}

# Tipos de inicio de franja
INICIO_FIJO: Final = "fijo"
INICIO_PUESTA_SOL: Final = "puesta_sol"
TIPOS_INICIO: Final = (INICIO_FIJO, INICIO_PUESTA_SOL)

# Estados del simulador
ESTADO_INACTIVO: Final = "inactivo"
ESTADO_ESPERANDO: Final = "esperando"
ESTADO_ACTIVO: Final = "activo"  # en franja, encendiendo luces de verdad
ESTADO_SIMULANDO: Final = "simulando"  # en franja, en modo simulación (sin tocar luces)
ESTADOS: Final = (ESTADO_INACTIVO, ESTADO_ESPERANDO, ESTADO_ACTIVO, ESTADO_SIMULANDO)

# Opción del selector que equivale a "sin perfil"
OPCION_APAGADO: Final = "Apagado"

# Dominios de entidades que se pueden simular
DOMINIOS_LUCES: Final = ("light", "switch")

# Comportamiento del motor
INTERVALO_COMPROBACION_S: Final = 30
DURACION_MINIMA_MIN: Final = 3  # un encendido más corto no merece la pena
MARGEN_FIN_MIN: Final = (1, 5)  # cada luz se apaga entre 1 y 5 min antes del fin
REGISTRO_MAX: Final = 300
PRUEBA_LUZ_S: Final = 10
