# Cambios

Formato: cada versión empieza con `## X.Y.Z`. Al subir a `main` una versión nueva en
`manifest.json`, el flujo de publicación crea la etiqueta `vX.Y.Z` y la versión de GitHub
con las notas de su apartado.

## 0.1.1

- Icono propio de la integración (carpeta `brand/`, visible desde Home Assistant 2026.3).
- El panel usa el mismo pictograma en su barra superior.

## 0.1.0

Primera versión.

- Perfiles ilimitados, cada uno con sus franjas horarias, su ritmo y sus luces.
- Franjas con inicio a hora fija o a la puesta de sol (con desfase), variación aleatoria
  del inicio y del fin, días de la semana y franjas que cruzan la medianoche.
- Luces con frecuencia (peso), duración propia para encendidos largos, brillo, encendidos
  máximos por noche y franjas concretas.
- Nunca toca luces encendidas por personas; si alguien apaga una luz del simulador, la suelta.
- Continúa tras reinicios: guarda luces encendidas, sorteos y próximo intento.
- Entidades `select.simulador_presencia_perfil` y `sensor.simulador_presencia_estado`.
- Acciones `simulador_presencia.activar` y `simulador_presencia.detener`.
- Panel lateral para configurarlo todo y tarjeta de Lovelace que se carga sola.
- Textos en español e inglés.
