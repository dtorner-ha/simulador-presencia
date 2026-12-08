/* Simulador de presencia: tarjeta de Lovelace.
 *   type: custom:simulador-presencia-card
 *   titulo: Simulador          (opcional)
 *   mostrar_luces: true        (opcional)
 * Se carga sola al instalar la integración.
 */

const DOMINIO_T = "simulador_presencia";

const TEXTOS_T = {
  es: {
    titulo: "Simulador de presencia", apagado: "Apagado", hasta: "hasta",
    inactivo: "Inactivo", esperando: "Esperando franja", activo: "Activo", simulando: "Simulando",
    aviso_simulacion: "Modo simulación", simulada: "simulada",
    proxima: "Próxima franja", sin_cargar: "El simulador de presencia no está cargado.",
    descripcion: "Perfil activo, estado y luces del simulador de presencia.",
  },
  en: {
    titulo: "Presence simulator", apagado: "Off", hasta: "until",
    inactivo: "Inactive", esperando: "Waiting for window", activo: "Active", simulando: "Simulating",
    aviso_simulacion: "Simulation mode", simulada: "simulated",
    proxima: "Next window", sin_cargar: "The presence simulator is not loaded.",
    descripcion: "Active profile, status and lights of the presence simulator.",
  },
};

const escT = (v) =>
  String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]);

class SimuladorPresenciaCard extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._datos = null;
    this._error = null;
    this._suscripcion = null;
  }

  static getStubConfig() {
    return {};
  }

  setConfig(config) {
    this._config = { mostrar_luces: true, ...config };
    this._pintar();
  }

  getCardSize() {
    return 3;
  }

  set hass(hass) {
    const primera = !this._hass;
    this._hass = hass;
    if (primera || (!this._suscripcion && this.isConnected)) this._suscribir();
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
    return (this._hass?.language || "es").startsWith("es") ? TEXTOS_T.es : TEXTOS_T.en;
  }

  _suscribir() {
    if (!this._hass || this._suscripcion) return;
    this._suscripcion = this._hass.connection.subscribeMessage(
      (datos) => { this._datos = datos; this._error = null; this._pintar(); },
      { type: `${DOMINIO_T}/suscribir` },
    );
    this._suscripcion.catch(() => {
      this._suscripcion = null;
      this._error = this.t.sin_cargar;
      this._pintar();
    });
  }

  _hora(iso) {
    return new Intl.DateTimeFormat(this._hass.language || "es", {
      hour: "2-digit", minute: "2-digit", timeZone: this._hass.config.time_zone,
    }).format(new Date(iso));
  }

  _pintar() {
    if (!this._config) return;
    const t = this.t;
    const d = this._datos;
    let cuerpo = "";
    if (this._error) {
      cuerpo = `<p class="pista">${escT(this._error)}</p>`;
    } else if (d) {
      const franja = d.activas[0];
      let detalle = "";
      if (franja) detalle = `${t.hasta} ${this._hora(franja.fin)}`;
      else if (d.perfil_activo && d.proxima) detalle = `${t.proxima}: ${this._hora(d.proxima.inicio)}`;
      cuerpo = `
        <div class="estado"><span class="valor ${{ activo: "activo", simulando: "ambar" }[d.estado] || ""}">${escT(t[d.estado])}</span>
          <span class="pista">${escT(detalle)}</span>
          ${d.simulacion ? `<span class="aviso"><ha-icon icon="mdi:test-tube"></ha-icon>${escT(t.aviso_simulacion)}</span>` : ""}</div>
        <div class="segmentos">
          <button data-id="" class="${d.perfil_activo ? "" : "sel"}">${escT(t.apagado)}</button>
          ${d.perfiles.map((p) => `<button data-id="${escT(p.id)}" class="${p.id === d.perfil_activo ? "sel" : ""}"><ha-icon icon="${escT(p.icono)}"></ha-icon>${escT(p.nombre)}</button>`).join("")}
        </div>
        ${this._config.mostrar_luces && d.luces.length ? `<ul>${d.luces.map((l) => `
          <li><ha-icon icon="mdi:lightbulb-on-outline"></ha-icon><span class="crece">${escT(l.nombre)}</span>
          <span class="pista">${l.simulada ? `${escT(t.simulada)} · ` : ""}${escT(t.hasta)} ${this._hora(l.hasta)}</span></li>`).join("")}</ul>` : ""}`;
    }
    this.shadowRoot.innerHTML = `
      <style>
        ha-card{padding:16px;display:grid;gap:12px}
        h2{margin:0;font-size:16px;font-weight:600;display:flex;align-items:center;gap:8px}
        .estado{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
        .valor{font-size:22px;font-weight:600}
        .valor.activo{color:var(--primary-color)}
        .valor.ambar{color:var(--warning-color,#ffa600)}
        .aviso{margin-left:auto;display:inline-flex;align-items:center;gap:4px;height:24px;padding:0 8px;border-radius:6px;font-size:13px;
          background:color-mix(in srgb,var(--warning-color,#ffa600) 16%,transparent);color:var(--warning-color,#ffa600);--mdc-icon-size:16px}
        .pista{color:var(--secondary-text-color);font-size:13px;margin:0}
        .segmentos{display:flex;flex-wrap:wrap;gap:6px}
        button{font:inherit;font-size:14px;font-weight:500;height:34px;padding:0 12px;border-radius:8px;cursor:pointer;
          border:1px solid var(--divider-color);background:transparent;color:var(--primary-text-color);
          display:inline-flex;align-items:center;gap:6px}
        button:hover{background:var(--secondary-background-color)}
        button.sel{background:color-mix(in srgb,var(--primary-color) 13%,transparent);border-color:transparent;color:var(--primary-color)}
        button:focus{outline:none}
        button:focus-visible{outline:2px solid var(--primary-color);outline-offset:2px}
        button ha-icon,li ha-icon{--mdc-icon-size:18px}
        ul{list-style:none;margin:0;padding:0;display:grid;gap:6px}
        li{display:flex;align-items:center;gap:8px}
        .crece{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
      </style>
      <ha-card>
        <h2><ha-icon icon="mdi:home-lightbulb-outline"></ha-icon>${escT(this._config.titulo || t.titulo)}</h2>
        ${cuerpo}
      </ha-card>`;
    this.shadowRoot.querySelectorAll("button[data-id]").forEach((b) =>
      b.addEventListener("click", () =>
        this._hass.callWS({ type: `${DOMINIO_T}/activar`, perfil: b.dataset.id || null }).catch((e) => {
          // eslint-disable-next-line no-console
          console.error("[simulador_presencia]", e);
        }),
      ),
    );
  }
}

if (!customElements.get("simulador-presencia-card")) {
  customElements.define("simulador-presencia-card", SimuladorPresenciaCard);
  window.customCards = window.customCards || [];
  window.customCards.push({
    type: "simulador-presencia-card",
    name: "Simulador de presencia",
    description: TEXTOS_T.es.descripcion,
    preview: false,
    documentationURL: "https://github.com/dtorner-ha/simulador-presencia",
  });
}
