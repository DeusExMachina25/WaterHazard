/* WaterHazard design simulator, browser port of engineering/simulate.py.
 * Same 5-minute step, same equations, same assumptions (read from params.js).
 * sim/test_model.cjs checks it reproduces sim/reference.json, which the Python writes.
 * Design estimates only, not CFD. */
(function (root) {
  'use strict';

  function create(P) {
    const C = P.calcs, K = P.controller, S = P.site;
    const STEPS = Math.round(24 * 3600 / S.DT_S);

    // ---- calcs.py ports
    function segmentArea(r, depth) {
      depth = Math.min(Math.max(depth, 0), 2 * r);
      const th = 2 * Math.acos((r - depth) / r);
      return r * r / 2 * (th - Math.sin(th));
    }
    function solveDraft(vol) {
      const r = C.PONTOON_D / 2;
      let lo = 0, hi = C.PONTOON_D;
      for (let i = 0; i < 60; i++) {
        const mid = (lo + hi) / 2;
        if (2 * C.PONTOON_L * segmentArea(r, mid) < vol) lo = mid; else hi = mid;
      }
      return (lo + hi) / 2;
    }
    function waterplaneArea(draft) {
      const b = 2 * Math.sqrt(Math.max(draft * (C.PONTOON_D - draft), 0));
      return 2 * C.PONTOON_L * b;
    }
    function pumpFlow(speed, head) {
      const hs = speed * speed * C.H_MAX;
      if (head >= hs) return 0;
      return speed * C.Q_MAX * Math.sqrt(1 - head / hs);
    }
    function operatingPoint(d, speed, meshLoss, extraKg) {
      if (meshLoss === undefined) meshLoss = C.MESH_LOSS;
      extraKg = extraKg || 0;
      const draft = solveDraft((d.base_volume_kg + extraKg) / C.RHO);
      const awp = waterplaneArea(draft);
      const k = d.a_in_m2 / awp;
      const kw = 0.62 * (2 / 3) * Math.sqrt(2 * C.G) * d.crest_m;
      const area = Math.PI / 4 * C.DISCHARGE_ID ** 2;
      let delta = 0.05, q = pumpFlow(speed, 0.1), head = 0, dStar = 0;
      for (let i = 0; i < 300; i++) {
        head = delta + meshLoss + C.K_SYSTEM * (q / area) ** 2 / (2 * C.G);
        q = 0.5 * q + 0.5 * pumpFlow(speed, head);
        dStar = (q / kw) ** (2 / 3);
        delta = 0.7 * delta + 0.3 * (C.D0_TARGET + extraKg / (C.RHO * awp) - dStar) / k;
      }
      return { flow_m3h: q * 3600, skim_mm: dStar * 1000, delta_mm: delta * 1000,
        rise_mm: k * delta * 1000, draft_mm: draft * 1000, head_m: head,
        power_w: C.P_MAX * speed ** 3 + C.P_OVERHEAD };
    }

    // ---- environment
    function windProfile(h) {
      return (0.45 + 1.1 * Math.max(0, Math.sin(Math.PI * (h - 9) / 12))) / S.WIND_MEAN;
    }
    function irradiance(h, season, sun) {
      const s = P.seasons[season], len = s.set - s.rise;
      if (!(s.rise < h && h < s.set)) return 0;
      const peak = s.ghi * sun * 1000 * Math.PI / (2 * len);
      return peak * Math.sin(Math.PI * (h - s.rise) / len);
    }
    function waveHeight(wind) { return 0.0016 * wind * Math.sqrt(S.FETCH_M / C.G); }
    function inWindow(h, a, b) { return a < b ? (a <= h && h < b) : (h >= a || h < b); }

    // ---- a stepping simulation (the animation calls step(); run() loops it)
    function Sim(cond) {
      const c = Object.assign({}, P.defaults, cond || {});
      const d = P.designs[c.design], mix = P.mixes[c.mix];
      const density = (c.density !== null && c.density !== undefined ? c.density : mix.density) / 100;
      const align = Math.max(0, Math.cos(c.wind_dir_deg * Math.PI / 180));
      const st = { soc: c.start_soc, low: false, bag_l: 0, bag_kg: 0, blind_m2: 0, jam: 0, alert: false };
      const cache = new Map();
      const days = [];
      let day = 0, i = 0, t = null;
      const dtH = S.DT_S / 3600;
      const serviceStep = Math.floor(S.SERVICE_HOUR * 3600 / S.DT_S);

      function newDay() {
        const caught = {}; for (const k in P.waste) caught[k] = 0;
        t = { pv_wh: 0, load_wh: 0, curtailed_wh: 0, unmet_wh: 0, pump_h: 0, pumped_m3: 0, skimmed_m2: 0,
          arrived: 0, caught, escaped: 0, overflow: 0, kg: 0, visits: 0, full_alert_h: null, min_soc: st.soc,
          modes: { skim: 0, aerate: 0, idle: 0, hold: 0, storm: 0 } };
      }
      newDay();

      // last step snapshot, for drawing
      const now = {};

      function step() {
        if (day >= c.days) return null;
        const wx = c.days > 1 ? P.week[day % P.week.length] : { wind: 1, sun: 1 };
        const h = (i + 0.5) * S.DT_S / 3600;
        let visited = false;
        if (i === serviceStep) {
          const due = (day + 1) % Math.max(1, c.service_days) === 0;
          if (due || t.full_alert_h !== null || st.alert) {
            if (st.bag_l > 0 || st.blind_m2 > 0 || st.jam > 0) { t.visits += 1; visited = true; }
            st.bag_l = 0; st.bag_kg = 0; st.blind_m2 = 0; st.jam = 0; st.alert = false;
          }
        }
        const wind = c.wind * wx.wind * windProfile(h);
        const g = irradiance(h, c.season, wx.sun);
        const pv = d.panel_w * S.PV_DERATE * g / 1000;
        if (st.soc < K.LOW_BATTERY_SOC) st.low = true;
        if (st.low && st.soc >= K.RESUME_SOC) st.low = false;
        const skimEnd = (c.late_skim && st.soc >= K.LATE_SKIM_SOC) ? K.SKIM_LATE_END_H : K.SKIM_END_H;
        let mode;
        if (d.kind === 'passive') mode = 'idle';
        else if (wind >= K.STORM_WIND) mode = 'storm';
        else if (st.low) mode = 'hold';
        else if (K.SKIM_START_H <= h && h < skimEnd) mode = 'skim';
        else if (c.aeration && d.aeration && K.AERATE_START_H <= h && h < K.AERATE_END_H) mode = 'aerate';
        else mode = 'idle';
        t.modes[mode] += dtH;

        let load = 1.3 + (inWindow(h, K.NIGHT[0], K.NIGHT[1]) ? 0.5 : 0);
        load += (d.base_loads_wh !== undefined ? d.base_loads_wh : 8.0) / 24;
        let op = null, meshLoss = C.MESH_LOSS, insideMm = 0;
        if (mode === 'skim' && d.kind === 'weir') {
          const blind = Math.min(0.9, 0.5 * st.blind_m2 / d.mesh_m2);
          meshLoss = C.MESH_LOSS / (1 - blind) ** 2;
          const kg = Math.round(st.bag_kg * S.CATCH_WEIGHT_SHARE * 2) / 2;
          const key = c.pump.toFixed(3) + '|' + meshLoss.toFixed(4) + '|' + kg;
          if (!cache.has(key)) cache.set(key, operatingPoint(d, c.pump, +meshLoss.toFixed(4), kg));
          op = cache.get(key);
          load += op.power_w;
          t.pump_h += dtH;
          t.pumped_m3 += op.flow_m3h * dtH;
          t.skimmed_m2 += op.flow_m3h * dtH / (op.skim_mm / 1000);
          const maxInsideMm = (C.BARREL_H - 0.08) * 1000;
          insideMm = Math.min(maxInsideMm, op.delta_mm + (meshLoss - C.MESH_LOSS) * 1000);
          if (insideMm >= K.BAG_FULL_MM) st.alert = true;
        } else if (mode === 'skim' && d.kind === 'belt') {
          load += d.belt_w * d.belt_duty;
          t.pump_h += dtH;
        }
        if (mode === 'aerate') load += 25;

        t.pv_wh += pv * dtH;
        t.load_wh += load * dtH;
        let soc = st.soc + (pv - load) * dtH / d.battery_wh;
        if (soc > 1) { t.curtailed_wh += (soc - 1) * d.battery_wh; soc = 1; }
        if (soc < 0) { t.unmet_wh += -soc * d.battery_wh; soc = 0; }
        st.soc = soc;
        t.min_soc = Math.min(t.min_soc, soc);

        const active = (d.kind === 'weir' || d.kind === 'belt') ? mode === 'skim' : true;
        const pull = (op && d.pull) ? 2 * S.PULL_RADIUS * Math.sqrt(op.flow_m3h / 6) : 0;
        const wWind = d.mouth_m + pull + d.boom_m * align;
        const wFlow = d.mouth_m + pull + d.boom_m;
        const wEddy = d.mouth_m + pull + d.boom_m / Math.PI;
        const flux = density * (S.WIND_DRIFT * wind * wWind + c.current * wFlow + S.EDDY_DRIFT * wEddy) * S.DT_S;
        let floating = 0;
        for (const k in P.waste) if (!P.waste[k].sinks) floating += mix.share[k] || 0;
        floating *= flux;
        t.arrived += floating;            // sinking items (glass) never reach a surface skimmer
        const stepCaught = {};
        let stepEscaped = 0;
        if (!active || density === 0) {
          t.escaped += floating; stepEscaped = floating;
        } else {
          for (const k in P.waste) {
            const w = P.waste[k];
            if (w.sinks) continue;
            const nArr = flux * (mix.share[k] || 0);
            let p = d.p_entry[k] * (1 - st.jam);
            if (op) p *= 0.6 + 0.4 * Math.min(1, op.skim_mm / Math.max(w.draft, 1));
            let n = nArr * p;
            const room = d.capacity_l - st.bag_l;
            if (w.vol > 0 && n * w.vol > room) {
              const fit = Math.max(room, 0) / w.vol;
              t.overflow += n - fit;
              n = fit;
              st.alert = true;
              if (t.full_alert_h === null) t.full_alert_h = h;
            }
            t.escaped += nArr - n; stepEscaped += nArr - n;
            t.caught[k] += n; stepCaught[k] = n;
            t.kg += n * w.mass;
            st.bag_l += n * w.vol;
            st.bag_kg += n * w.mass;
            if (d.mesh_m2) st.blind_m2 += n * w.blind;
            if (d.kind === 'passive' && k === 'weed') st.jam = Math.min(0.6, st.jam + n * 0.01);
            if (d.kind === 'belt' && k === 'film') st.jam = Math.min(0.5, st.jam + n * 0.002);
          }
        }

        Object.assign(now, { day, h, mode, wind, irr: g, pv_w: pv, load_w: load, soc, op, insideMm,
          meshLoss, blind: d.mesh_m2 ? Math.min(0.9, 0.5 * st.blind_m2 / d.mesh_m2) : 0, jam: st.jam,
          bag: st.bag_l / d.capacity_l, bag_kg: st.bag_kg, alert: st.alert, flux, stepCaught, stepEscaped,
          visited, wave_m: waveHeight(wind), sun: wx.sun });

        i += 1;
        if (i >= STEPS) {
          t.items = Object.values(t.caught).reduce((a, b) => a + b, 0);
          t.end_soc = st.soc;
          t.bag_fill = st.bag_l / d.capacity_l;
          t.surplus_wh = t.pv_wh - t.load_wh;
          days.push(t);
          i = 0; day += 1;
          if (day < c.days) newDay();
        }
        return now;
      }

      return { cond: c, design: d, mix, step, days, now, get today() { return t; },
        get done() { return day >= c.days; }, get stepIndex() { return i; }, get dayIndex() { return day; } };
    }

    function run(cond) {
      const s = Sim(cond);
      while (!s.done) s.step();
      return { conditions: s.cond, days: s.days };
    }

    return { Sim, run, operatingPoint, irradiance, windProfile, waveHeight, STEPS, P };
  }

  const api = { create };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.WHModel = api;
})(typeof self !== 'undefined' ? self : this);
