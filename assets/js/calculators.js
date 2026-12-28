/**
 * BoYuan Standalone Interactive Engineering Calculators
 * - MTC Heating Power (kW) & Flow Calculator (tools/mtc-power-calculator.html)
 * - Upgraded Chiller HP / Tonnage / Ambient-Derating Calculator (tools/chiller-sizing-calculator.html)
 * Reads localized labels from #ktCalcConfig JSON embedded in each static localized page.
 */
(function () {
  "use strict";

  const review = ({
    zh: "超出标准选型范围，请联系工程师", en: "Outside standard range · Request engineering review",
    es: "Fuera de rango · Consulte a ingeniería", ko: "표준 범위 초과 · 엔지니어 문의",
    ar: "خارج النطاق القياسي، راجع المهندس", vi: "Ngoài phạm vi tiêu chuẩn · Liên hệ kỹ sư",
    tr: "Standart aralık dışında · Mühendise danışın", id: "Di luar rentang standar · Hubungi teknisi",
    ms: "Di luar julat standard · Hubungi jurutera", th: "เกินช่วงมาตรฐาน โปรดติดต่อวิศวกร",
    hi: "मानक सीमा से बाहर · इंजीनियर से संपर्क करें"
  })[document.documentElement.lang.split("-")[0]] || "Request engineering review";

  function getConfig() {
    const el = document.getElementById("ktCalcConfig");
    if (!el) return {};
    try { return JSON.parse(el.textContent || "{}"); } catch (_) { return {}; }
  }

  function isZhLang() {
    return (document.documentElement.lang || "").toLowerCase().startsWith("zh");
  }

  function buildWa(msg) {
    const cfg = window.SITE_CONFIG || {};
    const num = cfg.whatsappNumber || "8613527924231";
    return `https://wa.me/${num}?s=p&text=${encodeURIComponent(msg)}`;
  }

  function tpl(s, vars) {
    return String(s || "").replace(/\{(\w+)\}/g, (_, k) => (vars[k] !== undefined ? vars[k] : ""));
  }

  /* ---------- 1. MTC Heating Power (kW) Calculator ---------- */
  function initMtcCalc() {
    const form = document.getElementById("mtcCalcForm");
    if (!form) return;
    const L = getConfig();

    const weightEl = document.getElementById("mtcWeight");
    const matEl = document.getElementById("mtcMaterial");
    const startEl = document.getElementById("mtcStartTemp");
    const targetEl = document.getElementById("mtcTargetTemp");
    const timeEl = document.getElementById("mtcHeatTime");
    const lossEl = document.getElementById("mtcLossFactor");


    const CP_MAP = { steel: L.steel || 0.46, aluminum: 0.90, copper: 0.42 };
    const autoLabel = lossEl.options[0].textContent;
    let activeBand;

    function compute() {
      const m = Number(weightEl.value), cp = CP_MAP[matEl.value];
      const t1 = Number(startEl.value), t2 = Number(targetEl.value);
      const mins = Number(timeEl.value);
      const band = (L.bands || []).find(b => t2 >= b.lo && t2 <= b.hi);
      if (activeBand !== band) {
        activeBand = band;
        lossEl.length = 1;
        lossEl.options[0].textContent = band ? autoLabel + " × " + band.default.toFixed(2) : "—";
        if (band) band.choices.forEach(k => lossEl.add(new Option("× " + k.toFixed(2), String(k))));
        lossEl.value = "auto";
      }
      lossEl.disabled = !band;
      const sf = lossEl.value === "auto" ? band?.default : Number(lossEl.value);
      const valid = [weightEl, startEl, targetEl, timeEl].every(el =>
        el.value !== "" && el.validity.valid) && t2 > t1 && cp && band?.choices.includes(sf);
      const calcKw = valid ? (m * cp * (t2 - t1) * sf / (mins * 60)) : null;
      // Compare the unrounded load to the catalog. Keep two decimal places in the UI.
      const loadText = valid ? (Math.round((calcKw + Number.EPSILON * calcKw) * 100) / 100).toFixed(2) + " kW" : "—";
      const [suffix, tiers] = t2 <= 120 ? ["W", [6,9,12,24]]
        : t2 <= 180 ? ["W180", [9,12,24,36]]
        : t2 <= 200 ? ["O", [6,12,24,36]] : ["O350", [12,24,36,48]];
      const recKw = valid ? tiers.find(k => k >= calcKw) : null;

      const isOil = t2 > 180;
      const flowLpm = isOil
        ? Math.max(35, Math.round((recKw * 60) / (2.1 * 0.85 * 5)))
        : Math.max(28, Math.round((recKw * 60) / (4.18 * 3)));

      let seriesKey = "w120";
      if (t2 > 200) seriesKey = "o350";
      else if (t2 > 180) seriesKey = "o200";
      else if (t2 > 120) seriesKey = "w180";

      const seriesMap = L.series || {
        w120: { name: "MT-W120 Series (120°C Water MTC)", href: "../products/water-mold-temperature-controller-120c.html", medium: "Water (≤120°C)" },
        w180: { name: "MT-W180 Series (180°C Pressurized Water MTC)", href: "../products/high-temp-water-mtc-180c.html", medium: "Pressurized Water (≤180°C)" },
        o200: { name: "MT-O200 Series (200°C Thermal Oil MTC)", href: "../products/oil-mold-temperature-controller-200c.html", medium: "Thermal Oil (≤200°C)" },
        o350: { name: "MT-O350 Series (300°C–350°C Thermal Oil MTC)", href: "../products/high-temp-oil-mtc-300c-350c.html", medium: "High-Temp Oil (≤350°C)" }
      };
      const picked = seriesMap[seriesKey] || seriesMap.w120;
      const modelCode = !recKw ? loadText : `MT-${recKw}${suffix}`;

      document.getElementById("resMtcKw").textContent = !recKw ? "—" : `${recKw} kW`;
      document.getElementById("resMtcCalcKw").textContent = loadText;
      document.getElementById("resMtcFlow").textContent = !recKw ? "—" : `${flowLpm} L/min`;
      document.getElementById("resMtcMedium").textContent = !recKw ? "—" : picked.medium;
      document.getElementById("resMtcSeries").textContent = !recKw ? review : `${picked.name} (${modelCode})`;

      const linkEl = document.getElementById("resMtcLink");
      if (linkEl) linkEl.style.display = recKw ? "" : "none";
      if (linkEl && recKw && picked.href) linkEl.setAttribute("href", picked.href);

      const summary = tpl(L.quoteTpl || "{model} ({series}) — {weight}kg mold, {t1}°C→{t2}°C in {mins} min", {
        model: modelCode, series: recKw ? picked.name : review, weight: m, t1, t2, mins
      });
      const quoteTxt = valid
        ? summary + " · " + matEl.selectedOptions[0].textContent + " · K=" + sf.toFixed(2) + " · P=" + loadText
        : "MTC · " + review + (t2 && targetEl.validity.valid ? " · " + t2 + "°C" : "");
      const waTxt = tpl(L.waTpl || "Hi, I calculated my MTC sizing on BoYuan: {quote}. Please send specs and factory price.", {
        quote: quoteTxt
      });

      const qBtn = document.getElementById("resMtcQuote");
      const wBtn = document.getElementById("resMtcWa");
      if (qBtn) qBtn.setAttribute("data-quote", quoteTxt);
      if (wBtn) {
        if (isZhLang()) wBtn.setAttribute("data-quote", quoteTxt);
        else wBtn.setAttribute("href", buildWa(waTxt));
      }
    }

    function loadExample(key, interaction) {
      if (!L.examples || !Object.prototype.hasOwnProperty.call(L.examples, key)) return;
      const [mass, start, end, minutes] = L.examples[key];
      weightEl.value = mass;
      matEl.value = "steel";
      startEl.value = start;
      targetEl.value = end;
      timeEl.value = minutes;
      lossEl.value = "auto";
      if (interaction) weightEl.dispatchEvent(new Event("input", {bubbles: true}));
      else compute();
    }
    function fromGuide() {
      const match = /^#example-([ab])$/.exec(window.location.hash);
      if (match) {
        loadExample(match[1], false);
        form.scrollIntoView({block: "center"});
      }
    }
    form.querySelectorAll("[data-example]").forEach(button => {
      button.addEventListener("click", () => loadExample(button.dataset.example, true));
    });
    window.addEventListener("hashchange", fromGuide);
    form.addEventListener("input", compute);
    form.addEventListener("change", compute);
    compute();
    fromGuide();
  }

  /* ---------- 2. Upgraded Chiller HP / Tonnage / Ambient Calculator ---------- */
  function initChillerCalc() {
    const form = document.getElementById("chillerCalcForm");
    if (!form) return;
    const L = getConfig();

    let mode = "throughput";
    const modeBtns = document.querySelectorAll("[data-calc-mode]");
    const panelTp = document.getElementById("chModeThroughput");
    const panelTon = document.getElementById("chModeTonnage");

    const resinEl = document.getElementById("chResin");
    const kgEl = document.getElementById("chKgHr");
    const pressTonEl = document.getElementById("chPressTon");
    const pressQtyEl = document.getElementById("chPressQty");
    const ambEl = document.getElementById("chAmbient");
    const coolEl = document.getElementById("chCoolingType");
    const outletEl = document.getElementById("chOutletTemp");

    const HP_STEPS = [3, 5, 8, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 120, 160, 200];
    // Heat removal enthalpy (kJ/kg) including melt latent + cooling delta
    const RESIN_H = { pp_pe: 520, pa_pom: 480, pc_pmma: 390, pet_pvc: 360, abs_ps: 340 };

    function compute() {
      const amb = Number(ambEl.value) || 35;
      const cool = coolEl.value || "air";
      const outT = Number(outletEl.value) || 10;

      let baseKw = 0;
      let summaryInput = "";
      if (mode === "throughput") {
        const kg = Math.max(10, Number(kgEl.value) || 180);
        const h = RESIN_H[resinEl.value] || 420;
        baseKw = ((kg * h) / 3600) * 1.25;
        const rName = resinEl.options[resinEl.selectedIndex] ? resinEl.options[resinEl.selectedIndex].text : resinEl.value;
        summaryInput = `${kg} kg/h (${rName})`;
      } else {
        const ton = Math.max(30, Number(pressTonEl.value) || 350);
        const qty = Math.max(1, Number(pressQtyEl.value) || 4);
        baseKw = ((ton * qty) / 60) * 2.9;
        summaryInput = `${qty} × ${ton}T`;
      }

      // Ambient & outlet temperature derating
      let ambFactor = 1.0;
      if (cool === "air") {
        if (amb >= 48) ambFactor = 1.35;
        else if (amb >= 45) ambFactor = 1.25;
        else if (amb >= 40) ambFactor = 1.12;
      } else {
        if (amb >= 45) ambFactor = 1.10;
        else if (amb >= 40) ambFactor = 1.05;
      }

      let outFactor = 1.0;
      if (outT <= 5) outFactor = 1.16;
      else if (outT >= 15) outFactor = 0.92;

      const reqKw = baseKw * ambFactor * outFactor;
      const reqRt = reqKw / 3.517;
      const rawHp = reqKw / 2.85;
      const tropical = cool === "air" && amb >= 45;
      const recHp = HP_STEPS.find(h => h >= rawHp && h >= (tropical || cool === "water" ? 5 : 3)
        && h <= (tropical ? 120 : cool === "air" ? 160 : 200));
      const flowM3h = Math.max(1.2, (reqKw * 0.86) / 5);

      let seriesKey = "ac_box";
      if (outT <= 5 && amb < 45 && cool === "air" && recHp <= 30) {
        seriesKey = "lt_glycol";
      } else if (cool === "air" && amb >= 45) {
        seriesKey = "ac_t48";
      } else if (cool === "air" && recHp >= 40) {
        seriesKey = "ac_screw";
      } else if (cool === "water" && recHp >= 40) {
        seriesKey = "wc_screw";
      } else if (cool === "water") {
        seriesKey = "wc_box";
      }

      const seriesMap = L.series || {
        ac_box: { name: "AC Series Air-Cooled Box Chiller", href: "../products/air-cooled-box-chiller.html", code: "AC" },
        wc_box: { name: "WC Series Water-Cooled Box Chiller", href: "../products/water-cooled-box-chiller.html", code: "WC" },
        ac_screw: { name: "ACS Series Outdoor Air-Cooled Screw Chiller", href: "../products/air-cooled-screw-chiller.html", code: "ACS" },
        wc_screw: { name: "WCS Series Central Water-Cooled Screw Chiller", href: "../products/water-cooled-screw-chiller.html", code: "WCS" },
        ac_t48: { name: "AC-T48 Tropicalized 48°C High-Ambient Chiller", href: "../products/tropical-48c-industrial-chiller.html", code: "AC-T48" },
        lt_glycol: { name: "LT Series Low-Temp Glycol Chiller", href: "../products/low-temp-glycol-chiller.html", code: "LT" }
      };
      const picked = seriesMap[seriesKey] || seriesMap.ac_box;
      const modelCode = !recHp ? reqKw.toFixed(1) + " kW" : `${picked.code}-${recHp}HP`;

      document.getElementById("resChHp").textContent = !recHp ? "—" : `${recHp} HP`;
      document.getElementById("resChKw").textContent = `${reqKw.toFixed(1)} kW`;
      document.getElementById("resChRt").textContent = `${reqRt.toFixed(1)} RT`;
      document.getElementById("resChFlow").textContent = `${flowM3h.toFixed(1)} m³/h`;
      document.getElementById("resChSeries").textContent = !recHp ? review : `${picked.name} (${modelCode})`;

      const linkEl = document.getElementById("resChLink");
      if (linkEl) linkEl.style.display = recHp ? "" : "none";
      if (linkEl && recHp && picked.href) linkEl.setAttribute("href", picked.href);

      const quoteTxt = tpl(L.quoteTpl || "{model} ({series}) — {input}, {amb}°C ambient, {out}°C outlet", {
        model: modelCode, series: recHp ? picked.name : review, input: summaryInput, amb, out: outT
      });
      const waTxt = tpl(L.waTpl || "Hi, I sized an industrial chiller on BoYuan: {quote}. Please send specs and factory quote.", {
        quote: quoteTxt
      });

      const qBtn = document.getElementById("resChQuote");
      const wBtn = document.getElementById("resChWa");
      if (qBtn) qBtn.setAttribute("data-quote", quoteTxt);
      if (wBtn) {
        if (isZhLang()) wBtn.setAttribute("data-quote", quoteTxt);
        else wBtn.setAttribute("href", buildWa(waTxt));
      }
    }

    modeBtns.forEach((btn) => {
      btn.addEventListener("click", () => {
        mode = btn.getAttribute("data-calc-mode");
        modeBtns.forEach((b) => b.classList.toggle("active", b === btn));
        if (panelTp) panelTp.classList.toggle("hidden", mode !== "throughput");
        if (panelTon) panelTon.classList.toggle("hidden", mode !== "tonnage");
        compute();
      });
    });

    form.addEventListener("input", compute);
    form.addEventListener("change", compute);
    compute();
  }

  function boot() {
    initMtcCalc();
    initChillerCalc();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
