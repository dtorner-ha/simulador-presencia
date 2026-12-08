<img src="recursos/icono.svg" alt="" width="96" align="right">

# Simulador de presencia

Integración para Home Assistant que enciende y apaga luces como si hubiera alguien en casa.
Se configura entera desde la interfaz, con **perfiles** que puedes cambiar desde tus
automatizaciones de modos de casa (Vacaciones, Navidad…).

- **Perfiles ilimitados.** Cada uno tiene sus franjas horarias, su ritmo y sus luces.
- **Franjas realistas.** Pueden empezar a una hora fija o con la puesta de sol (con desfase).
  El inicio y el fin varían al azar cada día y las franjas pueden cruzar la medianoche
  (23:00 → 06:00). Además, cada franja se puede limitar a ciertos días de la semana.
- **Encendidos largos cuando hacen falta.** Cada luz puede tener su propia duración. Por
  ejemplo, en un perfil «Navidad» el salón puede quedarse encendido 3 o 4 horas, como en una
  cena de Nochebuena, mientras el resto de luces sigue el ritmo normal.
- **Respeta a las personas.** Nunca toca una luz que esté encendida. Si alguien apaga a mano
  una luz que había encendido el simulador, deja de controlarla.
- **Apagados escalonados.** Cada luz se apaga entre 1 y 5 minutos antes del fin de la franja,
  para que no se apaguen todas a la vez. Si lo prefieres, una franja puede limitar solo cuándo
  se encienden las luces y dejar que sigan encendidas después.
- **Modo simulación.** Decide y apunta en el registro lo que haría sin tocar ninguna luz, para
  dejarlo un par de días y revisar cómo se comporta.
- **Sobrevive a los reinicios.** Guarda qué luces encendió y hasta cuándo, y continúa donde lo
  dejó.
- **Panel lateral propio** para configurarlo todo y una **tarjeta de Lovelace** que se instala
  sola. Los dos usan el tema activo de Home Assistant.

## Instalación

### Con HACS

1. En HACS, abre el menú ⋮ → *Repositorios personalizados*.
2. Añade `https://github.com/dtorner-ha/simulador-presencia` con la categoría *Integración*.
3. Instala **Simulador de presencia** y reinicia Home Assistant.
4. Ve a *Ajustes → Dispositivos y servicios → Añadir integración* y busca
   **Simulador de presencia**.

### A mano

Copia la carpeta `custom_components/simulador_presencia` dentro de la carpeta
`custom_components` de tu configuración y reinicia Home Assistant.

## Configuración

Todo se hace desde el panel **Simulador de presencia** de la barra lateral.

### Perfil

| Campo | Qué es |
| --- | --- |
| Nombre | Aparece como opción del selector `select.simulador_presencia_perfil`. |
| Icono | Icono MDI del perfil (`mdi:bag-suitcase`, `mdi:pine-tree`…). |
| Apagar sus luces al desactivar el perfil | Apaga las luces que encendió el simulador al cambiar de perfil o detenerlo. Las encendidas por personas no se tocan nunca. |

### Franjas

| Campo | Qué es |
| --- | --- |
| Inicio | *Hora fija* o *Puesta de sol* más un desfase en minutos (negativo = antes). |
| Variación del inicio | El inicio se mueve al azar ± estos minutos cada día. |
| Hora de fin | Si es anterior al inicio y antes de mediodía, la franja acaba al día siguiente. |
| Variación del fin | El fin se mueve al azar ± estos minutos. Se sortea una vez al día. |
| Días | Días de la semana en los que se usa la franja. |
| Apagar al terminar la franja | Activado: ninguna luz pasa del fin. Desactivado: la franja solo limita cuándo se encienden y cada luz dura lo que tenga configurado. |

### Ritmo

| Campo | Qué es |
| --- | --- |
| Tiempo encendida | Entre cuántos minutos se queda encendida cada luz (salvo que tenga duración propia). |
| Pausa entre encendidos | Minutos entre un encendido y el siguiente. |
| Luces a la vez | Máximo de luces del simulador encendidas al mismo tiempo. |

