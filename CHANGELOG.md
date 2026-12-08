# Cambios

Formato: cada versión empieza con `## X.Y.Z`. Al subir a `main` una versión nueva en
`manifest.json`, el flujo de publicación crea la etiqueta `vX.Y.Z` y la versión de GitHub
con las notas de su apartado.

## 0.3.2

- Panel adaptado al móvil: nada sobresale del ancho de la pantalla, tarjetas y campos en una
  columna, botones de perfil debajo del nombre y barra superior compacta.
- La entrada de la barra lateral pasa a llamarse **Presencia**.

## 0.3.1

- Botón **Borrar registro** en el panel (pide confirmación con un segundo clic).

## 0.3.0

- **Modo simulación**: decide y apunta en el registro lo que haría, sin encender ni apagar
  ninguna luz. Se cambia en el panel (selector *Modo* en Estado), en la tarjeta se ve un aviso
  naranja y también hay una entidad `switch.simulador_presencia_simulacion`.
- El estado del sensor pasa a ser `activo` cuando enciende luces de verdad y `simulando` cuando
  está en franja en modo simulación.
- En modo simulación, «Luces encendidas» pasa a «Luces simuladas» y el registro marca cada
  entrada simulada.
- El registro guarda hasta 300 entradas para poder revisar un par de días.

## 0.2.0

- El panel y la tarjeta usan el tema activo de Home Assistant (sin selector de tema ni fuentes propias).
- Botón **Recargar** en el panel: vuelve a leer la configuración guardada sin reiniciar.
- Franjas con **Apagar al terminar la franja** desactivable: la franja solo limita cuándo se
  encienden las luces y estas pueden seguir encendidas después (cenas largas).
- Luces con **mínimo de veces por noche**: se les da prioridad hasta cumplirlo.
- **Apagar sus luces al desactivar el perfil** pasa a ser una opción de cada perfil.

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
