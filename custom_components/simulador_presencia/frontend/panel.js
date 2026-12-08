/* Simulador de presencia: panel lateral de Home Assistant.
 * Componente web sin dependencias externas. Las fuentes IBM Plex se sirven
 * desde la propia integración (licencia OFL en fuentes/OFL.txt).
 */

const DOMINIO = "simulador_presencia";
const BASE = new URL(".", import.meta.url).pathname;
const TEMA_CLAVE = "simulador_presencia_tema";

/* ------------------------------------------------------------------ textos */

const TEXTOS = {
  es: {
    titulo: "Simulador de presencia",
    tema: "Tema", tema_auto: "Automático", tema_claro: "Claro", tema_oscuro: "Oscuro", tema_oled: "OLED",
    estado: "Estado", inactivo: "Inactivo", esperando: "Esperando franja", simulando: "Simulando",
    perfil_activo: "Perfil activo", ninguno: "Ninguno", apagado: "Apagado",
    franja_actual: "Franja actual", hasta: "hasta", proxima_franja: "Próxima franja",
    luces_encendidas: "Luces encendidas por el simulador", sin_luces: "Ninguna en este momento.",
    proximo_intento: "Próximo intento",
    perfiles: "Perfiles", nuevo_perfil: "Nuevo perfil", editar: "Editar", duplicar: "Duplicar",
    borrar: "Borrar", confirmar_borrar: "Confirmar borrado", activar: "Activar", activo: "Activo",
    sin_perfiles: "Aún no hay perfiles. Crea uno para empezar.",
    resumen: (f, l) => `${f} ${f === 1 ? "franja" : "franjas"} · ${l} ${l === 1 ? "luz" : "luces"}`,
    registro: "Registro", registro_vacio: "Sin actividad todavía.",
    volver: "Volver", guardar: "Guardar", cancelar: "Cancelar", guardado: "Perfil guardado",
    general: "General", nombre: "Nombre", icono: "Icono",
    ayuda_nombre: "Es la opción que aparecerá en el selector del perfil. Úsalo en tus automatizaciones de modos de casa.",
    ayuda_icono: "Un icono MDI, por ejemplo mdi:bag-suitcase o mdi:pine-tree.",
    franjas: "Franjas", nueva_franja: "Añadir franja", sin_franjas: "Añade al menos una franja horaria.",
    franja: "Franja", inicio: "Inicio", fijo: "Hora fija", puesta_sol: "Puesta de sol",
    hora_inicio: "Hora de inicio", desfase: "Desfase", min: "min",
    ayuda_desfase: "Minutos respecto a la puesta de sol. Negativo = antes, positivo = después.",
    variacion_inicio: "Variación del inicio",
    ayuda_var_inicio: "Cada día el inicio se mueve al azar hasta estos minutos antes o después.",
    fin: "Fin", hora_fin: "Hora de fin", variacion_fin: "Variación del fin",
    ayuda_fin: "Si el fin es anterior al inicio y antes de mediodía, la franja termina al día siguiente (p. ej. 23:00 → 06:00).",
    ayuda_var_fin: "Se sortea una vez por día. Cada luz se apaga entre 1 y 5 min antes del fin para que no se apaguen todas a la vez.",
    dias: "Días", dias_cortos: ["L", "M", "X", "J", "V", "S", "D"],
    ritmo: "Ritmo", encendido: "Tiempo encendida", pausa: "Pausa entre encendidos",
    desde: "mín.", hasta_max: "máx.", simultaneas: "Luces a la vez",
    ayuda_encendido: "Minutos que se queda encendida cada luz, salvo que la luz tenga su propia duración.",
    ayuda_pausa: "Minutos de espera entre un encendido y el siguiente.",
    ayuda_simultaneas: "Máximo de luces que el simulador mantiene encendidas al mismo tiempo.",
    luces: "Luces", nueva_luz: "Añadir luz", sin_luces_perfil: "Añade las luces que se van a simular.",
    entidad: "Entidad", peso: "Frecuencia", todas: "Todas",
    ayuda_entidad: "Luces (light) o enchufes (switch). Escribe para buscar.",
    ayuda_peso: "0 = nunca, 5 = muy a menudo. Las luces con más frecuencia se eligen más veces.",
    franjas_luz: "En las franjas", ayuda_franjas_luz: "Sin marcar ninguna, la luz participa en todas las franjas del perfil.",
    duracion: "Duración propia", opcional: "Opcional",
    ayuda_duracion: "Minutos. Para encendidos largos, p. ej. la cena de Nochebuena: 180–240.",
    brillo: "Brillo", ayuda_brillo: "Porcentaje de brillo al encender (solo luces).",
    veces: "Veces por noche", ayuda_veces: "Encendidos máximos de esta luz en una misma noche.",
    probar: "Probar", quitar: "Quitar",
    faltan_luces: "Falta configurar luces", faltan_franjas: "Falta configurar franjas",
    error: "Error",
    prog: { encendido: "Encendida", apagado: "Apagada", perfil: "Perfil", manual: "Manual", error: "Error" },
  },
  en: {
    titulo: "Presence simulator",
    tema: "Theme", tema_auto: "Automatic", tema_claro: "Light", tema_oscuro: "Dark", tema_oled: "OLED",
    estado: "Status", inactivo: "Inactive", esperando: "Waiting for window", simulando: "Simulating",
    perfil_activo: "Active profile", ninguno: "None", apagado: "Off",
    franja_actual: "Current window", hasta: "until", proxima_franja: "Next window",
    luces_encendidas: "Lights turned on by the simulator", sin_luces: "None right now.",
    proximo_intento: "Next attempt",
    perfiles: "Profiles", nuevo_perfil: "New profile", editar: "Edit", duplicar: "Duplicate",
    borrar: "Delete", confirmar_borrar: "Confirm delete", activar: "Activate", activo: "Active",
    sin_perfiles: "No profiles yet. Create one to start.",
    resumen: (f, l) => `${f} ${f === 1 ? "window" : "windows"} · ${l} ${l === 1 ? "light" : "lights"}`,
    registro: "Log", registro_vacio: "No activity yet.",
    volver: "Back", guardar: "Save", cancelar: "Cancel", guardado: "Profile saved",
    general: "General", nombre: "Name", icono: "Icon",
    ayuda_nombre: "This is the option shown in the profile select. Use it in your house-mode automations.",
    ayuda_icono: "An MDI icon, for example mdi:bag-suitcase or mdi:pine-tree.",
    franjas: "Time windows", nueva_franja: "Add window", sin_franjas: "Add at least one time window.",
    franja: "Window", inicio: "Start", fijo: "Fixed time", puesta_sol: "Sunset",
    hora_inicio: "Start time", desfase: "Offset", min: "min",
    ayuda_desfase: "Minutes relative to sunset. Negative = before, positive = after.",
    variacion_inicio: "Start variation",
    ayuda_var_inicio: "Every day the start moves randomly up to these minutes earlier or later.",
    fin: "End", hora_fin: "End time", variacion_fin: "End variation",
    ayuda_fin: "If the end is earlier than the start and before noon, the window ends the next day (e.g. 23:00 → 06:00).",
    ayuda_var_fin: "Drawn once per day. Each light turns off 1–5 min before the end so they don't all go off at once.",
    dias: "Days", dias_cortos: ["M", "T", "W", "T", "F", "S", "S"],
    ritmo: "Rhythm", encendido: "Time on", pausa: "Pause between switch-ons",
    desde: "min.", hasta_max: "max.", simultaneas: "Lights at once",
    ayuda_encendido: "Minutes each light stays on, unless the light has its own duration.",
    ayuda_pausa: "Minutes to wait between one switch-on and the next.",
    ayuda_simultaneas: "Maximum lights the simulator keeps on at the same time.",
    luces: "Lights", nueva_luz: "Add light", sin_luces_perfil: "Add the lights to simulate.",
    entidad: "Entity", peso: "Frequency", todas: "All",
    ayuda_entidad: "Lights (light) or plugs (switch). Type to search.",
    ayuda_peso: "0 = never, 5 = very often. Lights with higher frequency are picked more often.",
    franjas_luz: "In windows", ayuda_franjas_luz: "With none selected, the light takes part in every window of the profile.",
    duracion: "Own duration", opcional: "Optional",
    ayuda_duracion: "Minutes. For long switch-ons, e.g. Christmas Eve dinner: 180–240.",
    brillo: "Brightness", ayuda_brillo: "Brightness percentage when turning on (lights only).",
    veces: "Times per night", ayuda_veces: "Maximum switch-ons of this light in one night.",
    probar: "Test", quitar: "Remove",
    faltan_luces: "Lights missing", faltan_franjas: "Windows missing",
    error: "Error",
    prog: { encendido: "On", apagado: "Off", perfil: "Profile", manual: "Manual", error: "Error" },
  },
};