### Luces

| Campo | Qué es |
| --- | --- |
| Entidad | Una luz (`light.*`) o un enchufe (`switch.*`). |
| Frecuencia | De 0 (nunca) a 5 (muy a menudo). Es el peso para elegir al azar. |
| En las franjas | Franjas en las que participa. Si no marcas ninguna, participa en todas. |
| Duración propia | Minutos mínimo y máximo para esta luz. Útil para encendidos largos. |
| Brillo | Porcentaje de brillo al encender (solo luces). |
| Veces por noche | Mínimo que se intenta cumplir (esas luces tienen prioridad) y máximo de encendidos en una misma noche. |

El botón **Probar** enciende la luz 10 segundos para identificarla. El botón **Recargar** de la
barra superior vuelve a leer la configuración guardada sin reiniciar Home Assistant.

### Opciones

En *Ajustes → Dispositivos y servicios → Simulador de presencia → Configurar*:

- **Mostrar en la barra lateral.** Si lo desactivas, el panel sigue disponible en
  `/simulador-presencia`.
- **Panel solo para administradores.**

## Modo simulación

En el panel, dentro de **Estado**, el selector **Modo** cambia entre *Real* y *Simulación*
(también con `switch.simulador_presencia_simulacion`). En simulación:

- Se elige qué luz encender y hasta cuándo exactamente igual, respetando las luces que estén
  encendidas de verdad, pero no se llama a ningún servicio.
- El panel muestra un aviso naranja, la lista pasa a **Luces simuladas** y cada entrada del
  registro lleva la etiqueta *Simulada*.
- Al pasar de *Real* a *Simulación* se apagan las luces que el simulador había encendido.

## Entidades

| Entidad | Uso |
| --- | --- |
| `select.simulador_presencia_perfil` | `Apagado` o el nombre de un perfil. Cambiarlo activa ese perfil. |
| `sensor.simulador_presencia_estado` | `inactivo`, `esperando` (perfil activo fuera de franja), `activo` (en franja, encendiendo luces) o `simulando` (en franja, en modo simulación). Sus atributos incluyen el perfil, el modo, la franja actual, la próxima franja y las luces con su hora de apagado. |
| `switch.simulador_presencia_simulacion` | Modo simulación: el simulador funciona y lo registra todo, pero no enciende ni apaga ninguna luz. |

## Acciones

```yaml
action: simulador_presencia.activar
data:
  perfil: Vacaciones
```

```yaml
action: simulador_presencia.detener
```

## Ejemplo: perfil según el modo de la casa

```yaml
alias: Simulación según el modo de la casa
triggers:
  - trigger: state
    entity_id: input_select.modo_casa
actions:
  - action: select.select_option
    target:
      entity_id: select.simulador_presencia_perfil
    data:
      option: >-
        {{ trigger.to_state.state
           if trigger.to_state.state in state_attr('select.simulador_presencia_perfil', 'options')
           else 'Apagado' }}
```

## Tarjeta

La tarjeta se carga sola. Para añadirla a un panel:

```yaml
type: custom:simulador-presencia-card
titulo: Simulador        # opcional
mostrar_luces: true      # opcional
```

Muestra el estado y la hora de fin de la franja, permite cambiar de perfil con un toque y lista
las luces encendidas.

## Desarrollo

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements_test.txt
ruff check . && ruff format --check .
pytest -q
```

Para publicar una versión, sube `version` en `manifest.json` y añade su apartado en
`CHANGELOG.md`. Al llegar a `main`, el flujo *Publicar* crea la etiqueta y la versión.

## Créditos y licencia

La idea de partida viene de [Lights Simulator](https://github.com/akoonet-homeassistant/lights_simulator)
(MIT). Esta integración está escrita desde cero, sin reutilizar su código.

Licencia MIT.
