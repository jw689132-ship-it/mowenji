/**
 * KronTherm Core Frontend Logic
 * - Hydrates centralized brand & contact info from SITE_CONFIG
 * - Captures UTM / gclid / ttclid ad parameters into sessionStorage
 * - Builds pre-filled WhatsApp inquiry links with source tracking
 * - Powers Machine Finder, Chiller Sizer, Industry Packages, Gallery, Modals, Forms
 */
(function () {
  "use strict";

  const CFG = window.SITE_CONFIG || {
    brandName: "KRONTHERM",
    brandTagline: "THERMAL & AUXILIARY SYSTEMS",
    whatsappNumber: "8600000000000",
    whatsappDisplay: "+86 000 0000 0000",
    email: "sales@krontherm.com",
    address: "No. 108 Industrial Park, Ningbo, Zhejiang, China",
    formEndpoint: "",
    tracking: {}
  };

  /* ---------- 1. Capture Ad UTM / Click IDs ---------- */
  function captureAttribution() {
    const params = new URLSearchParams(window.location.search);
    const keys = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid", "fbclid", "ttclid"];
    const found = {};
    keys.forEach((k) => {
      if (params.get(k)) found[k] = params.get(k);
    });
    if (Object.keys(found).length > 0) {
      found.landing_page = window.location.pathname;
      try { sessionStorage.setItem("kt_attribution", JSON.stringify(found)); } catch (_) {}
    }
  }

  function getAttribution() {
    try {
      const raw = sessionStorage.getItem("kt_attribution");
      return raw ? JSON.parse(raw) : { landing_page: window.location.pathname };
    } catch (_) {
      return { landing_page: window.location.pathname };
    }
  }

  /* ---------- 2. Conversion Tracking Hooks (GA4 / Google Ads / Meta / TikTok) ---------- */
  function trackConversion(eventType, detail) {
    const attr = getAttribution();
    const payload = Object.assign({ event_category: "lead", label: detail || "general" }, attr);

    if (typeof window.gtag === "function") {
      window.gtag("event", eventType, payload);
      if (CFG.tracking && CFG.tracking.googleAdsLeadLabel && eventType === "generate_lead") {
        window.gtag("event", "conversion", { send_to: CFG.tracking.googleAdsLeadLabel });
      }
    }
    if (typeof window.fbq === "function") {
      window.fbq("track", eventType === "whatsapp_click" ? "Contact" : "Lead", { content_name: detail });
    }
    if (typeof window.ttq === "object" && typeof window.ttq.track === "function") {
      window.ttq.track(eventType === "whatsapp_click" ? "Contact" : "SubmitForm", { content_name: detail });
    }
  }

  /* ---------- 3. WhatsApp Link Builder ---------- */
  function buildWhatsAppUrl(message) {
    const attr = getAttribution();
    let fullMsg = message || "Hi, I am interested in your mold temperature controllers, chillers, or granulators.";
    if (attr.utm_source || attr.utm_campaign) {
      const ref = [attr.utm_source, attr.utm_campaign].filter(Boolean).join("/");
      fullMsg += ` [Ref: ${ref}]`;
    }
    return `https://wa.me/${CFG.whatsappNumber}?text=${encodeURIComponent(fullMsg)}`;
  }

  function hydrateBrandAndContacts() {
    document.querySelectorAll("[data-brand-name]").forEach((el) => { el.textContent = CFG.brandName; });
    document.querySelectorAll("[data-brand-tagline]").forEach((el) => { el.textContent = CFG.brandTagline; });
    document.querySelectorAll("[data-wa-display]").forEach((el) => { el.textContent = CFG.whatsappDisplay; });
    document.querySelectorAll("[data-email-display]").forEach((el) => {
      el.textContent = CFG.email;
      if (el.tagName === "A") el.href = "mailto:" + CFG.email;
    });
    document.querySelectorAll("[data-address-display]").forEach((el) => { el.textContent = CFG.address; });

    document.querySelectorAll("[data-wa-msg]").forEach((link) => {
      const msg = link.getAttribute("data-wa-msg");
      link.setAttribute("href", buildWhatsAppUrl(msg));
      link.setAttribute("target", "_blank");
      link.setAttribute("rel", "noopener noreferrer");
      link.addEventListener("click", () => trackConversion("whatsapp_click", msg));
    });
  }

  /* ---------- 4. Mobile Navigation Drawer ---------- */
  function initMobileNav() {
    const btn = document.getElementById("menuToggle");
    const drawer = document.getElementById("mobileDrawer");
    if (!btn || !drawer) return;
    btn.addEventListener("click", () => {
      const open = drawer.classList.toggle("open");
      btn.setAttribute("aria-expanded", String(open));
    });
    drawer.querySelectorAll("a").forEach((a) => {
      a.addEventListener("click", () => drawer.classList.remove("open"));
    });
  }

  /* ---------- 5. Tool Tabs + Machine Finder ---------- */
  function initMachineFinder() {
    const procWrap = document.getElementById("fProcBtns");
    const needWrap = document.getElementById("fNeedBtns");
    if (!procWrap || !needWrap) return;

    document.querySelectorAll(".tool-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        const target = tab.dataset.tool;
        document.querySelectorAll(".tool-tab").forEach((t) => t.classList.toggle("active", t === tab));
        const pFinder = document.getElementById("panel-finder");
        const pSizer = document.getElementById("panel-sizer");
        if (pFinder) pFinder.classList.toggle("hidden", target !== "finder");
        if (pSizer) pSizer.classList.toggle("hidden", target !== "sizer");
      });
    });

    const PROCS = ["Injection Molding", "Extrusion", "Blow Molding", "Die Casting"];
    const NEEDS = [
      { id: "water", label: "Mold Heating (≤180°C Water)" },
      { id: "oil", label: "High-Temp Oil (≤350°C)" },
      { id: "chill", label: "Process Cooling (Chiller)" },
      { id: "gran", label: "Scrap Recycling (Granulator)" }
    ];
    const OUT = {
      water: {
        series: "MT-W Series (Water MTC)",
        desc: "Pressurized closed-loop water temperature controller for rapid heat transfer, ±0.1°C stability, and zero oil contamination.",
        specs: [["MAX TEMP", "180°C"], ["ACCURACY", "±0.1°C PID"], ["HEATING", "6–48 kW"], ["PIPING", "SUS 304"]]
      },
      oil: {
        series: "MT-O Series (Thermal Oil MTC)",
        desc: "High-temperature thermal oil system built for engineering plastics, calender rollers, and aluminum/zinc die casting.",
        specs: [["MAX TEMP", "350°C"], ["PUMP", "High-Temp Mag"], ["HEATING", "9–72 kW"], ["SAFETY", "Auto Cool-Down"]]
      },
      chill: {
        series: "AC / WC Series Industrial Chiller",
        desc: "Air-cooled or water-cooled process chiller with Copeland/Danfoss compressor — tropicalized up to 48°C ambient.",
        specs: [["CAPACITY", "3–200 HP"], ["OUTLET", "5°C–35°C"], ["COMPRESSOR", "Copeland/Danfoss"], ["DELIVERY", "7–15 Days"]]
      },
      gran: {
        series: "GR Series Plastic Granulator",
        desc: "Beside-the-press or central crusher with SKD-11 alloy blades producing uniform, low-dust regrind from sprues & runners.",
        specs: [["OUTPUT", "50–1500 kg/h"], ["BLADES", "SKD-11 Alloy"], ["NOISE", "Soundproof Opt."], ["CLEANING", "Quick-Open"]]
      }
    };

    let fProc = PROCS[0];
    let fNeed = "water";

    function render() {
      procWrap.innerHTML = PROCS.map(
        (p) => `<button type="button" class="choice-btn ${p === fProc ? "active" : ""}" data-fp="${p}">${p}</button>`
      ).join("");
      needWrap.innerHTML = NEEDS.map(
        (n) => `<button type="button" class="choice-btn ${n.id === fNeed ? "active" : ""}" data-fn="${n.id}">${n.label}</button>`
      ).join("");

      const o = OUT[fNeed];
      document.getElementById("fResultSeries").textContent = o.series;
      document.getElementById("fResultDesc").textContent = `${fProc}: ${o.desc}`;
      document.getElementById("fResultSpecs").innerHTML = o.specs
        .map(([k, v]) => `<div><div class="tool-spec-k">${k}</div><div class="tool-spec-v">${v}</div></div>`)
        .join("");

      const qText = `${o.series} for ${fProc}`;
      const qBtn = document.getElementById("fQuoteBtn");
      const wBtn = document.getElementById("fWaBtn");
      if (qBtn) qBtn.dataset.quote = qText;
      if (wBtn) wBtn.href = buildWhatsAppUrl(`Hi, please send specs and price for ${qText}`);
    }

    procWrap.addEventListener("click", (e) => {
      const b = e.target.closest("[data-fp]");
      if (b) { fProc = b.dataset.fp; render(); }
    });
    needWrap.addEventListener("click", (e) => {
      const b = e.target.closest("[data-fn]");
      if (b) { fNeed = b.dataset.fn; render(); }
    });
    render();
  }

  /* ---------- 6. Chiller Capacity Sizer ---------- */
  function initChillerSizer() {
    const tonEl = document.getElementById("szTon");
    const qtyEl = document.getElementById("szQty");
    if (!tonEl || !qtyEl) return;

    const HP_STEPS = [3, 5, 8, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100];
    let coolType = "Air-Cooled";

    function calc() {
      const t = Number(tonEl.value);
      const q = Number(qtyEl.value);
      document.getElementById("szTonVal").textContent = `${t} T`;
      document.getElementById("szQtyVal").textContent = `${q} ${q > 1 ? "Units" : "Unit"}`;

      const hpNeed = (t * q) / 60;
      const pick = HP_STEPS.find((m) => m >= hpNeed);
      const pre = coolType === "Air-Cooled" ? "AC" : "WC";
      const model = pick ? `${pre}-${pick}HP` : "Central Screw Chiller";

      document.getElementById("szModel").textContent = model;
      document.getElementById("szKw").textContent = `${(hpNeed * 2.6).toFixed(1)} kW`;

      const msg = `${coolType} Chiller ${model} (for ${q} × ${t}T machines)`;
      const qBtn = document.getElementById("szQuoteBtn");
      const wBtn = document.getElementById("szWaBtn");
      if (qBtn) qBtn.dataset.quote = msg;
      if (wBtn) wBtn.href = buildWhatsAppUrl(`Hi, please quote ${msg}`);
    }

    tonEl.addEventListener("input", calc);
    qtyEl.addEventListener("input", calc);
    document.querySelectorAll(".sz-cool").forEach((btn) => {
      btn.addEventListener("click", () => {
        coolType = btn.dataset.cool;
        document.querySelectorAll(".sz-cool").forEach((b) => b.classList.toggle("active", b === btn));
        calc();
      });
    });
    calc();
  }

  /* ---------- 7. Interactive Industry Applications ---------- */
  function initApplications() {
    const wrap = document.getElementById("appTiles");
    if (!wrap) return;
    const base = wrap.dataset.imgBase || "assets/images/";

    const APPS = [
      { id: "inj", name: "Injection Molding", img: "app-injection.jpg", desc: "Synchronize mold thermal stability, hydraulic/mold chilling, and beside-press sprue recycling to shorten cycle time and cut scrap.", tags: ["MT-W 9–24kW", "AC Chiller 5–30HP", "GR Beside-Press"] },
      { id: "ext", name: "Extrusion", img: "app-extrusion.jpg", desc: "Uniform roller and barrel heating paired with continuous closed-loop process cooling and edge-trim granulation.", tags: ["MT-O 300°C", "WC Screw Chiller", "Heavy Crusher"] },
      { id: "blow", name: "Blow Molding", img: "app-blow.jpg", desc: "Low-temperature 5°C chilled water accelerates bottle & container solidification, increasing hourly output by up to 20%.", tags: ["5°C Chiller", "Dual-Zone MTC", "Bottle Granulator"] },
      { id: "die", name: "Die Casting", img: "app-diecast.jpg", desc: "Pre-heat and stabilize aluminum & zinc dies up to 350°C to reduce thermal shock, extend die life, and eliminate startup scrap.", tags: ["MT-O 350°C", "180°C Water MTC", "Oil Cooler"] },
      { id: "rub", name: "Rubber", img: "app-rubber.jpg", desc: "Accurate vulcanizing press and extruder thermal loops with automated heating-to-cooling changeover.", tags: ["Oil Type MTC", "Closed-Loop Chiller", "Heavy Granulator"] },
      { id: "pcb", name: "PCB / Precision", img: "app-pcb.jpg", desc: "Ultra-stable ±0.1°C temperature control for connectors, optical lenses, and multi-layer lamination presses.", tags: ["±0.1°C Precision MTC", "Stainless Chiller", "Low-Dust Granulator"] }
    ];

    let curId = "inj";
    function render() {
      wrap.innerHTML = APPS.map(
        (a) => `<button type="button" class="app-tile ${a.id === curId ? "active" : ""}" data-app="${a.id}">
          <div class="app-tile-img"><img src="${base}${a.img}" alt="${a.name}" loading="lazy"></div>
          <div class="app-tile-name">${a.name}</div>
        </button>`
      ).join("");
      const cur = APPS.find((a) => a.id === curId);
      document.getElementById("pkgTitle").textContent = `${cur.name} — Integrated Auxiliary Package`;
      document.getElementById("pkgDesc").textContent = cur.desc;
      document.getElementById("pkgTags").innerHTML = cur.tags.map((t) => `<span class="tag-chip">${t}</span>`).join("");
      const btn = document.getElementById("pkgQuoteBtn");
      if (btn) btn.dataset.quote = `${cur.name} Turnkey Package (${cur.tags.join(" + ")})`;
    }

    wrap.addEventListener("click", (e) => {
      const b = e.target.closest("[data-app]");
      if (b) { curId = b.dataset.app; render(); }
    });
    render();
  }

  /* ---------- 8. Product Detail Gallery ---------- */
  function initGallery() {
    const mainImg = document.getElementById("pdMainImg");
    const thumbs = document.querySelectorAll(".pd-thumb");
    if (!mainImg || thumbs.length === 0) return;
    thumbs.forEach((btn) => {
      btn.addEventListener("click", () => {
        const src = btn.getAttribute("data-src");
        if (src) mainImg.src = src;
        thumbs.forEach((t) => t.classList.toggle("active", t === btn));
      });
    });
  }

  /* ---------- 9. Quote Modal & Video Modal ---------- */
  function initModals() {
    const qModal = document.getElementById("quoteModal");
    const qBody = document.getElementById("quoteModalBody");
    const qTemplate = qBody ? qBody.innerHTML : "";

    if (qModal && qBody) {
      document.addEventListener("click", (e) => {
        const trigger = e.target.closest("[data-quote]");
        if (!trigger) return;
        e.preventDefault();
        const item = trigger.getAttribute("data-quote") || "Factory Quote";
        qBody.innerHTML = qTemplate;
        const prodEl = qBody.querySelector("#modalProductName");
        const hiddenInput = qBody.querySelector("input[name='product']");
        const waLink = qBody.querySelector("#modalWaLink");
        if (prodEl) prodEl.textContent = item;
        if (hiddenInput) hiddenInput.value = item;
        if (waLink) {
          waLink.href = buildWhatsAppUrl(`Hi, please quote: ${item}`);
          waLink.addEventListener("click", () => trackConversion("whatsapp_click", item));
        }
        bindForms(qBody);
        qModal.classList.add("open");
      });

      qModal.addEventListener("click", (e) => {
        if (e.target === qModal || e.target.closest(".modal-close")) {
          qModal.classList.remove("open");
        }
      });
    }

    const vModal = document.getElementById("videoModal");
    if (vModal) {
      document.querySelectorAll("[data-open-video]").forEach((btn) => {
        btn.addEventListener("click", () => vModal.classList.add("open"));
      });
      vModal.addEventListener("click", (e) => {
        if (e.target === vModal || e.target.closest(".modal-close")) {
          vModal.classList.remove("open");
        }
      });
    }

    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") {
        document.querySelectorAll(".modal-backdrop.open").forEach((m) => m.classList.remove("open"));
      }
    });
  }

  /* ---------- 10. Unified Form Submission (Formspree / Webhook + Demo Fallback) ---------- */
  function bindForms(root) {
    (root || document).querySelectorAll("form.lead-form").forEach((form) => {
      if (form.dataset.bound === "1") return;
      form.dataset.bound = "1";

      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const submitBtn = form.querySelector("button[type='submit']");
        const origText = submitBtn ? submitBtn.textContent : "";
        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.textContent = "Sending...";
        }

        const data = Object.fromEntries(new FormData(form).entries());
        const attr = getAttribution();
        const payload = Object.assign({ page: window.location.pathname }, attr, data);

        try {
          if (CFG.formEndpoint) {
            const res = await fetch(CFG.formEndpoint, {
              method: "POST",
              headers: { "Content-Type": "application/json", Accept: "application/json" },
              body: JSON.stringify(payload)
            });
            if (!res.ok) throw new Error("Form submit failed");
          } else {
            // Preview mode before Formspree endpoint is configured
            console.info("[KronTherm Lead Demo]", payload);
          }

          trackConversion("generate_lead", data.product || window.location.pathname);

          const waUrl = buildWhatsAppUrl(
            `Hi, I just submitted an inquiry for ${data.product || "auxiliary machinery"}. My name is ${data.name || ""}.`
          );
          form.innerHTML = `
            <div class="form-success">
              <div class="form-success-icon">✓</div>
              <h3 style="margin-top:12px;">Inquiry Received</h3>
              <p class="text-sm muted" style="margin:6px 0 16px;">Our applications engineer will reply via WhatsApp or email within 1 business hour.</p>
              <a href="${waUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-wa btn-sm">Fast-Track on WhatsApp →</a>
            </div>
          `;
        } catch (err) {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.textContent = origText;
          }
          alert("Network error sending form. Please chat with us directly on WhatsApp for immediate assistance.");
        }
      });
    });
  }

  /* ---------- Init ---------- */
  document.addEventListener("DOMContentLoaded", () => {
    captureAttribution();
    hydrateBrandAndContacts();
    initMobileNav();
    initMachineFinder();
    initChillerSizer();
    initApplications();
    initGallery();
    initModals();
    bindForms(document);
  });
})();