/* ------------------------------------------------------------- utilidades */

const esc = (v) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

const nuevoId = () => Math.random().toString(16).slice(2, 10);

const copia = (o) => JSON.parse(JSON.stringify(o));

function cargarFuentes() {
  if (document.getElementById("simulador-presencia-fuentes")) return;
  const estilo = document.createElement("style");
  estilo.id = "simulador-presencia-fuentes";
  const cara = (familia, peso, fichero) => `@font-face{font-family:"${familia}";font-style:normal;font-weight:${peso};font-display:swap;src:url("${BASE}fuentes/${fichero}") format("woff2");}`;
  estilo.textContent = [
    cara("IBM Plex Sans", 400, "ibm-plex-sans-latin-400-normal.woff2"),
    cara("IBM Plex Sans", 500, "ibm-plex-sans-latin-500-normal.woff2"),
    cara("IBM Plex Sans", 600, "ibm-plex-sans-latin-600-normal.woff2"),
    cara("IBM Plex Mono", 400, "ibm-plex-mono-latin-400-normal.woff2"),
  ].join("");
  document.head.appendChild(estilo);
}

const FRANJA_NUEVA = () => ({
  id: nuevoId(), nombre: "", inicio_tipo: "puesta_sol", inicio_hora: "20:00",
  inicio_desfase_min: 0, inicio_variacion_min: 10, fin_hora: "23:30",
  fin_variacion_min: 15, dias: [0, 1, 2, 3, 4, 5, 6],
});
const LUZ_NUEVA = () => ({
  entidad: "", peso: 3, franjas: [], duracion_min: null, duracion_max: null, brillo: null, veces_max: null,
});
const PERFIL_NUEVO = (nombre) => ({
  nombre, icono: "mdi:home-lightbulb-outline", franjas: [FRANJA_NUEVA()],
  ritmo: { encendido_min: 5, encendido_max: 40, pausa_min: 2, pausa_max: 15, simultaneas_max: 2 },
  luces: [],
});

/* ------------------------------------------------------------------ estilo */

