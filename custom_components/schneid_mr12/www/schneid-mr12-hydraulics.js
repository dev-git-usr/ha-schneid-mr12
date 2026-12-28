class SchneidMr12HydraulicsCard extends HTMLElement {
  static DEFAULT_ENTITIES = {
    outside: "sensor.mr12_outside_temperature",
    operating: "sensor.mr12_operating_state",
    operatingModeSelect: "select.mr12_operating_mode",
    valve: "sensor.mr12_primary_valve_position",
    primaryFlow: "sensor.mr12_primary_flow",
    primaryReturn: "sensor.mr12_primary_return_temperature",
    secondaryFlow: "sensor.mr12_secondary_flow_temperature",
    secondaryReturn: "sensor.mr12_secondary_return_temperature",
    secondarySetpoint: "sensor.mr12_secondary_flow_setpoint_temperature",
    storage: "sensor.mr12_storage_temperature_1",
    storageSetpoint: "sensor.mr12_storage_setpoint_temperature",
    boilerCharge: "sensor.mr12_boiler_charge_status",
    circulation: "sensor.mr12_circulation_pump_status",
    boilerChargeSchedule: "",
    heatPower: "sensor.mr12_heat_meter_power",
    heatFlow: "sensor.mr12_heat_meter_flow",
    heatEnergy: "sensor.mr12_heat_meter_total_energy",
    heatVolume: "sensor.mr12_heat_meter_volume",
    heatManufacturer: "sensor.mr12_heat_meter_manufacturer",
    heatMeterFlowTemperature: "sensor.mr12_heat_meter_flow_temperature",
    heatMeterReturnTemperature: "sensor.mr12_heat_meter_return_temperature",
    heatMeterSpread: "sensor.mr12_heat_meter_spread",
    circulationSchedule: "",
  };

  static DEFAULT_BOILER = {
    enabled: true,
    circulation_enabled: true,
    name: "Brauchwasserspeicher",
    entities: {
      storage: "sensor.mr12_storage_temperature_1",
      setpoint: "sensor.mr12_storage_setpoint_temperature",
      charge_pump: "sensor.mr12_boiler_charge_status",
      circulation_pump: "sensor.mr12_circulation_pump_status",
      circulation_schedule: "",
      charge_schedule: "",
    },
  };

  static DEFAULT_HEATING_CIRCUITS = [
    {
      enabled: true,
      name: "Heizkreis 1",
      pump: "sensor.mr12_heating_circuit_1_pump_status",
      mixer: "sensor.mr12_heating_circuit_1_mixer_status",
      flow: "sensor.mr12_heating_circuit_1_flow_temperature",
      setpoint: "sensor.mr12_heating_circuit_1_setpoint_temperature",
      schedule: "",
    },
  ];

  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = this.createDefaultConfig();
    this._schemeScrollLeft = 0;
    this._schemeScrollTop = 0;
    this._pageScrollLeft = 0;
    this._pageScrollTop = 0;
    this._lastRenderSignature = null;
  }

  createDefaultConfig() {
    return {
      type: "custom:schneid-mr12-hydraulics",
      title: "Fernwärme Hydraulik",
      heat_source_name: "Fernwärme-Übergabe",
      boiler_enabled: true,
      circulation_enabled: true,
      boiler: {
        ...SchneidMr12HydraulicsCard.DEFAULT_BOILER,
        entities: { ...SchneidMr12HydraulicsCard.DEFAULT_BOILER.entities },
      },
      heating_circuit_count: 1,
      entities: { ...SchneidMr12HydraulicsCard.DEFAULT_ENTITIES },
      heating_circuits: [
        ...SchneidMr12HydraulicsCard.DEFAULT_HEATING_CIRCUITS,
      ],
    };
  }

  setConfig(config) {
    if (!config) throw new Error("Die Kartenkonfiguration fehlt.");

    const legacyEntities = config.entities || {};
    const entities = {
      ...SchneidMr12HydraulicsCard.DEFAULT_ENTITIES,
      ...legacyEntities,
    };
    const configuredBoiler = config.boiler || {};
    const configuredBoilerEntities = configuredBoiler.entities || {};
    const defaultBoiler = SchneidMr12HydraulicsCard.DEFAULT_BOILER;
    const boiler = {
      ...defaultBoiler,
      ...configuredBoiler,
      name: configuredBoiler.name ?? config.boiler_name ?? defaultBoiler.name,
      enabled: configuredBoiler.enabled ?? (config.boiler_enabled !== false),
      circulation_enabled: configuredBoiler.circulation_enabled ??
        (config.circulation_enabled !== false),
      entities: {
        storage: configuredBoilerEntities.storage ?? legacyEntities.storage ??
          defaultBoiler.entities.storage,
        setpoint: configuredBoilerEntities.setpoint ??
          legacyEntities.storageSetpoint ?? defaultBoiler.entities.setpoint,
        charge_pump: configuredBoilerEntities.charge_pump ??
          legacyEntities.boilerCharge ?? defaultBoiler.entities.charge_pump,
        circulation_pump: configuredBoilerEntities.circulation_pump ??
          legacyEntities.circulation ?? defaultBoiler.entities.circulation_pump,
        circulation_schedule: configuredBoilerEntities.circulation_schedule ??
          legacyEntities.circulationSchedule ??
          defaultBoiler.entities.circulation_schedule,
        charge_schedule: configuredBoilerEntities.charge_schedule ??
          legacyEntities.boilerChargeSchedule ??
          defaultBoiler.entities.charge_schedule,
      },
    };
    entities.storage = boiler.entities.storage;
    entities.storageSetpoint = boiler.entities.setpoint;
    entities.boilerCharge = boiler.entities.charge_pump;
    entities.circulation = boiler.entities.circulation_pump;
    entities.circulationSchedule = boiler.entities.circulation_schedule;
    entities.boilerChargeSchedule = boiler.entities.charge_schedule;

    const configuredCircuits = Array.isArray(config.heating_circuits)
      ? config.heating_circuits
      : [];

    const heatingCircuits = Array.from({ length: 6 }, (_, index) => {
      const configured = configuredCircuits[index];
      if (configured) {
        return {
          enabled: configured.enabled !== false,
          name: configured.name || `Heizkreis ${index + 1}`,
          pump: configured.pump || "",
          mixer: configured.mixer || "",
          flow: configured.flow || "",
          setpoint: configured.setpoint || "",
          schedule: configured.schedule || "",
        };
      }
      if (index === 0) {
        return {
          enabled: true,
          name: "Heizkreis 1",
          pump: legacyEntities.heatingPump ||
            "sensor.mr12_heating_circuit_1_pump_status",
          mixer: legacyEntities.heatingMixer ||
            "sensor.mr12_heating_circuit_1_mixer_status",
          flow: legacyEntities.heatingFlow ||
            "sensor.mr12_heating_circuit_1_flow_temperature",
          setpoint: legacyEntities.heatingSetpoint ||
            "sensor.mr12_heating_circuit_1_setpoint_temperature",
          schedule: legacyEntities.heatingSchedule1 || "",
        };
      }
      return {
        enabled: false,
        name: `Heizkreis ${index + 1}`,
        pump: "",
        mixer: "",
        flow: "",
        setpoint: "",
        schedule: "",
      };
    });

    const count = Number(config.heating_circuit_count);
    const fallbackCount = configuredCircuits.filter(
      (circuit) => circuit?.enabled !== false,
    ).length;
    const heatingCircuitCount = Number.isFinite(count)
      ? Math.max(1, Math.min(6, Math.round(count)))
      : Math.max(1, fallbackCount);

    this._config = {
      ...this.createDefaultConfig(),
      ...config,
      heat_source_name: config.heat_source_name ?? "Fernwärme-Übergabe",
      boiler,
      boiler_enabled: boiler.enabled,
      circulation_enabled: boiler.circulation_enabled,
      entities,
      heating_circuits: heatingCircuits,
      heating_circuit_count: heatingCircuitCount,
    };
    this._lastRenderSignature = null;
  }

  set hass(hass) {
    this._hass = hass;
    if (this.shadowRoot?.querySelector(".schedule-editor-dialog")) {
      return;
    }
    const scheme = this.shadowRoot?.querySelector(".scheme");
    if (scheme) {
      this._schemeScrollLeft = scheme.scrollLeft;
      this._schemeScrollTop = scheme.scrollTop;
    }
    this._pageScrollLeft = window.scrollX;
    this._pageScrollTop = window.scrollY;
    const signature = this.renderSignature();
    if (this._lastRenderSignature === signature) {
      return;
    }
    this._lastRenderSignature = signature;
    this.render();
  }

  static getConfigElement() {
    return document.createElement("schneid-mr12-hydraulics-editor");
  }

  static getStubConfig() {
    return {
      type: "custom:schneid-mr12-hydraulics",
      title: "Fernwärme Hydraulik",
      heat_source_name: "Fernwärme-Übergabe",
      boiler_enabled: true,
      circulation_enabled: true,
      boiler: {
        ...SchneidMr12HydraulicsCard.DEFAULT_BOILER,
        entities: { ...SchneidMr12HydraulicsCard.DEFAULT_BOILER.entities },
      },
      heating_circuit_count: 1,
      entities: { ...SchneidMr12HydraulicsCard.DEFAULT_ENTITIES },
      heating_circuits: [
        ...SchneidMr12HydraulicsCard.DEFAULT_HEATING_CIRCUITS,
      ],
    };
  }

  getCardSize() {
    return 7;
  }

  getGridOptions() {
    return { columns: 12, rows: 7, min_columns: 6, min_rows: 5 };
  }

  get entityIds() {
    const ids = Object.values(this._config.entities || {}).filter(Boolean);
    for (const circuit of this._config.heating_circuits || []) {
      ids.push(circuit.pump, circuit.mixer, circuit.flow, circuit.setpoint, circuit.schedule);
    }
    ids.push(
      this._config.boiler?.entities?.circulation_schedule,
      this._config.boiler?.entities?.charge_schedule,
    );
    return [...new Set(ids.filter(Boolean))];
  }

  renderSignature() {
    return JSON.stringify(
      this.entityIds.map((entityId) => {
        const state = this._hass?.states?.[entityId];
        return [
          entityId,
          state?.state,
          state?.attributes?.unit_of_measurement,
          state?.attributes?.timeslots,
          state?.attributes?.week_timeslots,
        ];
      }),
    );
  }

  findScheduleEntity(scheduleId = "zirkulationszeiten") {
    if (scheduleId.startsWith("heating_times_")) {
      const circuitNumber = Number(scheduleId.replace("heating_times_", ""));
      const circuit = this._config?.heating_circuits?.[circuitNumber - 1];
      if (circuit?.schedule) return circuit.schedule;
    }
    const configured = scheduleId === "boiler_charge_times"
      ? (this._config?.boiler?.entities?.charge_schedule ||
        this._config?.entities?.boilerChargeSchedule)
      : (this._config?.boiler?.entities?.circulation_schedule ||
        this._config?.entities?.circulationSchedule);
    if (configured) return configured;
    if (!this._hass?.states) return "";
    return Object.entries(this._hass.states).find(([, state]) =>
      state.attributes?.schedule_type === "timeslots" &&
      state.attributes?.schedule_id === scheduleId
    )?.[0] || "";
  }

  getScheduleSlots(entityId, dayName = "") {
    const state = this._hass?.states?.[entityId];
    const attributes = state?.attributes || {};
    const week = attributes.week_timeslots;
    const slots = dayName && week?.[dayName]
      ? week[dayName]
      : (Array.isArray(attributes.timeslots) ? attributes.timeslots : []);
    return Array.from({ length: 3 }, (_, index) => {
      const slot = slots[index];
      return {
        start: slot?.start && slot.start !== "None" ? slot.start : "00:00",
        end: slot?.end && slot.end !== "None" ? slot.end : "00:00",
      };
    });
  }

  state(entityId) {
    if (!this._hass || !entityId) return "—";
    const state = this._hass.states[entityId];
    return state ? state.state : "nicht verfügbar";
  }

  entity(entityId) {
    if (!this._hass || !entityId) return null;
    return this._hass.states[entityId] || null;
  }

  entityState(key) {
    return this.state(this._config.entities?.[key]);
  }

  unit(entityId, fallback = "") {
    const state = this.entity(entityId);
    return state?.attributes?.unit_of_measurement || fallback;
  }

  formatValue(entityId, fallbackUnit = "") {
    const value = this.state(entityId);
    if (value === "—" || value === "nicht verfügbar" || value === "unknown" ||
        value === "unavailable" || value === "") {
      return "—";
    }
    const unit = this.unit(entityId, fallbackUnit);
    return unit ? `${value} ${unit}` : value;
  }

  formatStatus(entityId) {
    const value = this.state(entityId);
    return value === "—" || value === "nicht verfügbar" ? "—" : value;
  }

  isActive(entityId) {
    const value = String(this.state(entityId)).trim().toLowerCase();
    return value !== "" && ![
      "0",
      "aus",
      "off",
      "sperre",
      "unavailable",
      "unknown",
      "nicht verfügbar",
      "—",
    ].includes(value);
  }

  numericState(entityId) {
    const value = String(this.state(entityId)).replace(",", ".").match(/-?\d+(?:\.\d+)?/);
    return value ? Number(value[0]) : 0;
  }

  openMoreInfo(entityId) {
    if (!entityId) return;
    const state = this._hass?.states?.[entityId];
    if (state?.attributes?.schedule_type === "timeslots") {
      this.openScheduleEditor(entityId);
      return;
    }
    this.dispatchEvent(
      new CustomEvent("hass-more-info", {
        detail: { entityId },
        bubbles: true,
        composed: true,
      }),
    );
  }

  openScheduleEditor(entityId) {
    if (!entityId) return;
    const existing = this.shadowRoot.querySelector(".schedule-editor-dialog");
    if (existing) existing.remove();

    const state = this._hass.states[entityId];
    const friendlyName = state?.attributes?.friendly_name || "Zirkulationszeiten";
    const attributes = state?.attributes || {};
    const days = Array.isArray(attributes.days) ? attributes.days : [];
    const dayNames = {
      Monday: "Montag",
      Tuesday: "Dienstag",
      Wednesday: "Mittwoch",
      Thursday: "Donnerstag",
      Friday: "Freitag",
      Saturday: "Samstag",
      Sunday: "Sonntag",
    };
    const firstDay = days[0] || "";
    const slots = this.getScheduleSlots(entityId, firstDay);
    const dialog = document.createElement("div");
    dialog.className = "schedule-editor-dialog";
    dialog.innerHTML = `
      <style>
        .schedule-editor-backdrop {
          position: absolute;
          inset: 0;
          z-index: 20;
          display: flex;
          align-items: center;
          justify-content: center;
          padding: 16px;
          box-sizing: border-box;
          background: rgba(0, 0, 0, 0.42);
        }
        .schedule-editor {
          width: min(440px, 100%);
          border-radius: 12px;
          background: var(--ha-card-background, var(--card-background-color));
          color: var(--primary-text-color);
          box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
        }
        .schedule-editor-header {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 12px;
          padding: 16px 18px 10px;
        }
        .schedule-editor-header strong { font-size: 18px; }
        .schedule-close, .schedule-save {
          border: 0;
          border-radius: 4px;
          min-height: 36px;
          cursor: pointer;
        }
        .schedule-close {
          background: transparent;
          color: var(--primary-text-color);
          min-width: 36px;
        }
        .schedule-editor-body {
          display: grid;
          gap: 10px;
          padding: 8px 18px 18px;
        }
        .schedule-row {
          display: grid;
          grid-template-columns: 74px 1fr 18px 1fr;
          align-items: center;
          gap: 8px;
        }
        .schedule-row input {
          width: 100%;
          min-height: 40px;
          box-sizing: border-box;
          border: 1px solid var(--divider-color);
          border-radius: 4px;
          background: var(--card-background-color);
          color: var(--primary-text-color);
          padding: 8px;
        }
        .schedule-day select {
          width: 100%;
          min-height: 40px;
          box-sizing: border-box;
          border: 1px solid var(--divider-color);
          border-radius: 4px;
          background: var(--card-background-color);
          color: var(--primary-text-color);
          padding: 8px;
        }
        .schedule-actions {
          display: flex;
          align-items: center;
          justify-content: flex-end;
          gap: 10px;
          margin-top: 6px;
        }
        .schedule-save {
          background: var(--primary-color);
          color: var(--text-primary-color, white);
          padding: 8px 16px;
        }
        .schedule-status {
          min-height: 18px;
          color: var(--secondary-text-color);
          font-size: 13px;
        }
        @media (max-width: 700px) {
          .schedule-row { grid-template-columns: 58px 1fr 12px 1fr; }
        }
      </style>
      <div class="schedule-editor-backdrop">
        <div class="schedule-editor" role="dialog" aria-modal="true"
             aria-label="${this.escapeHtml(friendlyName)}">
          <div class="schedule-editor-header">
            <strong>${this.escapeHtml(friendlyName)}</strong>
            <button class="schedule-close" type="button" aria-label="Schliessen">x</button>
          </div>
          <div class="schedule-editor-body">
            ${days.length ? `
              <div class="schedule-day">
                <label for="schedule-day">Wochentag</label>
                <select id="schedule-day">
                  ${days.map((day, index) =>
                    `<option value="${index}" data-day="${day}">
                      ${dayNames[day] || day}
                    </option>`
                  ).join("")}
                </select>
              </div>
            ` : ""}
            ${slots.map((slot, index) => `
              <div class="schedule-row">
                <label for="schedule-${index}">Bereich ${index + 1}</label>
                <input id="schedule-${index}" type="time"
                       value="${slot.start === "00:00" ? "" : this.escapeHtml(slot.start)}">
                <span aria-hidden="true">-</span>
                <input id="schedule-end-${index}" type="time"
                       value="${slot.end === "00:00" ? "" : this.escapeHtml(slot.end)}">
              </div>
            `).join("")}
            <div class="schedule-status"></div>
            <div class="schedule-actions">
              <button class="schedule-save" type="button">Speichern</button>
            </div>
          </div>
        </div>
      </div>
    `;
    this.shadowRoot.append(dialog);

    const close = () => {
      dialog.remove();
      this.render();
    };
    dialog.querySelector(".schedule-close").addEventListener("click", close);
    dialog.querySelector(".schedule-editor-backdrop").addEventListener("click", (event) => {
      if (event.target === event.currentTarget) close();
    });

    const daySelect = dialog.querySelector("#schedule-day");
    if (daySelect) {
      daySelect.addEventListener("change", (event) => {
        const selectedOption = event.target.selectedOptions[0];
        const dayName = selectedOption?.dataset?.day || "";
        const daySlots = this.getScheduleSlots(entityId, dayName);
        for (let index = 0; index < 3; index++) {
          const slot = daySlots[index];
          dialog.querySelector(`#schedule-${index}`).value =
            slot.start === "00:00" ? "" : slot.start;
          dialog.querySelector(`#schedule-end-${index}`).value =
            slot.end === "00:00" ? "" : slot.end;
        }
      });
    }

    dialog.querySelector(".schedule-save").addEventListener("click", async (event) => {
      const button = event.currentTarget;
      button.disabled = true;
      const status = dialog.querySelector(".schedule-status");
      status.textContent = "";
      const editedSlots = [];

      for (let index = 0; index < 3; index++) {
        const start = dialog.querySelector(`#schedule-${index}`).value;
        const end = dialog.querySelector(`#schedule-end-${index}`).value;
        if (!start && !end) {
          editedSlots.push({ start: "00:00", end: "00:00" });
          continue;
        }
        if (!start || !end) {
          status.textContent = "Bitte Start und Ende des Bereichs angeben.";
          button.disabled = false;
          return;
        }
        editedSlots.push({ start, end });
      }

      try {
        const serviceData = {
          entity_id: entityId,
          slots: editedSlots,
        };
        if (daySelect) {
          serviceData.day = Number(daySelect.value);
        }
        await this._hass.callService("schneid_mr12", "set_timeslots", serviceData);
        status.textContent = "Zeitplan gespeichert.";
        window.setTimeout(close, 500);
      } catch (err) {
        status.textContent = err?.message || "Speichern fehlgeschlagen.";
        button.disabled = false;
      }
    });
  }

  escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }

  render() {
    if (!this._hass || !this._config.entities) return;

    const circuits = Array.isArray(this._config.heating_circuits)
      ? this._config.heating_circuits
      : [];
    const count = Math.max(
      1,
      Math.min(6, Number(this._config.heating_circuit_count || 1)),
    );
    const enabledCircuits = circuits
      .slice(0, count)
      .map((circuit, index) => ({ circuit, index }))
      .filter(({ circuit }) => circuit.enabled !== false);

    const boilerEnabled = this._config.boiler.enabled !== false;
    const circulationEnabled = this._config.boiler.circulation_enabled !== false;
    const circulationActive = circulationEnabled &&
      this.isActive(this._config.entities.circulation);
    const consumerCount = enabledCircuits.length + (boilerEnabled ? 1 : 0);
    const viewWidth = Math.max(1030, 520 + consumerCount * 240 + 30);
    const consumerWidth = 220;
    const consumers = this.buildConsumers(
      enabledCircuits,
      boilerEnabled,
      circulationEnabled,
      circulationActive,
      consumerWidth,
    );
    const supplyEnd = consumerCount
      ? Number((
        consumers.startX + (consumerCount - 1) *
          (consumerWidth + consumers.gap) - 8.39266
      ).toFixed(5))
      : null;

    this.shadowRoot.innerHTML = `
      <style>
        :host {
          display: block;
          position: relative;
          --mr12-supply: #c0392b;
          --mr12-return: #176b87;
          --mr12-border: #526875;
          --mr12-text: #1b2730;
          --mr12-muted: #455a64;
          --mr12-active: #167a3d;
        }
        ha-card { overflow: hidden; background: var(--ha-card-background); }
        .card-header {
          display: flex;
          align-items: baseline;
          justify-content: space-between;
          gap: 16px;
          padding: 14px 18px 8px;
          border-bottom: 1px solid var(--divider-color);
        }
        .title { font-size: 18px; font-weight: 700; }
        .header-status {
          color: var(--secondary-text-color);
          font-size: 12px;
        }
        .scheme {
          width: 100%;
          min-height: 390px;
          box-sizing: border-box;
          padding: 12px 18px 18px;
          overflow-x: auto;
          overflow-y: auto;
          -webkit-overflow-scrolling: touch;
          overscroll-behavior: contain;
          touch-action: pan-x pan-y;
        }
        svg {
          display: block;
          width: max(100%, ${viewWidth}px);
          height: 560px;
        }
        .frame {
          fill: #fff;
          stroke: #9aaab3;
          stroke-width: 1.5;
        }
        .equipment-frame {
          fill: #fff;
          stroke: var(--mr12-border);
          stroke-width: 2;
        }
        .supply {
          fill: none;
          stroke: var(--mr12-supply);
          stroke-width: 5.6;
          stroke-linecap: round;
          stroke-linejoin: round;
        }
        .return {
          fill: none;
          stroke: var(--mr12-return);
          stroke-width: 5.6;
          stroke-linecap: round;
          stroke-linejoin: round;
        }
        .neutral {
          fill: none;
          stroke: #607d8b;
          stroke-width: 5;
          stroke-linecap: round;
          stroke-linejoin: round;
        }
        .pipe-muted { opacity: .38; }
        .pump-active { fill: var(--mr12-active); stroke: #105b2d; stroke-width: 2; }
        .pump-off { fill: #f2f5f6; stroke: var(--mr12-border); stroke-width: 2; }
        .pid-open { fill: var(--mr12-active); stroke: #105b2d; }
        .pid-closed { fill: #f2f5f6; stroke: var(--mr12-border); }
        .pid-line { stroke: #40545f; stroke-width: 3; fill: none; }
        .pump-blade { fill: #fff; stroke: #105b2d; stroke-width: 1.5; }
        .pump-blade-off { fill: #526875; stroke: #354852; stroke-width: 1.5; }
        .mixer-left { transform: rotate(-35deg); transform-origin: center; }
        .mixer-right { transform: rotate(35deg); transform-origin: center; }
        .mixer-center { transform: rotate(0deg); transform-origin: center; }
        .equipment {
          fill: #f7f9fa;
          stroke: var(--mr12-border);
          stroke-width: 2;
        }
        .heat-exchanger-fill { fill: url(#heat-exchanger-gradient); }
        .storage-fill { fill: url(#storage-gradient); }
        .label {
          fill: var(--mr12-text);
          font: 700 15px sans-serif;
        }
        .small {
          fill: var(--mr12-muted);
          font: 12px sans-serif;
        }
        .value {
          fill: var(--mr12-text);
          font: 700 14px sans-serif;
        }
        .pipe-label {
          fill: var(--mr12-muted);
          font: 700 11px sans-serif;
          letter-spacing: .7px;
        }
        .metric-label {
          fill: var(--mr12-muted);
          font: 10px sans-serif;
        }
        [data-entity-id] { cursor: pointer; }
        [data-entity-id]:hover {
          filter: brightness(1.05);
          outline: none;
        }
        [data-schedule-id] { cursor: pointer; }
        [data-schedule-id]:hover rect {
          fill-opacity: 0.22;
        }
        @media (max-width: 700px) {
          .scheme { min-height: 300px; padding: 8px; }
          .header-status { display: none; }
        }
      </style>

      <ha-card>
        <div class="card-header">
          <div class="title">${this.escapeHtml(this._config.title)}</div>
          <div class="header-status">
            Aussen ${this.escapeHtml(this.formatValue(this._config.entities.outside, "°C"))}
            &nbsp;·&nbsp;
            Betrieb ${this.escapeHtml(this.entityState("operating"))}
          </div>
        </div>
        <div class="scheme">
          <svg viewBox="0 0 ${viewWidth} 560"
               role="img"
               aria-label="Hydraulisches Schema mit Wärmequelle und Verbrauchern">
            <defs>
              <marker id="arrow-supply" markerWidth="11" markerHeight="11"
                      viewBox="0 0 11 11" refX="10" refY="5.5"
                      orient="auto" markerUnits="userSpaceOnUse">
                <path d="M0,0 L11,5.5 L0,11 z" fill="#c0392b"/>
              </marker>
              <marker id="arrow-supply-left" markerWidth="11" markerHeight="11"
                      viewBox="0 0 11 11" refX="0" refY="5.5"
                      orient="auto" markerUnits="userSpaceOnUse">
                <path d="M0,0 L11,5.5 L0,11 z" fill="#c0392b"/>
              </marker>
              <marker id="arrow-return" markerWidth="11" markerHeight="11"
                      viewBox="0 0 11 11" refX="10" refY="5.5"
                      orient="auto" markerUnits="userSpaceOnUse">
                <path d="M0,0 L11,5.5 L0,11 z" fill="#176b87"/>
              </marker>
              <linearGradient id="heat-exchanger-gradient"
                              x1="0%" y1="100%" x2="100%" y2="0%">
                <stop offset="0%" stop-color="#8ec5d5"/>
                <stop offset="100%" stop-color="#e58e83"/>
              </linearGradient>
              <linearGradient id="storage-gradient"
                              x1="0%" y1="100%" x2="0%" y2="0%">
                <stop offset="0%" stop-color="#8ec5d5"/>
                <stop offset="100%" stop-color="#e58e83"/>
              </linearGradient>
            </defs>

            ${this.buildSource()}
            ${this.buildHeatMeter()}
            ${this.buildSupplyHeader(supplyEnd)}
            ${consumers.markup}
          </svg>
        </div>
      </ha-card>
    `;

    this.shadowRoot.querySelectorAll("[data-entity-id]").forEach((element) => {
      element.addEventListener("click", (event) => {
        event.preventDefault();
        event.stopPropagation();
        this.openMoreInfo(element.dataset.entityId);
      });
    });
    this.shadowRoot.querySelectorAll("[data-schedule-id]").forEach((element) => {
      element.addEventListener("click", (event) => {
        event.preventDefault();
        event.stopPropagation();
        this.openScheduleEditor(element.dataset.scheduleId);
      });
    });

    const scheme = this.shadowRoot.querySelector(".scheme");
    if (scheme) {
      scheme.scrollLeft = this._schemeScrollLeft;
      scheme.scrollTop = this._schemeScrollTop;
      scheme.addEventListener("scroll", () => {
        this._schemeScrollLeft = scheme.scrollLeft;
        this._schemeScrollTop = scheme.scrollTop;
      }, { passive: true });
      window.requestAnimationFrame(() => {
        scheme.scrollLeft = this._schemeScrollLeft;
        scheme.scrollTop = this._schemeScrollTop;
        window.scrollTo({
          left: this._pageScrollLeft,
          top: this._pageScrollTop,
          behavior: "auto",
        });
      });
    }
  }

  buildSource() {
    const valveEntity = this._config.entities.valve;
    const flowEntity = this._config.entities.primaryFlow;
    const primaryFlowTemperatureEntity =
      this._config.entities.heatMeterFlowTemperature;
    const returnEntity = this._config.entities.primaryReturn;
    const secondaryFlowEntity = this._config.entities.secondaryFlow;
    const secondaryReturnEntity = this._config.entities.secondaryReturn;
    const setpointEntity = this._config.entities.secondarySetpoint;
    const operatingEntity = this._config.entities.operating;
    const operatingModeEntity = this._config.entities.operatingModeSelect;
    const selectedMode = this.state(operatingModeEntity);
    const operatingDisplay = [
      "—",
      "nicht verfügbar",
      "unknown",
      "unavailable",
      "",
    ].includes(selectedMode)
      ? this.formatStatus(operatingEntity)
      : selectedMode;
    const valveOpen = this.numericState(valveEntity) > 0;
    const valveClass = valveOpen ? "pid-open" : "pid-closed";

    return `
      <g id="frame-heat-source">
        <rect x="23.827692" y="69.82769" width="294.33472" height="260.3446"
              rx="8.2139921" class="equipment-frame"/>
        <text x="171" y="102" text-anchor="middle" class="label">
          ${this.escapeHtml(this._config.heat_source_name || "Fernwärme-Übergabe")}
        </text>
        <line x1="44" y1="116" x2="298" y2="116"
              stroke="var(--divider-color)" stroke-width="1"/>
      </g>

      <path d="M12.819646 180 H237.72063" class="supply"
            marker-start="url(#arrow-supply-left)"/>
      <path d="M143.11049 280 H9.7891399" class="return"
            marker-end="url(#arrow-return)"/>
      <g data-entity-id="${this.escapeHtml(valveEntity)}"
         transform="translate(-24.981411 0.69392813)">
        <path d="M110 180 L130 165 L130 195 Z M150 180 L130 165 L130 195 Z"
              class="${valveClass}" stroke-width="3"/>
        <line x1="130" y1="165" x2="130" y2="151" class="pid-line"/>
        <rect x="119" y="137" width="22" height="14" rx="2" class="equipment"/>
      </g>
      <g id="heat-exchanger" aria-label="Wärmetauscher">
        <rect x="145" y="145" width="100" height="150" rx="5"
              class="equipment heat-exchanger-fill"/>
        <path d="M153 156 L237 180 M153 181 L237 205 M153 206 L237 230
                 M153 231 L237 255 M153 256 L237 280"
              fill="none" stroke="#526875" stroke-width="2"/>
      </g>
      <g data-entity-id="${this.escapeHtml(operatingModeEntity || operatingEntity)}">
        <text x="171" y="318" text-anchor="middle" class="small">
          Betriebsart: ${this.escapeHtml(operatingDisplay)}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(secondaryReturnEntity)}">
        <path d="M323.881 280 H245" class="return"
              marker-end="url(#arrow-return)"/>
      </g>
      <g data-entity-id="${this.escapeHtml(flowEntity)}">
        <text x="53.827692" y="200" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatValue(flowEntity, "l/h"))}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(primaryFlowTemperatureEntity)}"
         aria-label="Primärvorlauftemperatur">
        <text x="53.827692" y="160" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatValue(primaryFlowTemperatureEntity, "°C"))}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(valveEntity)}">
        <text x="104.32465" y="211.07932" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatValue(valveEntity, "%"))}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(returnEntity)}">
        <text x="53.827692" y="260" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatValue(returnEntity, "°C"))}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(secondaryFlowEntity)}">
        <text x="288.162412" y="140" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatValue(secondaryFlowEntity, "°C"))}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(setpointEntity)}">
        <text x="288.162412" y="160" text-anchor="middle" class="small">
          Soll ${this.escapeHtml(this.formatValue(setpointEntity, "°C"))}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(secondaryReturnEntity)}">
        <text x="288.162412" y="260" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatValue(secondaryReturnEntity, "°C"))}
        </text>
      </g>
    `;
  }

  buildHeatMeter() {
    const metrics = [
      { entity: "heatEnergy", label: "Energie", unit: "kWh" },
      { entity: "heatVolume", label: "Volumen", unit: "l" },
      { entity: "heatPower", label: "Leistung", unit: "W" },
      { entity: "heatFlow", label: "Durchfluss", unit: "l/h" },
      { entity: "heatManufacturer", label: "Hersteller-ID", unit: "" },
      { entity: "heatMeterFlowTemperature", label: "Vorlauf", unit: "°C" },
      { entity: "heatMeterReturnTemperature", label: "Rücklauf", unit: "°C" },
      { entity: "heatMeterSpread", label: "Spreizung", unit: "°C" },
    ];
    const metricMarkup = metrics.map((metric, index) => {
      const column = Math.floor(index / 4);
      const row = index % 4;
      const x = column === 0 ? 36 : 182;
      const y = 384 + row * 32;
      const entityId = this._config.entities[metric.entity];
      return `
        <g data-entity-id="${this.escapeHtml(entityId)}">
          <text x="${x}" y="${y}" class="metric-label">
            ${this.escapeHtml(metric.label)}
          </text>
          <text x="${x}" y="${y + 16}" class="value">
            ${this.escapeHtml(this.formatValue(entityId, metric.unit))}
          </text>
        </g>
      `;
    }).join("");

    return `
      <g id="frame-heat-meter">
        <rect x="23.827692" y="330.17229" width="294.33472" height="194"
              rx="8.2139921" class="equipment-frame"/>
        <text x="171" y="356" text-anchor="middle" class="label">
          Wärmemengenzähler
        </text>
        <line x1="44" y1="368" x2="298" y2="368"
              stroke="var(--divider-color)" stroke-width="1"/>
      </g>
      ${metricMarkup}
    `;
  }

  buildSupplyHeader(supplyEnd) {
    if (supplyEnd === null) return "";
    return `
      <g>
        <path d="M243.89331 180 H${supplyEnd}" class="supply"/>
      </g>
    `;
  }

  buildConsumers(
    enabledCircuits,
    boilerEnabled,
    circulationEnabled,
    circulationActive,
    consumerWidth,
  ) {
    const gap = 20;
    const startX = 364.68402;
    const parts = [];
    let position = 0;
    if (boilerEnabled) {
      const x = startX + position * (consumerWidth + gap);
      parts.push(this.buildBoiler(x, consumerWidth, circulationEnabled, circulationActive));
      position += 1;
    }
    enabledCircuits.forEach(({ circuit, index }) => {
      const x = startX + position * (consumerWidth + gap);
      parts.push(this.buildCircuit(circuit, index, x, consumerWidth));
      position += 1;
    });
    return { startX, gap, markup: parts.join("") };
  }

  buildBoiler(x, width, circulationEnabled, circulationActive) {
    const boiler = this._config.boiler;
    const storageEntity = boiler.entities.storage;
    const setpointEntity = boiler.entities.setpoint;
    const pumpEntity = boiler.entities.charge_pump;
    const circulationEntity = boiler.entities.circulation_pump;
    const scheduleEntity = this.findScheduleEntity("zirkulationszeiten");
    const chargeScheduleEntity = this.findScheduleEntity("boiler_charge_times");
    const pumpActive = this.isActive(pumpEntity);
    const pumpX = x + 65;
    const pumpY = 381.3878563;
    const circulationX = x + 65;
    const circulationY = 479.3878563;
    const xOffset = x - 364.68402;

    return `
      <g transform="translate(0 -83)">
      <rect x="${x}" y="271.38785" width="${width}" height="252" rx="12"
            class="equipment-frame"/>
      <text x="${x + width / 2}" y="298.38785" text-anchor="middle" class="label">
        ${this.escapeHtml(boiler.name || "Brauchwasserspeicher")}
      </text>
      <line x1="${x + 16}" y1="309.38785" x2="${x + width - 16}" y2="309.38785"
            stroke="var(--divider-color)" stroke-width="1"/>

      <path d="M${x - 8.39266} 263 V383.22048 H${x + 115.18724}"
            class="supply"/>
      <g data-entity-id="${this.escapeHtml(pumpEntity)}">
        <circle cx="${pumpX}" cy="${pumpY}" r="22"
                class="${pumpActive ? "pump-active" : "pump-off"}"/>
        <path d="M${pumpX - 7} ${pumpY - 11} L${pumpX + 11} ${pumpY}
                 L${pumpX - 7} ${pumpY + 11} Z"
              class="${pumpActive ? "pump-blade" : "pump-blade-off"}"/>
        <text x="${x + 62.22431}" y="351.91324" text-anchor="middle" class="small">
          Boilerladepumpe
        </text>
        <text x="${x + 62.91821}" y="415.01859" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatStatus(pumpEntity))}
        </text>
      </g>
      ${chargeScheduleEntity ? `
        <g data-schedule-id="${this.escapeHtml(chargeScheduleEntity)}" role="button"
           aria-label="Boilerladezeiten bearbeiten">
          <rect x="${x + 16}" y="530.38785" width="${width - 32}" height="26"
                rx="6" fill="var(--primary-color)" fill-opacity="0.12"
                stroke="var(--primary-color)" stroke-width="1"/>
          <text x="${x + width / 2}" y="547.38785" text-anchor="middle"
                class="small" fill="var(--primary-color)">
            Boilerladezeiten bearbeiten
          </text>
        </g>
      ` : ""}

      <g data-entity-id="${this.escapeHtml(storageEntity)}">
        <path d="M${479.87126 + xOffset} 355.56216
                 Q${479.87126 + xOffset} 338.57511 ${495.80317 + xOffset} 338.57511
                 H${551.56485 + xOffset}
                 Q${567.49676 + xOffset} 338.57511 ${567.49676 + xOffset} 355.56216
                 V497.12092
                 Q${567.49676 + xOffset} 516.93915 ${551.56485 + xOffset} 516.93915
                 H${495.80317 + xOffset}
                 Q${479.87126 + xOffset} 516.93915 ${479.87126 + xOffset} 497.12092 Z"
              class="equipment storage-fill"/>
      </g>
      <g data-entity-id="${this.escapeHtml(setpointEntity)}">
        <text x="${x + 159}" y="454.38785" text-anchor="middle" class="small">
          Soll ${this.escapeHtml(this.formatValue(setpointEntity, "°C"))}
        </text>
      </g>
      ${scheduleEntity ? `
        <g data-schedule-id="${this.escapeHtml(scheduleEntity)}" role="button"
           aria-label="Zirkulationszeiten bearbeiten">
          <rect x="${x + 16}" y="562.38785" width="${width - 32}" height="26"
                rx="6" fill="var(--primary-color)" fill-opacity="0.12"
                stroke="var(--primary-color)" stroke-width="1"/>
          <text x="${x + width / 2}" y="579.38785" text-anchor="middle"
                class="small" fill="var(--primary-color)">
            Zirkulationszeiten bearbeiten
          </text>
        </g>
      ` : ""}

      ${circulationEnabled ? `
        <path d="M${circulationX - 45} ${circulationY} H${circulationX - 22}"
              class="return"/>
        <path d="M${circulationX + 22} ${circulationY} H${circulationX + 47}"
              class="return"
              marker-end="url(#arrow-return)"/>
        <g data-entity-id="${this.escapeHtml(circulationEntity)}">
          <circle cx="${circulationX}" cy="${circulationY}" r="21"
                  class="${circulationActive ? "pump-active" : "pump-off"}"/>
          <path d="M${circulationX - 7} ${circulationY - 10} L${circulationX + 10} ${circulationY}
                   L${circulationX - 7} ${circulationY + 10} Z"
                class="${circulationActive ? "pump-blade" : "pump-blade-off"}"/>
          <text x="${x + 65}" y="513.38786" text-anchor="middle" class="small">
            Zirkulation ${this.escapeHtml(this.formatStatus(circulationEntity))}
          </text>
        </g>
      ` : ""}
      <g data-entity-id="${this.escapeHtml(storageEntity)}">
        <text x="${x + 159}" y="414.38785" text-anchor="middle" class="small">Speicher</text>
        <text x="${x + 159}" y="434.38785" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatValue(storageEntity, "°C"))}
        </text>
      </g>
      </g>
    `;
  }

  buildCircuit(circuit, index, x, width) {
    const pumpActive = this.isActive(circuit.pump);
    const mixerValue = String(this.state(circuit.mixer)).trim().toLowerCase();
    const mixerOpen = mixerValue.includes("auf");
    const mixerClass = mixerOpen ? "pid-open" : "pid-closed";
    const scheduleEntity = this.findScheduleEntity(`heating_times_${index + 1}`);
    const valveX = x + 55;
    const valveY = 376.3878563;
    const pumpX = x + 145;
    const radiatorX = x + 192;

    return `
      <g transform="translate(0 -83)">
      <rect x="${x}" y="271.38785" width="${width}" height="252" rx="12"
            class="equipment-frame"/>
      <text x="${x + width / 2}" y="298.38785" text-anchor="middle" class="label">
        ${this.escapeHtml(circuit.name || `Heizkreis ${index + 1}`)}
      </text>
      <line x1="${x + 16}" y1="309.38785" x2="${x + 204}" y2="309.38785"
            stroke="var(--divider-color)" stroke-width="1"/>
      <path d="M${x - 8.39266} 263 V375.35498 H${x + 124}"
            class="supply" marker-end="url(#arrow-supply)"/>
      <path d="M${x + 166} 375.35498 H${x + 188}"
            class="supply" marker-end="url(#arrow-supply)"/>
      <g data-entity-id="${this.escapeHtml(circuit.mixer)}">
        <path d="M${valveX - 20} ${valveY - 14} L${valveX} ${valveY} L${valveX - 20} ${valveY + 14} Z
                 M${valveX + 20} ${valveY - 14} L${valveX} ${valveY} L${valveX + 20} ${valveY + 14} Z"
              class="${mixerClass}" stroke-width="2.5"/>
        <line x1="${valveX}" y1="${valveY - 1}" x2="${valveX}" y2="${valveY - 27}"
              class="pid-line"/>
        <rect x="${valveX - 10}" y="${valveY - 41}" width="20" height="14"
              rx="2" class="equipment"/>
        <text x="${valveX}" y="422.3878563" text-anchor="middle" class="small">Mischer</text>
        <text x="${valveX}" y="440.3878563" text-anchor="middle" class="small">
          ${this.escapeHtml(this.formatStatus(circuit.mixer))}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(circuit.pump)}">
        <circle cx="${pumpX}" cy="${valveY}" r="21"
                class="${pumpActive ? "pump-active" : "pump-off"}"/>
        <path d="M${pumpX - 7} ${valveY - 11} L${pumpX + 11} ${valveY}
                 L${pumpX - 7} ${valveY + 11} Z"
              class="${pumpActive ? "pump-blade" : "pump-blade-off"}"/>
        <text x="${pumpX}" y="422.3878563" text-anchor="middle" class="small">Heizkreispumpe</text>
        <text x="${pumpX}" y="440.3878563" text-anchor="middle" class="value">
          ${this.escapeHtml(this.formatStatus(circuit.pump))}
        </text>
      </g>
      <g aria-label="Heizkreisverbraucher">
        <path d="M${radiatorX} ${valveY - 22} V${valveY + 22}
                 M${radiatorX + 8} ${valveY - 22} V${valveY + 22}
                 M${radiatorX + 16} ${valveY - 22} V${valveY + 22}"
              class="pid-line"/>
        <line x1="${radiatorX - 4}" y1="${valveY - 22}" x2="${radiatorX + 20}" y2="${valveY - 22}"
              class="pid-line"/>
        <line x1="${radiatorX - 4}" y1="${valveY + 22}" x2="${radiatorX + 20}" y2="${valveY + 22}"
              class="pid-line"/>
      </g>
      <g data-entity-id="${this.escapeHtml(circuit.flow)}">
        <text x="${x + width / 2}" y="486.38785" text-anchor="middle" class="value">
          Ist ${this.escapeHtml(this.formatValue(circuit.flow, "°C"))}
        </text>
      </g>
      <g data-entity-id="${this.escapeHtml(circuit.setpoint)}">
        <text x="${x + width / 2}" y="509.38785" text-anchor="middle" class="small">
          Soll ${this.escapeHtml(this.formatValue(circuit.setpoint, "°C"))}
        </text>
      </g>
      ${scheduleEntity ? `
        <g data-schedule-id="${this.escapeHtml(scheduleEntity)}" role="button"
           aria-label="Heizzeiten bearbeiten">
          <rect x="${x + 16}" y="530.38785" width="${width - 32}" height="26"
                rx="6" fill="var(--primary-color)" fill-opacity="0.12"
                stroke="var(--primary-color)" stroke-width="1"/>
          <text x="${x + width / 2}" y="547.38785" text-anchor="middle"
                class="small" fill="var(--primary-color)">
            Heizzeiten bearbeiten
          </text>
        </g>
      ` : ""}
      </g>
    `;
  }
}