const CSS = `
:host{
  --bg0:#0b0f14;--bg1:#111820;--bg2:#18222e;--bg3:#1e2d3d;--border:#243040;--border-hi:#2e3f55;
  --text0:#e8edf2;--text1:#8fa3b8;--text2:#526070;
  --green:#00d26a;--green-dim:#00a854;--red:#ff4757;--amber:#ffa502;--blue:#3d8bff;--on-green:#06130c;
  display:block;min-height:100vh;background:var(--bg0);color:var(--text0);
  font-family:"IBM Plex Sans",system-ui,sans-serif;font-size:15px;line-height:1.5;
  font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased;
}
:host([tema="claro"]){
  --bg0:#f3f5f8;--bg1:#ffffff;--bg2:#eef1f5;--bg3:#e2e7ee;--border:#d6dde6;--border-hi:#bfc9d5;
  --text0:#111820;--text1:#46576a;--text2:#66768a;--green:#00a854;--green-dim:#008a45;--on-green:#ffffff;
}
:host([tema="oled"]){--bg0:#000;--bg1:#000;--bg2:#0b0f14;--bg3:#111820;}
*{box-sizing:border-box}
.mono{font-family:"IBM Plex Mono",ui-monospace,monospace}
.barra{position:sticky;top:0;z-index:5;display:flex;align-items:center;gap:12px;height:56px;padding:0 16px;
  background:var(--bg1);border-bottom:1px solid var(--border)}
.barra h1{font-size:17px;font-weight:600;margin:0;flex:1;display:flex;align-items:center;gap:10px}
.marca{width:30px;height:30px;border-radius:8px;border:1px solid var(--border-hi);display:grid;place-items:center;color:var(--green)}
.marca svg{width:18px;height:18px}
ha-menu-button{color:var(--text1)}
.contenido{max-width:1100px;margin:0 auto;padding:20px 16px 48px;display:grid;gap:16px}
.rejilla{display:grid;gap:16px;grid-template-columns:repeat(auto-fit,minmax(320px,1fr))}
.tarjeta{background:var(--bg1);border:1px solid var(--border);border-radius:12px;padding:16px}
.tarjeta>h2{font-size:16px;font-weight:600;margin:0 0 12px;display:flex;align-items:center;gap:8px}
.tarjeta>h2 .der{margin-left:auto;display:flex;gap:8px}
.rotulo{font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:.04em;color:var(--text1)}
.pista{font-size:13px;color:var(--text2)}
.cifra{font-size:26px;font-weight:600;line-height:1.2}
.dato{display:grid;gap:2px;margin-bottom:12px}
.fila{display:flex;align-items:center;gap:8px;flex-wrap:wrap}
button{font:inherit;font-size:14px;font-weight:500;height:34px;padding:0 14px;border-radius:8px;cursor:pointer;
  border:1px solid var(--border-hi);background:transparent;color:var(--text0);display:inline-flex;align-items:center;gap:6px}
button:hover{background:var(--bg2)}
button.principal{background:var(--green);border-color:var(--green);color:var(--on-green)}
button.principal:hover{background:var(--green-dim);border-color:var(--green-dim)}
button.peligro{color:var(--red)}
button.icono{width:34px;padding:0;justify-content:center}
button:disabled{opacity:.5;cursor:default}
button ha-icon{--mdc-icon-size:18px}
:focus{outline:none}
:focus-visible{outline:2px solid var(--green);outline-offset:2px}
.segmentos{display:flex;flex-wrap:wrap;gap:6px}
.segmentos button.sel{background:color-mix(in srgb,var(--green) 13%,transparent);border-color:transparent;color:var(--green)}
.etiqueta{display:inline-flex;align-items:center;height:24px;padding:0 8px;border-radius:6px;font-size:13px;
  background:color-mix(in srgb,var(--text1) 13%,transparent);color:var(--text1)}
.etiqueta.verde{background:color-mix(in srgb,var(--green) 13%,transparent);color:var(--green)}
.etiqueta.ambar{background:color-mix(in srgb,var(--amber) 13%,transparent);color:var(--amber)}
.etiqueta.roja{background:color-mix(in srgb,var(--red) 13%,transparent);color:var(--red)}
.lista{display:grid;gap:8px;margin:0;padding:0;list-style:none}
.lista li{display:flex;align-items:center;gap:10px;padding:8px 10px;border-radius:8px;background:var(--bg2)}
.lista li .crece{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.perfil{display:flex;align-items:center;gap:12px;padding:12px;border:1px solid var(--border);border-radius:12px;background:var(--bg2)}
.perfil ha-icon{color:var(--text1)}
.perfil .crece{flex:1;min-width:0}
.perfil .nombre{font-weight:600}
.registro{max-height:340px;overflow:auto}
.registro li{font-size:13px}
.registro .hora{color:var(--text2);font-family:"IBM Plex Mono",monospace}
.vacio{color:var(--text2);font-size:13px;margin:0}
/* formularios */
.campos{display:grid;gap:12px 16px;grid-template-columns:repeat(auto-fill,minmax(190px,1fr))}
.campo{position:relative;display:grid;gap:4px;align-content:start}
.campo.ancho{grid-column:1/-1}
.campo>label,.campo>.etq{font-size:13px;font-weight:500;color:var(--text1);display:flex;align-items:center;gap:6px}
.campo .califica{margin-left:auto;font-weight:400;color:var(--text2)}
.i{width:16px;height:16px;border-radius:50%;border:1px solid var(--text2);color:var(--text2);font-size:11px;
  font-weight:600;font-style:normal;display:inline-grid;place-items:center;cursor:help;line-height:1}
.campo:focus-within .i{border-color:var(--green);color:var(--green)}
.globo{display:none;position:absolute;top:100%;left:0;right:0;margin-top:6px;z-index:20;padding:8px 10px;border-radius:8px;
  background:var(--bg3);border:1px solid var(--border-hi);color:var(--text0);font-size:13px;line-height:1.4;
  box-shadow:0 6px 20px rgba(0,0,0,.35);pointer-events:none}
.globo::before{content:"";position:absolute;top:-6px;left:14px;width:10px;height:10px;transform:rotate(45deg);
  background:var(--bg3);border-left:1px solid var(--border-hi);border-top:1px solid var(--border-hi)}
.campo:focus-within>.globo,.campo:has(.i:hover)>.globo{display:block}
input,select{font:inherit;font-size:15px;height:34px;padding:0 10px;border-radius:8px;border:1px solid var(--border);
  background:var(--bg0);color:var(--text0);width:100%;min-width:0}
input:focus,select:focus{border-color:var(--green)}
input::placeholder{color:var(--text2)}
.par{display:flex;align-items:center;gap:6px}
.par span{color:var(--text2);font-size:13px}
.dias{display:flex;gap:4px;flex-wrap:wrap}
.dias button,.chips button{height:30px;min-width:30px;padding:0 8px;font-size:13px}
.dias button.sel,.chips button.sel{background:color-mix(in srgb,var(--green) 13%,transparent);border-color:transparent;color:var(--green)}
.chips{display:flex;flex-wrap:wrap;gap:4px}
.bloque{border:1px solid var(--border);border-radius:12px;padding:14px;background:var(--bg2);display:grid;gap:12px}
.bloque .cabeza{display:flex;align-items:center;gap:8px}
.bloque .cabeza .rotulo{flex:1}
.bloque input,.bloque select{background:var(--bg1)}
.pila{display:grid;gap:12px}
.pie{position:sticky;bottom:0;display:flex;gap:8px;align-items:center;padding:12px 16px;background:var(--bg1);
  border-top:1px solid var(--border);justify-content:flex-end}
.pie .mensaje{margin-right:auto;font-size:13px}
.mensaje.error{color:var(--red)}
.mensaje.ok{color:var(--text1)}
@media (max-width:600px){.contenido{padding:12px 10px 40px}.campos{grid-template-columns:1fr 1fr}}
`;

const LOGO = `<svg viewBox="0 0 256 256" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M44 124 128 52l84 72" stroke-width="16"/><path d="M68 106v94h120v-94" stroke-width="16"/><path d="M128 112a26 26 0 0 0-15 47.3V170h30v-10.7A26 26 0 0 0 128 112z" stroke-width="13"/><path d="M117 184h22" stroke-width="13"/></svg>`;

/* ------------------------------------------------------------------ panel */

class SimuladorPresenciaPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._datos = null;
    this._vista = "inicio";       // inicio | editor
    this._borrador = null;
    this._mensaje = null;
    this._confirmar = null;
    this._tema = localStorage.getItem(TEMA_CLAVE) || "auto";
    this._suscripcion = null;
  }

  set hass(hass) {
    const primera = !this._hass;
    this._hass = hass;
    this._aplicarTema();
    if (primera) {
      cargarFuentes();
      this._pintar();
      this._suscribir();
    } else if (this._menu) {
      this._menu.hass = hass;
    }
  }

  set narrow(valor) {
    this._narrow = valor;
    if (this._menu) this._menu.narrow = valor;
  }

  connectedCallback() {
    if (this._hass && !this._suscripcion) this._suscribir();
  }

  disconnectedCallback() {
    if (this._suscripcion) {
      this._suscripcion.then((quitar) => quitar()).catch(() => {});
      this._suscripcion = null;
    }
  }

  get t() {
    return (this._hass?.language || "es").startsWith("es") ? TEXTOS.es : TEXTOS.en;
  }

  _suscribir() {
    this._suscripcion = this._hass.connection.subscribeMessage(
      (datos) => {
        this._datos = datos;
        if (this._vista === "inicio") this._pintarInicio();
      },
      { type: `${DOMINIO}/suscribir` },
    );
    this._suscripcion.catch((err) => {
      this._mensaje = { tipo: "error", texto: err.message || String(err) };
      this._pintarInicio();
    });
  }

  _aplicarTema() {
    let tema = this._tema;
    if (tema === "auto") tema = this._hass?.themes?.darkMode === false ? "claro" : "oscuro";
    this.setAttribute("tema", tema);
  }

  _llamar(tipo, datos = {}) {
    return this._hass.callWS({ type: `${DOMINIO}/${tipo}`, ...datos });
  }

  /* ------------------------------------------------------------ formato */

  _hora(iso) {
    if (!iso) return "—";
    return new Intl.DateTimeFormat(this._hass.language || "es", {
      hour: "2-digit", minute: "2-digit", timeZone: this._hass.config.time_zone,
    }).format(new Date(iso));
  }

  _diaHora(iso) {
    if (!iso) return "—";
    const fecha = new Date(iso);
    const hoy = new Date();
    const mismoDia = fecha.toDateString() === hoy.toDateString();
    const opciones = { hour: "2-digit", minute: "2-digit", timeZone: this._hass.config.time_zone };
    if (!mismoDia) Object.assign(opciones, { weekday: "short", day: "numeric" });
    return new Intl.DateTimeFormat(this._hass.language || "es", opciones).format(fecha);
  }

  _nombreEntidad(id) {
    return this._hass.states[id]?.attributes?.friendly_name || id;
  }

  /* -------------------------------------------------------------- pintar */

  _pintar() {
    const t = this.t;
    this.shadowRoot.innerHTML = `
      <style>${CSS}</style>
      <header class="barra">
        <span id="menu"></span>
        <h1><span class="marca">${LOGO}</span>${esc(t.titulo)}</h1>
        <label class="pista" for="tema">${esc(t.tema)}</label>
        <select id="tema" style="width:auto">
          ${["auto", "claro", "oscuro", "oled"].map((v) => `<option value="${v}" ${this._tema === v ? "selected" : ""}>${esc(t["tema_" + v])}</option>`).join("")}
        </select>
      </header>
      <main id="cuerpo"></main>`;
    const menu = document.createElement("ha-menu-button");
    menu.hass = this._hass;
    menu.narrow = this._narrow;
    this.shadowRoot.getElementById("menu").replaceWith(menu);
    this._menu = menu;
    this.shadowRoot.getElementById("tema").addEventListener("change", (e) => {
      this._tema = e.target.value;
      localStorage.setItem(TEMA_CLAVE, this._tema);
      this._aplicarTema();
    });
    this.shadowRoot.addEventListener("click", (e) => this._clic(e));
    this.shadowRoot.addEventListener("input", (e) => this._entrada(e));
    this.shadowRoot.addEventListener("change", (e) => this._entrada(e));
    this._pintarInicio();
  }

  _pintarInicio() {
    if (this._vista !== "inicio") return;
    const cuerpo = this.shadowRoot.getElementById("cuerpo");
    if (!cuerpo) return;
    const t = this.t;
    const d = this._datos;
    if (!d) {
      cuerpo.innerHTML = `<div class="contenido"><p class="vacio">${this._mensaje ? `<span class="mensaje error">${esc(this._mensaje.texto)}</span>` : "…"}</p></div>`;
      return;
    }
    const activo = d.perfiles.find((p) => p.id === d.perfil_activo);
    const franja = d.activas[0];
    const estadoEtq = d.estado === "simulando" ? "verde" : "";

    cuerpo.innerHTML = `
    <div class="contenido">
      <div class="rejilla">
        <section class="tarjeta">
          <h2>${esc(t.estado)}<span class="der"><span class="etiqueta ${estadoEtq}">${esc(t[d.estado])}</span></span></h2>
          <div class="dato"><span class="rotulo">${esc(t.perfil_activo)}</span>
            <span class="cifra">${esc(activo ? activo.nombre : t.ninguno)}</span></div>
          <div class="segmentos">
            <button data-accion="activar" data-id="" class="${!activo ? "sel" : ""}">${esc(t.apagado)}</button>
            ${d.perfiles.map((p) => `<button data-accion="activar" data-id="${esc(p.id)}" class="${p.id === d.perfil_activo ? "sel" : ""}"><ha-icon icon="${esc(p.icono)}"></ha-icon>${esc(p.nombre)}</button>`).join("")}
          </div>
          ${activo ? `
          <div class="campos" style="margin-top:16px">
            <div class="dato"><span class="rotulo">${esc(t.franja_actual)}</span>
              <span>${franja ? `${esc(franja.nombre || t.franja)} · ${esc(t.hasta)} ${this._hora(franja.fin)}` : "—"}</span></div>
            <div class="dato"><span class="rotulo">${esc(t.proxima_franja)}</span>
              <span>${d.proxima ? `${this._diaHora(d.proxima.inicio)} – ${this._hora(d.proxima.fin)}` : "—"}</span></div>
            ${franja && d.proxima_tentativa ? `<div class="dato"><span class="rotulo">${esc(t.proximo_intento)}</span><span>${this._hora(d.proxima_tentativa)}</span></div>` : ""}
          </div>` : ""}
        </section>
        <section class="tarjeta">
          <h2>${esc(t.luces_encendidas)}</h2>
          ${d.luces.length ? `<ul class="lista">${d.luces.map((l) => `
            <li><ha-icon icon="mdi:lightbulb-on-outline"></ha-icon><span class="crece">${esc(l.nombre)}</span>
            <span class="pista">${esc(t.hasta)} ${this._hora(l.hasta)}</span></li>`).join("")}</ul>`
            : `<p class="vacio">${esc(t.sin_luces)}</p>`}
        </section>
      </div>
      <section class="tarjeta">
        <h2>${esc(t.perfiles)}<span class="der"><button class="principal" data-accion="nuevo"><ha-icon icon="mdi:plus"></ha-icon>${esc(t.nuevo_perfil)}</button></span></h2>
        ${d.perfiles.length ? `<div class="pila">${d.perfiles.map((p) => this._filaPerfil(p, d)).join("")}</div>`
          : `<p class="vacio">${esc(t.sin_perfiles)}</p>`}
      </section>
      <section class="tarjeta">
        <h2>${esc(t.registro)}</h2>
        ${d.registro.length ? `<ul class="lista registro">${d.registro.map((r) => `
          <li><span class="hora">${this._diaHora(r.t)}</span>
          <span class="etiqueta ${r.tipo === "error" ? "roja" : ""}">${esc(t.prog[r.tipo] || r.tipo)}</span>
          <span class="crece">${esc([r.nombre, r.texto].filter(Boolean).join(" · "))}</span></li>`).join("")}</ul>`
          : `<p class="vacio">${esc(t.registro_vacio)}</p>`}
      </section>
    </div>`;
  }

  _filaPerfil(p, d) {
    const t = this.t;
    const avisos = [];
    if (!p.franjas.length) avisos.push(t.faltan_franjas);
    if (!p.luces.length) avisos.push(t.faltan_luces);
    const borrando = this._confirmar === p.id;
    return `
      <div class="perfil">
        <ha-icon icon="${esc(p.icono)}"></ha-icon>
        <div class="crece">
          <div class="nombre">${esc(p.nombre)} ${p.id === d.perfil_activo ? `<span class="etiqueta verde">${esc(t.activo)}</span>` : ""}</div>
          <div class="pista">${esc(t.resumen(p.franjas.length, p.luces.length))}
            ${avisos.map((a) => `<span class="etiqueta ambar">${esc(a)}</span>`).join(" ")}</div>
        </div>
        <div class="fila">
          <button data-accion="editar" data-id="${esc(p.id)}"><ha-icon icon="mdi:pencil-outline"></ha-icon>${esc(t.editar)}</button>
          <button class="icono" title="${esc(t.duplicar)}" aria-label="${esc(t.duplicar)}" data-accion="duplicar" data-id="${esc(p.id)}"><ha-icon icon="mdi:content-copy"></ha-icon></button>
          <button class="${borrando ? "peligro" : "icono"}" title="${esc(t.borrar)}" aria-label="${esc(t.borrar)}" data-accion="borrar" data-id="${esc(p.id)}">
            <ha-icon icon="mdi:delete-outline"></ha-icon>${borrando ? esc(t.confirmar_borrar) : ""}</button>
        </div>
      </div>`;
  }

  /* ------------------------------------------------------------- editor */

  _campo({ etiqueta, ayuda, califica, ancho, control }) {
    return `<div class="campo ${ancho ? "ancho" : ""}">
      <label>${esc(etiqueta)}${ayuda ? '<i class="i" aria-hidden="true">i</i>' : ""}${califica ? `<span class="califica">${esc(califica)}</span>` : ""}</label>
      ${control}
      ${ayuda ? `<div class="globo" role="tooltip">${esc(ayuda)}</div>` : ""}
    </div>`;
  }

  _num(ruta, valor, { min, max, placeholder } = {}) {
    return `<input type="number" inputmode="numeric" data-ruta="${ruta}" data-tipo="num" value="${valor ?? ""}"
      ${min !== undefined ? `min="${min}"` : ""} ${max !== undefined ? `max="${max}"` : ""} ${placeholder ? `placeholder="${esc(placeholder)}"` : ""}>`;
  }

  _pintarEditor() {
    const t = this.t;
    const b = this._borrador;
    const cuerpo = this.shadowRoot.getElementById("cuerpo");
    const entidades = Object.keys(this._hass.states)
      .filter((e) => e.startsWith("light.") || e.startsWith("switch."))
      .sort();

    const franjas = b.franjas.map((f, i) => `
      <div class="bloque">
        <div class="cabeza"><span class="rotulo">${esc(f.nombre || `${t.franja} ${i + 1}`)}</span>
          <button class="icono peligro" title="${esc(t.quitar)}" aria-label="${esc(t.quitar)}" data-accion="quitar_franja" data-i="${i}"><ha-icon icon="mdi:close"></ha-icon></button></div>
        <div class="campos">
          ${this._campo({ etiqueta: t.nombre, califica: t.opcional, control: `<input data-ruta="franjas.${i}.nombre" value="${esc(f.nombre)}" maxlength="60">` })}
          ${this._campo({ etiqueta: t.inicio, control: `<select data-ruta="franjas.${i}.inicio_tipo" data-redibujar="1">
              <option value="puesta_sol" ${f.inicio_tipo === "puesta_sol" ? "selected" : ""}>${esc(t.puesta_sol)}</option>
              <option value="fijo" ${f.inicio_tipo === "fijo" ? "selected" : ""}>${esc(t.fijo)}</option></select>` })}
          ${f.inicio_tipo === "fijo"
            ? this._campo({ etiqueta: t.hora_inicio, control: `<input type="time" data-ruta="franjas.${i}.inicio_hora" value="${esc(f.inicio_hora)}">` })
            : this._campo({ etiqueta: t.desfase, ayuda: t.ayuda_desfase, califica: t.min, control: this._num(`franjas.${i}.inicio_desfase_min`, f.inicio_desfase_min, { min: -180, max: 180 }) })}
          ${this._campo({ etiqueta: t.variacion_inicio, ayuda: t.ayuda_var_inicio, califica: "± " + t.min, control: this._num(`franjas.${i}.inicio_variacion_min`, f.inicio_variacion_min, { min: 0, max: 120 }) })}
          ${this._campo({ etiqueta: t.hora_fin, ayuda: t.ayuda_fin, control: `<input type="time" data-ruta="franjas.${i}.fin_hora" value="${esc(f.fin_hora)}">` })}
          ${this._campo({ etiqueta: t.variacion_fin, ayuda: t.ayuda_var_fin, califica: "± " + t.min, control: this._num(`franjas.${i}.fin_variacion_min`, f.fin_variacion_min, { min: 0, max: 120 }) })}
          <div class="campo ancho"><span class="etq">${esc(t.dias)}</span>
            <div class="dias">${t.dias_cortos.map((dia, n) => `<button data-accion="dia" data-i="${i}" data-n="${n}" class="${f.dias.includes(n) ? "sel" : ""}" aria-pressed="${f.dias.includes(n)}">${dia}</button>`).join("")}</div></div>
        </div>
      </div>`).join("");

    const luces = b.luces.map((l, i) => `
      <div class="bloque">
        <div class="cabeza"><span class="rotulo">${esc(l.entidad ? this._nombreEntidad(l.entidad) : `${t.entidad} ${i + 1}`)}</span>
          <button data-accion="probar" data-i="${i}" ${l.entidad ? "" : "disabled"}><ha-icon icon="mdi:lightbulb-on-outline"></ha-icon>${esc(t.probar)}</button>
          <button class="icono peligro" title="${esc(t.quitar)}" aria-label="${esc(t.quitar)}" data-accion="quitar_luz" data-i="${i}"><ha-icon icon="mdi:close"></ha-icon></button></div>
        <div class="campos">
          ${this._campo({ etiqueta: t.entidad, ayuda: t.ayuda_entidad, control: `<input class="mono" list="entidades" data-ruta="luces.${i}.entidad" data-redibujar-cambio="1" value="${esc(l.entidad)}" placeholder="light.salon" autocomplete="off">` })}
          ${this._campo({ etiqueta: t.peso, ayuda: t.ayuda_peso, control: `<select data-ruta="luces.${i}.peso" data-tipo="num">${[0, 1, 2, 3, 4, 5].map((n) => `<option value="${n}" ${l.peso === n ? "selected" : ""}>${n}</option>`).join("")}</select>` })}
          ${this._campo({ etiqueta: t.duracion, ayuda: t.ayuda_duracion, califica: t.opcional, control: `<div class="par">${this._num(`luces.${i}.duracion_min`, l.duracion_min, { min: 1, max: 720, placeholder: t.desde })}<span>–</span>${this._num(`luces.${i}.duracion_max`, l.duracion_max, { min: 1, max: 720, placeholder: t.hasta_max })}</div>` })}
          ${this._campo({ etiqueta: t.brillo, ayuda: t.ayuda_brillo, califica: t.opcional, control: this._num(`luces.${i}.brillo`, l.brillo, { min: 1, max: 100, placeholder: "%" }) })}
          ${this._campo({ etiqueta: t.veces, ayuda: t.ayuda_veces, califica: t.opcional, control: this._num(`luces.${i}.veces_max`, l.veces_max, { min: 1, max: 50 }) })}
          ${b.franjas.length > 1 ? `<div class="campo ancho"><span class="etq">${esc(t.franjas_luz)}<i class="i" aria-hidden="true">i</i></span>
            <div class="chips">${b.franjas.map((f, n) => `<button data-accion="franja_luz" data-i="${i}" data-f="${esc(f.id)}" class="${l.franjas.includes(f.id) ? "sel" : ""}" aria-pressed="${l.franjas.includes(f.id)}">${esc(f.nombre || `${t.franja} ${n + 1}`)}</button>`).join("")}</div>
            <div class="globo" role="tooltip">${esc(t.ayuda_franjas_luz)}</div></div>` : ""}
        </div>
      </div>`).join("");

    const r = b.ritmo;
    cuerpo.innerHTML = `
    <datalist id="entidades">${entidades.map((e) => `<option value="${esc(e)}">${esc(this._nombreEntidad(e))}</option>`).join("")}</datalist>
    <div class="contenido">
      <div class="fila"><button data-accion="volver"><ha-icon icon="mdi:arrow-left"></ha-icon>${esc(t.volver)}</button></div>
      <section class="tarjeta"><h2>${esc(t.general)}</h2>
        <div class="campos">
          ${this._campo({ etiqueta: t.nombre, ayuda: t.ayuda_nombre, control: `<input data-ruta="nombre" value="${esc(b.nombre)}" maxlength="40" required>` })}
          ${this._campo({ etiqueta: t.icono, ayuda: t.ayuda_icono, control: `<div class="par"><ha-icon icon="${esc(b.icono)}" id="vista-icono"></ha-icon><input class="mono" data-ruta="icono" value="${esc(b.icono)}"></div>` })}
        </div>
      </section>
      <section class="tarjeta"><h2>${esc(t.franjas)}<span class="der"><button data-accion="nueva_franja"><ha-icon icon="mdi:plus"></ha-icon>${esc(t.nueva_franja)}</button></span></h2>
        ${b.franjas.length ? `<div class="pila">${franjas}</div>` : `<p class="vacio"><span class="etiqueta ambar">${esc(t.sin_franjas)}</span></p>`}
      </section>
      <section class="tarjeta"><h2>${esc(t.ritmo)}</h2>
        <div class="campos">
          ${this._campo({ etiqueta: t.encendido, ayuda: t.ayuda_encendido, califica: t.min, control: `<div class="par">${this._num("ritmo.encendido_min", r.encendido_min, { min: 1, max: 720 })}<span>–</span>${this._num("ritmo.encendido_max", r.encendido_max, { min: 1, max: 720 })}</div>` })}
          ${this._campo({ etiqueta: t.pausa, ayuda: t.ayuda_pausa, califica: t.min, control: `<div class="par">${this._num("ritmo.pausa_min", r.pausa_min, { min: 0, max: 240 })}<span>–</span>${this._num("ritmo.pausa_max", r.pausa_max, { min: 0, max: 240 })}</div>` })}
          ${this._campo({ etiqueta: t.simultaneas, ayuda: t.ayuda_simultaneas, control: this._num("ritmo.simultaneas_max", r.simultaneas_max, { min: 1, max: 20 }) })}
        </div>
      </section>
      <section class="tarjeta"><h2>${esc(t.luces)}<span class="der"><button data-accion="nueva_luz"><ha-icon icon="mdi:plus"></ha-icon>${esc(t.nueva_luz)}</button></span></h2>
        ${b.luces.length ? `<div class="pila">${luces}</div>` : `<p class="vacio"><span class="etiqueta ambar">${esc(t.sin_luces_perfil)}</span></p>`}
      </section>
    </div>
    <footer class="pie">
      <span class="mensaje ${this._mensaje?.tipo || ""}">${esc(this._mensaje?.texto || "")}</span>
      <button data-accion="volver">${esc(t.cancelar)}</button>
      <button class="principal" data-accion="guardar"><ha-icon icon="mdi:content-save-outline"></ha-icon>${esc(t.guardar)}</button>
    </footer>`;
  }

  _redibujarEditor() {
    const scroll = window.scrollY;
    this._pintarEditor();
    window.scrollTo(0, scroll);
  }

  /* ------------------------------------------------------------- eventos */

  _entrada(e) {
    const el = e.target;
    if (!el.dataset?.ruta || !this._borrador) return;
    let valor = el.value;
    if (el.dataset.tipo === "num") valor = valor === "" ? null : Number(valor);
    const partes = el.dataset.ruta.split(".");
    let obj = this._borrador;
    for (const p of partes.slice(0, -1)) obj = obj[p];
    obj[partes.at(-1)] = valor;
    if (el.dataset.ruta === "icono") {
      const vista = this.shadowRoot.getElementById("vista-icono");
      if (vista) vista.icon = valor;
    }
    if (e.type === "change" && (el.dataset.redibujar || el.dataset.redibujarCambio)) this._redibujarEditor();
  }

  async _clic(e) {
    const boton = e.target.closest("button[data-accion]");
    if (!boton) return;
    const { accion, id } = boton.dataset;
    const i = Number(boton.dataset.i);
    const b = this._borrador;
    try {
      switch (accion) {
        case "activar":
          await this._llamar("activar", { perfil: id || null });
          break;
        case "nuevo":
          this._abrirEditor(PERFIL_NUEVO(this._nombreLibre()));
          break;
        case "editar":
          this._abrirEditor(copia(this._datos.perfiles.find((p) => p.id === id)));
          break;
        case "duplicar":
          await this._llamar("perfil/duplicar", { perfil_id: id });
          break;
        case "borrar":
          if (this._confirmar === id) {
            this._confirmar = null;
            await this._llamar("perfil/borrar", { perfil_id: id });
          } else {
            this._confirmar = id;
            this._pintarInicio();
            setTimeout(() => {
              if (this._confirmar === id) { this._confirmar = null; this._pintarInicio(); }
            }, 4000);
          }
          break;
        case "volver":
          this._vista = "inicio";
          this._borrador = null;
          this._mensaje = null;
          this._pintarInicio();
          window.scrollTo(0, 0);
          break;
        case "guardar":
          await this._guardar();
          break;
        case "nueva_franja":
          b.franjas.push(FRANJA_NUEVA());
          this._redibujarEditor();
          break;
        case "quitar_franja": {
          const [quitada] = b.franjas.splice(i, 1);
          b.luces.forEach((l) => { l.franjas = l.franjas.filter((f) => f !== quitada.id); });
          this._redibujarEditor();
          break;
        }
        case "dia": {
          const n = Number(boton.dataset.n);
          const dias = b.franjas[i].dias;
          if (dias.includes(n)) { if (dias.length > 1) dias.splice(dias.indexOf(n), 1); } else dias.push(n);
          dias.sort();
          this._redibujarEditor();
          break;
        }
        case "nueva_luz":
          b.luces.push(LUZ_NUEVA());
          this._redibujarEditor();
          break;
        case "quitar_luz":
          b.luces.splice(i, 1);
          this._redibujarEditor();
          break;
        case "franja_luz": {
          const lista = b.luces[i].franjas;
          const f = boton.dataset.f;
          if (lista.includes(f)) lista.splice(lista.indexOf(f), 1); else lista.push(f);
          this._redibujarEditor();
          break;
        }
        case "probar":
          await this._llamar("probar_luz", { entidad: b.luces[i].entidad });
          break;
      }
    } catch (err) {
      this._mostrarError(err);
    }
  }

  _nombreLibre() {
    const nombres = new Set((this._datos?.perfiles || []).map((p) => p.nombre.toLowerCase()));
    let n = 1;
    while (nombres.has(`${this.t.nuevo_perfil} ${n}`.toLowerCase())) n += 1;
    return `${this.t.nuevo_perfil} ${n}`;
  }

  _abrirEditor(perfil) {
    this._vista = "editor";
    this._borrador = perfil;
    this._mensaje = null;
    this._pintarEditor();
    window.scrollTo(0, 0);
  }

  async _guardar() {
    const b = copia(this._borrador);
    b.luces = b.luces.filter((l) => l.entidad);
    const guardado = await this._llamar("perfil/guardar", { perfil: b });
    this._borrador = guardado;
    this._mensaje = { tipo: "ok", texto: this.t.guardado };
    this._redibujarEditor();
  }

  _mostrarError(err) {
    const texto = err?.message || String(err);
    if (this._vista === "editor") {
      this._mensaje = { tipo: "error", texto: `${this.t.error}: ${texto}` };
      const span = this.shadowRoot.querySelector(".pie .mensaje");
      if (span) { span.className = "mensaje error"; span.textContent = this._mensaje.texto; }
    } else {
      // eslint-disable-next-line no-console
      console.error("[simulador_presencia]", err);
    }
  }
}

customElements.define("simulador-presencia-panel", SimuladorPresenciaPanel);