class SchneidMr12HydraulicsEditor extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._config = this.createDefaultEditorConfig();
    this._rendered = false;
  }

  createDefaultEditorConfig() {
    return {
      type: "custom:schneid-mr12-hydraulics",
      title: "Fernwärme Hydraulik",
      heat_source_name: "Fernwärme-Übergabe",
      boiler_enabled: true,
      circulation_enabled: true,
      boiler: {
        ...SchneidMr12HydraulicsCard.DEFAULT_BOILER,
        entities: { ...SchneidMr12HydraulicsCard.DEFAULT_BOILER.entities },
      },
      heating_circuit_count: 1,
      entities: { ...SchneidMr12HydraulicsCard.DEFAULT_ENTITIES },
      heating_circuits: [
        ...SchneidMr12HydraulicsCard.DEFAULT_HEATING_CIRCUITS,
      ],
    };
  }

  setConfig(config) {
    const safeConfig = config || {};
    const rawBoiler = safeConfig.boiler || {};
    const rawBoilerEntities = rawBoiler.entities || {};
    const boilerDefaults = SchneidMr12HydraulicsCard.DEFAULT_BOILER;
    const boiler = {
      ...boilerDefaults,
      ...rawBoiler,
      name: rawBoiler.name ?? safeConfig.boiler_name ?? boilerDefaults.name,
      enabled: rawBoiler.enabled ?? (safeConfig.boiler_enabled !== false),
      circulation_enabled: rawBoiler.circulation_enabled ??
        (safeConfig.circulation_enabled !== false),
      entities: {
        storage: rawBoilerEntities.storage ?? safeConfig.entities?.storage ??
          boilerDefaults.entities.storage,
        setpoint: rawBoilerEntities.setpoint ??
          safeConfig.entities?.storageSetpoint ?? boilerDefaults.entities.setpoint,
        charge_pump: rawBoilerEntities.charge_pump ??
          safeConfig.entities?.boilerCharge ?? boilerDefaults.entities.charge_pump,
        circulation_pump: rawBoilerEntities.circulation_pump ??
          safeConfig.entities?.circulation ?? boilerDefaults.entities.circulation_pump,
         circulation_schedule: rawBoilerEntities.circulation_schedule ??
           safeConfig.entities?.circulationSchedule ??
           boilerDefaults.entities.circulation_schedule,
         charge_schedule: rawBoilerEntities.charge_schedule ??
           safeConfig.entities?.boilerChargeSchedule ??
           boilerDefaults.entities.charge_schedule,
      },
    };
    const entities = {
      ...SchneidMr12HydraulicsCard.DEFAULT_ENTITIES,
      ...(safeConfig.entities || {}),
      storage: boiler.entities.storage,
      storageSetpoint: boiler.entities.setpoint,
      boilerCharge: boiler.entities.charge_pump,
      circulation: boiler.entities.circulation_pump,
      circulationSchedule: boiler.entities.circulation_schedule,
      boilerChargeSchedule: boiler.entities.charge_schedule,
    };
    const baseCircuits = Array.isArray(safeConfig.heating_circuits)
      ? safeConfig.heating_circuits
      : [];
    const circuits = Array.from({ length: 6 }, (_, index) => {
      if (baseCircuits[index]) {
        return {
          ...baseCircuits[index],
          name: baseCircuits[index].name || `Heizkreis ${index + 1}`,
        };
      }
      if (index === 0) {
        return {
          enabled: true,
          name: "Heizkreis 1",
          pump: safeConfig.entities?.heatingPump ||
            "sensor.mr12_heating_circuit_1_pump_status",
          mixer: safeConfig.entities?.heatingMixer ||
            "sensor.mr12_heating_circuit_1_mixer_status",
          flow: safeConfig.entities?.heatingFlow ||
            "sensor.mr12_heating_circuit_1_flow_temperature",
          setpoint: safeConfig.entities?.heatingSetpoint ||
            "sensor.mr12_heating_circuit_1_setpoint_temperature",
          schedule: safeConfig.entities?.heatingSchedule1 || "",
        };
      }
      return {
        enabled: false,
        name: `Heizkreis ${index + 1}`,
        pump: "",
        mixer: "",
        flow: "",
        setpoint: "",
        schedule: "",
      };
    });

    this._config = {
      ...this.createDefaultEditorConfig(),
      ...safeConfig,
      heat_source_name: safeConfig.heat_source_name ?? "Fernwärme-Übergabe",
      boiler,
      boiler_enabled: boiler.enabled,
      circulation_enabled: boiler.circulation_enabled,
      entities,
      heating_circuits: circuits,
    };
    if (this._hass && !this._rendered) {
      this.render();
    }
  }

  set hass(hass) {
    this._hass = hass;
    this.shadowRoot.querySelectorAll("ha-entity-picker").forEach((picker) => {
      picker.hass = hass;
    });
    if (this._config && !this._rendered) {
      this.render();
    }
  }

  updateConfig(patch) {
    this._config = { ...this._config, ...patch };
    this.dispatchEvent(
      new CustomEvent("config-changed", {
        detail: { config: this._config },
        bubbles: true,
        composed: true,
      }),
    );
  }

  updateCircuit(index, patch) {
    const circuits = Array.isArray(this._config.heating_circuits)
      ? [...this._config.heating_circuits]
      : [...SchneidMr12HydraulicsCard.DEFAULT_HEATING_CIRCUITS];
    circuits[index] = { ...(circuits[index] || {}), ...patch };
    this.updateConfig({ heating_circuits: circuits });
  }

  render() {
    if (!this._hass) return;
    this._rendered = true;

    const count = Math.max(
      1,
      Math.min(6, Number(this._config.heating_circuit_count || 1)),
    );

    this.shadowRoot.innerHTML = `
      <style>
        :host { display: block; }
        .editor { display: grid; gap: 14px; }
        .row { display: grid; gap: 10px; }
        .row.two { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        .row.three { grid-template-columns: repeat(3, minmax(0, 1fr)); }
        .field { min-width: 0; }
        label { display: block; margin-bottom: 6px; }
        input, select {
          width: 100%;
          box-sizing: border-box;
          min-height: 40px;
          border: 1px solid var(--divider-color);
          border-radius: 4px;
          background: var(--card-background-color);
          color: var(--primary-text-color);
          padding: 8px 12px;
        }
        ha-entity-picker { width: 100%; }
        .section {
          border: 1px solid var(--divider-color);
          border-radius: 10px;
          padding: 12px;
        }
        .check-row { display: flex; align-items: center; gap: 8px; }
        .check-row input { width: 18px; min-height: 18px; }
        @media (max-width: 700px) {
          .row.two, .row.three { grid-template-columns: 1fr; }
        }
      </style>

      <div class="editor">
        <div class="row">
          <label for="title">Kartentitel</label>
          <input id="title" type="text"
                 value="${this.escapeHtml(this._config.title || "")}">
        </div>

        <div class="row two">
          <div class="field">
            <label for="heat-source-name">Name der Wärmequelle</label>
            <input id="heat-source-name" type="text"
                   value="${this.escapeHtml(this._config.heat_source_name || "")}">
          </div>
          <div class="field">
            <label for="heating-count">Anzahl Heizkreise</label>
            <select id="heating-count">
              ${[1, 2, 3, 4, 5, 6].map((value) =>
                `<option value="${value}" ${value === count ? "selected" : ""}>${value}</option>`
              ).join("")}
            </select>
          </div>
        </div>

        <div id="source-entities"></div>
        <div id="heat-meter-entities"></div>
        <div id="boiler-editor"></div>
        <div id="circuit-grid"></div>
      </div>
    `;

    this.shadowRoot.getElementById("title").addEventListener("input", (event) => {
      this.updateConfig({ title: event.target.value });
    });
    this.shadowRoot.getElementById("heat-source-name").addEventListener("input", (event) => {
      this.updateConfig({ heat_source_name: event.target.value });
    });
    this.shadowRoot.getElementById("heating-count").addEventListener("change", (event) => {
      this.updateConfig({
        heating_circuit_count: Math.max(1, Math.min(6, Number(event.target.value))),
      });
      this.render();
    });

    this.renderSourceEditor();
    this.renderBoilerEditor();
    this.renderCircuitEditor(count);
  }

  updateBoiler(patch) {
    const boiler = {
      ...this._config.boiler,
      ...patch,
      entities: {
        ...this._config.boiler.entities,
        ...(patch.entities || {}),
      },
    };
    const entities = {
      ...this._config.entities,
      storage: boiler.entities.storage,
      storageSetpoint: boiler.entities.setpoint,
      boilerCharge: boiler.entities.charge_pump,
      circulation: boiler.entities.circulation_pump,
      circulationSchedule: boiler.entities.circulation_schedule,
    };
    this.updateConfig({
      boiler,
      boiler_enabled: boiler.enabled,
      circulation_enabled: boiler.circulation_enabled,
      entities,
    });
  }

  renderSourceEditor() {
    const sourceFields = [
      ["outside", "Aussentemperatur"],
      ["operating", "Betriebsart"],
      ["valve", "Fernwärmeventil"],
      ["primaryFlow", "Primärdurchfluss"],
      ["primaryReturn", "Primär-Rücklauf"],
      ["secondaryFlow", "Sekundär-Vorlauf"],
      ["secondaryReturn", "Sekundär-Rücklauf"],
      ["secondarySetpoint", "Vorlauf-Solltemperatur"],
    ];
    const meterFields = [
      ["heatEnergy", "Aktueller Zählerstand"],
      ["heatVolume", "Aktuelles Volumen"],
      ["heatPower", "Aktuelle Wärmeleistung"],
      ["heatFlow", "Aktueller Durchfluss"],
      ["heatManufacturer", "Hersteller-ID"],
      ["heatMeterFlowTemperature", "Wärmezähler Vorlauftemperatur"],
      ["heatMeterReturnTemperature", "Wärmezähler Rücklauftemperatur"],
      ["heatMeterSpread", "Wärmezähler Spreizung"],
    ];

    const container = this.shadowRoot.getElementById("source-entities");
    container.innerHTML = `
      <div class="section">
        <strong>Wärmequelle und Sekundärkreis</strong>
        <div class="row three" id="source-grid" style="margin-top:10px;"></div>
        <div class="row" id="operating-mode-control" style="margin-top:10px;"></div>
      </div>
    `;
    this.addEntityPickers(container.querySelector("#source-grid"), sourceFields);
    this.addEntityPickers(
      container.querySelector("#operating-mode-control"),
      [["operatingModeSelect", "Betriebsart-Umschaltung"]],
      ["select"],
    );

    const meterContainer = this.shadowRoot.getElementById("heat-meter-entities");
    meterContainer.innerHTML = `
      <div class="section">
        <strong>Wärmemengenzähler</strong>
        <div class="row three" id="heat-meter-grid" style="margin-top:10px;"></div>
      </div>
    `;
    this.addEntityPickers(
      meterContainer.querySelector("#heat-meter-grid"),
      meterFields,
    );
  }

  addEntityPickers(grid, fields, includeDomains = ["sensor"]) {
    for (const [key, label] of fields) {
      const picker = document.createElement("ha-entity-picker");
      picker.hass = this._hass;
      picker.label = label;
      picker.value = this._config.entities?.[key] || "";
      picker.includeDomains = includeDomains;
      picker.allowCustomEntity = true;
      picker.addEventListener("value-changed", (event) => {
        this._config.entities[key] = event.detail?.value || "";
        this.updateConfig({ entities: this._config.entities });
      });
      grid.append(picker);
    }
  }

  renderBoilerEditor() {
    const boiler = this._config.boiler;
    const container = this.shadowRoot.getElementById("boiler-editor");
    container.innerHTML = `
      <div class="section">
        <div class="row two">
          <div class="check-row">
            <input id="boiler-enabled" type="checkbox"
                   ${boiler.enabled !== false ? "checked" : ""}>
            <strong>Brauchwassererwärmung anzeigen</strong>
          </div>
          <div class="check-row">
            <input id="circulation-enabled" type="checkbox"
                   ${boiler.circulation_enabled !== false ? "checked" : ""}>
            <span>Zirkulationspumpe anzeigen</span>
          </div>
        </div>
        <div class="row" style="margin-top:10px;">
          <label for="boiler-name">Name des Brauchwasserspeichers</label>
          <input id="boiler-name" type="text"
                 value="${this.escapeHtml(boiler.name || "")}">
        </div>
        <div class="row two" id="boiler-fields" style="margin-top:10px;"></div>
      </div>
    `;

    container.querySelector("#boiler-enabled").addEventListener("change", (event) => {
      this.updateBoiler({ enabled: event.target.checked });
    });
    container.querySelector("#circulation-enabled").addEventListener("change", (event) => {
      this.updateBoiler({ circulation_enabled: event.target.checked });
    });
    container.querySelector("#boiler-name").addEventListener("input", (event) => {
      this.updateBoiler({ name: event.target.value });
    });

    const fields = [
      ["storage", "Speicher oben"],
      ["setpoint", "Speicher-Solltemperatur"],
      ["charge_pump", "Boilerladepumpe"],
      ["circulation_pump", "Zirkulationspumpe"],
      ["circulation_schedule", "Zirkulationszeiten"],
      ["charge_schedule", "Boilerladezeiten"],
    ];
    const grid = container.querySelector("#boiler-fields");
    for (const [field, label] of fields) {
      const picker = document.createElement("ha-entity-picker");
      picker.hass = this._hass;
      picker.label = `Brauchwassererwärmung: ${label}`;
      picker.value = boiler.entities[field] || "";
      picker.includeDomains = ["sensor"];
      picker.allowCustomEntity = true;
      picker.addEventListener("value-changed", (event) => {
        this.updateBoiler({
          entities: { [field]: event.detail?.value || "" },
        });
      });
      grid.append(picker);
    }
  }

  renderCircuitEditor(count) {
    const container = this.shadowRoot.getElementById("circuit-grid");
    container.innerHTML = "";
    const circuits = Array.isArray(this._config.heating_circuits)
      ? this._config.heating_circuits
      : [...SchneidMr12HydraulicsCard.DEFAULT_HEATING_CIRCUITS];
    this._config.heating_circuits = circuits;

    for (let index = 0; index < count; index++) {
      const circuit = circuits[index] || {
        enabled: true,
        name: `Heizkreis ${index + 1}`,
        pump: "",
        mixer: "",
        flow: "",
        setpoint: "",
        schedule: "",
      };
      const wrapper = document.createElement("div");
      wrapper.className = "section";
      wrapper.innerHTML = `
        <div class="check-row">
          <input type="checkbox" id="circuit-enabled-${index}"
                 ${circuit.enabled !== false ? "checked" : ""}>
          <strong id="circuit-title-${index}">
            ${this.escapeHtml(circuit.name || `Heizkreis ${index + 1}`)}
          </strong>
        </div>
        <div class="row" style="margin-top:10px;">
          <label for="circuit-name-${index}">Name des Heizkreises</label>
          <input id="circuit-name-${index}" type="text"
                 value="${this.escapeHtml(circuit.name || "")}">
        </div>
        <div class="row two" id="circuit-fields-${index}" style="margin-top:10px;"></div>
      `;
      container.append(wrapper);

      wrapper.querySelector(`#circuit-enabled-${index}`).addEventListener("change", (event) => {
        this.updateCircuit(index, { enabled: event.target.checked });
      });
      wrapper.querySelector(`#circuit-name-${index}`).addEventListener("input", (event) => {
        const name = event.target.value;
        this.updateCircuit(index, { name });
        wrapper.querySelector(`#circuit-title-${index}`).textContent =
          name || `Heizkreis ${index + 1}`;
      });

      const fields = [
        ["pump", "Pumpe"],
        ["mixer", "Mischer"],
        ["flow", "Vorlauftemperatur"],
        ["setpoint", "Solltemperatur"],
        ["schedule", "Heizzeiten"],
      ];
      const grid = wrapper.querySelector(`#circuit-fields-${index}`);
      for (const [field, label] of fields) {
        const picker = document.createElement("ha-entity-picker");
        picker.hass = this._hass;
        picker.label = `Heizkreis ${index + 1}: ${label}`;
        picker.value = circuit[field] || "";
        picker.includeDomains = ["sensor"];
        picker.allowCustomEntity = true;
        picker.addEventListener("value-changed", (event) => {
          this.updateCircuit(index, { [field]: event.detail?.value || "" });
        });
        grid.append(picker);
      }
    }
  }

  escapeHtml(value) {
    return String(value)
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;");
  }
}

customElements.define(
  "schneid-mr12-hydraulics-editor",
  SchneidMr12HydraulicsEditor,
);
customElements.define(
  "schneid-mr12-hydraulics",
  SchneidMr12HydraulicsCard,
);

window.customCards = window.customCards || [];
window.customCards.push({
  type: "schneid-mr12-hydraulics",
  name: "SCHNEID MR12 Industrie-Hydraulik",
  description: "Aufgeräumtes Hydraulikschema mit Wärmequelle, Speicher und Heizkreisen",
  preview: true,
  configurable: true,
});
