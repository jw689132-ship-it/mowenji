/**
 * KronTherm Core Frontend Logic (Bilingual: EN & ZH-CN)
 * - Hydrates centralized brand & contact info from SITE_CONFIG
 * - Preserves UTM / gclid / ttclid attribution across language switches
 * - Builds pre-filled WhatsApp inquiry links with source tracking
 * - Powers Machine Finder, Chiller Sizer, Industry Packages, Gallery, Modals, Forms
 */
(function () {
  "use strict";

  const IS_ZH = (document.documentElement.lang || "").toLowerCase().startsWith("zh");

  const CFG = window.SITE_CONFIG || {
    brandName: "KRONTHERM",
    brandTagline: "THERMAL & AUXILIARY SYSTEMS",
    brandTaglineZh: "工业温控与塑机辅机系统",
    whatsappNumber: "8600000000000",
    whatsappDisplay: "+86 000 0000 0000",
    email: "sales@krontherm.com",
    address: "No. 108 Industrial Park, Ningbo, Zhejiang, China",
    addressZh: "中国浙江省宁波市工业园区 108 号",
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

  /* ---------- 2. Language Switcher (Preserve Query Params & Hash) ---------- */
  function initLangSwitch() {
    const search = window.location.search || "";
    document.querySelectorAll("[data-lang-link]").forEach((link) => {
      const targetLang = link.getAttribute("data-lang-link");
      link.addEventListener("click", (e) => {
        try { localStorage.setItem("kt_lang", targetLang); } catch (_) {}
        if (link.classList.contains("active")) {
          e.preventDefault();
          return;
        }
        const rawHref = link.getAttribute("href");
        if (rawHref && search && !rawHref.includes("?")) {
          const hash = window.location.hash || "";
          link.setAttribute("href", rawHref + search + hash);
        }
      });
    });
  }

  /* ---------- 3. Conversion Tracking Hooks (GA4 / Google Ads / Meta / TikTok) ---------- */
  function trackConversion(eventType, detail) {
    const attr = getAttribution();
    const payload = Object.assign({ event_category: "lead", label: detail || "general", lang: IS_ZH ? "zh" : "en" }, attr);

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

  /* ---------- 4. WhatsApp Link Builder ---------- */
  function buildWhatsAppUrl(message) {
    const attr = getAttribution();
    const fallback = IS_ZH
      ? "您好，我想咨询贵司的模温机、工业冷水机或塑料粉碎机报价与选型。"
      : "Hi, I am interested in your mold temperature controllers, chillers, or granulators.";
    let fullMsg = message || fallback;
    if (attr.utm_source || attr.utm_campaign) {
      const ref = [attr.utm_source, attr.utm_campaign].filter(Boolean).join("/");
      fullMsg += ` [Ref: ${ref}]`;
    }
    return `https://wa.me/${CFG.whatsappNumber}?text=${encodeURIComponent(fullMsg)}`;
  }

  function hydrateBrandAndContacts() {
    const brandName = (IS_ZH && CFG.brandNameZh) ? CFG.brandNameZh : CFG.brandName;
    const brandTagline = (IS_ZH && CFG.brandTaglineZh) ? CFG.brandTaglineZh : CFG.brandTagline;
    const address = (IS_ZH && CFG.addressZh) ? CFG.addressZh : CFG.address;

    document.querySelectorAll("[data-brand-name]").forEach((el) => { el.textContent = brandName; });
    document.querySelectorAll("[data-brand-tagline]").forEach((el) => { el.textContent = brandTagline; });
    document.querySelectorAll("[data-wa-display]").forEach((el) => { el.textContent = CFG.whatsappDisplay; });
    document.querySelectorAll("[data-email-display]").forEach((el) => {
      el.textContent = CFG.email;
      if (el.tagName === "A") el.href = "mailto:" + CFG.email;
    });
    document.querySelectorAll("[data-address-display]").forEach((el) => { el.textContent = address; });

    document.querySelectorAll("[data-wa-msg]").forEach((link) => {
      const msg = link.getAttribute("data-wa-msg");
      link.setAttribute("href", buildWhatsAppUrl(msg));
      link.setAttribute("target", "_blank");
      link.setAttribute("rel", "noopener noreferrer");
      link.addEventListener("click", () => trackConversion("whatsapp_click", msg));
    });
  }

  /* ---------- 5. Mobile Navigation Drawer ---------- */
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

  /* ---------- 6. Tool Tabs + Machine Finder ---------- */
  function initMachineFinder() {
    const procWrap = document.getElementById("fProcBtns");
    const needWrap = document.getElementById("fNeedBtns");
    if (!procWrap || !needWrap) return;

    document.querySelectorAll(".tool-tab").forEach((tab) => {
      tab.addEventListener("click", () => {
        const target = tab.dataset.tool;
        if (!target) return;
        document.querySelectorAll(".tool-tab[data-tool]").forEach((t) => t.classList.toggle("active", t === tab));
        const pFinder = document.getElementById("panel-finder");
        const pSizer = document.getElementById("panel-sizer");
        if (pFinder) pFinder.classList.toggle("hidden", target !== "finder");
        if (pSizer) pSizer.classList.toggle("hidden", target !== "sizer");
      });
    });

    const PROCS = IS_ZH
      ? ["注塑成型", "挤出成型", "吹塑成型", "压铸成型"]
      : ["Injection Molding", "Extrusion", "Blow Molding", "Die Casting"];

    const NEEDS = IS_ZH
      ? [
          { id: "water", label: "模具控温（≤180°C 水式）" },
          { id: "oil", label: "高温油温机（≤350°C 油式）" },
          { id: "chill", label: "工艺冷却（工业冷水机）" },
          { id: "gran", label: "水口回收（塑料粉碎机）" }
        ]
      : [
          { id: "water", label: "Mold Heating (≤180°C Water)" },
          { id: "oil", label: "High-Temp Oil (≤350°C)" },
          { id: "chill", label: "Process Cooling (Chiller)" },
          { id: "gran", label: "Scrap Recycling (Granulator)" }
        ];

    const OUT = IS_ZH
      ? {
          water: {
            series: "MT-W 系列（水式模温机）",
            desc: "高压闭式水循环模温机，换热效率高、±0.1°C PID 精准控温，洁净环保无油污。",
            specs: [["最高控温", "180°C"], ["控温精度", "±0.1°C PID"], ["加热功率", "6–48 kW"], ["管路材质", "SUS 304"]]
          },
          oil: {
            series: "MT-O 系列（高温导热油模温机）",
            desc: "高温导热油控温系统，专为高温工程塑料、压延辊筒及铝/锌合金压铸模具打造。",
            specs: [["最高控温", "350°C"], ["循环泵", "高温磁力泵"], ["加热功率", "9–72 kW"], ["安全保护", "延时降温停机"]]
          },
          chill: {
            series: "AC / WC 系列（工业冷水机）",
            desc: "风冷式或水冷式工业冷水机，搭载谷轮/丹佛斯压缩机，可选 48°C 热带高温环境定制。",
            specs: [["制冷匹数", "3–200 HP"], ["出水温度", "5°C–35°C"], ["压缩机", "谷轮 / 丹佛斯"], ["交货周期", "7–15 天"]]
          },
          gran: {
            series: "GR 系列（塑料粉碎机）",
            desc: "机边或集中式塑料破碎机，采用 SKD-11 合金刀具，高效粉碎水口流道，颗粒均匀低粉尘。",
            specs: [["处理产量", "50–1500 kg/h"], ["刀具材质", "SKD-11 合金钢"], ["降噪配置", "可选静音型"], ["清机维护", "快开式料斗"]]
          }
        }
      : {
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
      document.getElementById("fResultDesc").textContent = IS_ZH ? `${fProc}：${o.desc}` : `${fProc}: ${o.desc}`;
      document.getElementById("fResultSpecs").innerHTML = o.specs
        .map(([k, v]) => `<div><div class="tool-spec-k">${k}</div><div class="tool-spec-v">${v}</div></div>`)
        .join("");

      const qText = IS_ZH ? `${fProc} — ${o.series}` : `${o.series} for ${fProc}`;
      const qBtn = document.getElementById("fQuoteBtn");
      const wBtn = document.getElementById("fWaBtn");
      if (qBtn) qBtn.dataset.quote = qText;
      if (wBtn) {
        wBtn.href = buildWhatsAppUrl(
          IS_ZH ? `您好，请发送 ${qText} 的参数表和出厂报价。` : `Hi, please send specs and price for ${qText}`
        );
      }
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

  /* ---------- 7. Chiller Capacity Sizer ---------- */
  function initChillerSizer() {
    const tonEl = document.getElementById("szTon");
    const qtyEl = document.getElementById("szQty");
    if (!tonEl || !qtyEl) return;

    const HP_STEPS = [3, 5, 8, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100];
    let coolType = "Air-Cooled";

    function calc() {
      const t = Number(tonEl.value);
      const q = Number(qtyEl.value);
      document.getElementById("szTonVal").textContent = IS_ZH ? `${t} 吨` : `${t} T`;
      document.getElementById("szQtyVal").textContent = IS_ZH ? `${q} 台` : `${q} ${q > 1 ? "Units" : "Unit"}`;

      const hpNeed = (t * q) / 60;
      const pick = HP_STEPS.find((m) => m >= hpNeed);
      const pre = coolType === "Air-Cooled" ? "AC" : "WC";
      const model = pick ? `${pre}-${pick}HP` : (IS_ZH ? "中央螺杆式冷水机" : "Central Screw Chiller");

      document.getElementById("szModel").textContent = model;
      document.getElementById("szKw").textContent = `${(hpNeed * 2.6).toFixed(1)} kW`;

      const coolLabel = coolType === "Air-Cooled"
        ? (IS_ZH ? "风冷式冷水机" : "Air-Cooled Chiller")
        : (IS_ZH ? "水冷式冷水机" : "Water-Cooled Chiller");
      const msg = IS_ZH
        ? `${coolLabel} ${model}（配套 ${q} 台 ${t}T 注塑机）`
        : `${coolLabel} ${model} (for ${q} × ${t}T machines)`;

      const qBtn = document.getElementById("szQuoteBtn");
      const wBtn = document.getElementById("szWaBtn");
      if (qBtn) qBtn.dataset.quote = msg;
      if (wBtn) {
        wBtn.href = buildWhatsAppUrl(IS_ZH ? `您好，请帮我报价：${msg}` : `Hi, please quote ${msg}`);
      }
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

  /* ---------- 8. Interactive Industry Applications ---------- */
  function initApplications() {
    const wrap = document.getElementById("appTiles");
    if (!wrap) return;
    const base = wrap.dataset.imgBase || "assets/images/";

    const APPS = IS_ZH
      ? [
          { id: "inj", name: "注塑成型", img: "app-injection.jpg", desc: "同步实现模具恒温控制、液压/模具冷却及机边水口即时粉碎回收，大幅缩短成型周期并降低废品率。", tags: ["MT-W 9–24kW 水式模温机", "AC 5–30HP 风冷冷水机", "GR 机边粉碎机"] },
          { id: "ext", name: "挤出成型", img: "app-extrusion.jpg", desc: "高精度辊筒/机筒分段加热，搭配闭式循环工艺冷却系统与边角料重型破碎回收方案。", tags: ["MT-O 300°C 油温机", "WC 螺杆式冷水机", "重型破碎机"] },
          { id: "blow", name: "吹塑成型", img: "app-blow.jpg", desc: "5°C 低温冷冻水加速瓶坯与中空容器定型，帮助吹塑产线小时产能提升最高达 20%。", tags: ["5°C 低温冷水机", "双回路模温机", "瓶坯粉碎机"] },
          { id: "die", name: "压铸成型", img: "app-diecast.jpg", desc: "最高 350°C 导热油预热并稳定铝/锌合金压铸模具温度，减少热冲击、延长模具寿命、消除开机冷隔废品。", tags: ["MT-O 350°C 高温油温机", "180°C 高温水温机", "油冷却机"] },
          { id: "rub", name: "橡胶 / 硅胶", img: "app-rubber.jpg", desc: "精准控制硫化机热板与挤出机温区，支持加热/冷却自动切换，保障产品硫化一致性。", tags: ["油式模温机", "闭式工业冷水机", "重型粉碎机"] },
          { id: "pcb", name: "PCB / 精密电子", img: "app-pcb.jpg", desc: "±0.1°C 超稳态温控，配合 304 不锈钢洁净管路与低粉尘粉碎机，满足连接器、光学镜片及层压工艺需求。", tags: ["±0.1°C 精密模温机", "不锈钢冷水机", "低粉尘粉碎机"] }
        ]
      : [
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
      document.getElementById("pkgTitle").textContent = IS_ZH
        ? `${cur.name} — 一站式辅机成套方案`
        : `${cur.name} — Integrated Auxiliary Package`;
      document.getElementById("pkgDesc").textContent = cur.desc;
      document.getElementById("pkgTags").innerHTML = cur.tags.map((t) => `<span class="tag-chip">${t}</span>`).join("");
      const btn = document.getElementById("pkgQuoteBtn");
      if (btn) {
        btn.dataset.quote = IS_ZH
          ? `${cur.name} 成套方案（${cur.tags.join(" + ")}）`
          : `${cur.name} Turnkey Package (${cur.tags.join(" + ")})`;
      }
    }

    wrap.addEventListener("click", (e) => {
      const b = e.target.closest("[data-app]");
      if (b) { curId = b.dataset.app; render(); }
    });
    render();
  }

  /* ---------- 9. Product Detail Gallery ---------- */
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

  /* ---------- 10. Quote Modal & Video Modal ---------- */
  function initModals() {
    const qModal = document.getElementById("quoteModal");
    const qBody = document.getElementById("quoteModalBody");
    const qTemplate = qBody ? qBody.innerHTML : "";

    if (qModal && qBody) {
      document.addEventListener("click", (e) => {
        const trigger = e.target.closest("[data-quote]");
        if (!trigger) return;
        e.preventDefault();
        const item = trigger.getAttribute("data-quote") || (IS_ZH ? "厂家直供报价" : "Factory Quote");
        qBody.innerHTML = qTemplate;
        const prodEl = qBody.querySelector("#modalProductName");
        const hiddenInput = qBody.querySelector("input[name='product']");
        const waLink = qBody.querySelector("#modalWaLink");
        if (prodEl) prodEl.textContent = item;
        if (hiddenInput) hiddenInput.value = item;
        if (waLink) {
          waLink.href = buildWhatsAppUrl(IS_ZH ? `您好，请帮我报价：${item}` : `Hi, please quote: ${item}`);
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

  /* ---------- 11. Unified Form Submission (Formspree / Webhook + Demo Fallback) ---------- */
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
          submitBtn.textContent = IS_ZH ? "正在提交..." : "Sending...";
        }

        const data = Object.fromEntries(new FormData(form).entries());
        const attr = getAttribution();
        const payload = Object.assign({ page: window.location.pathname, lang: IS_ZH ? "zh-CN" : "en" }, attr, data);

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
            IS_ZH
              ? `您好，我刚刚在官网提交了关于 ${data.product || "塑机辅机设备"} 的询盘，联系人：${data.name || ""}。`
              : `Hi, I just submitted an inquiry for ${data.product || "auxiliary machinery"}. My name is ${data.name || ""}.`
          );
          form.innerHTML = IS_ZH
            ? `
            <div class="form-success">
              <div class="form-success-icon">✓</div>
              <h3 style="margin-top:12px;">询盘已提交成功</h3>
              <p class="text-sm muted" style="margin:6px 0 16px;">我们的应用工程师将在 1 个工作小时内通过 WhatsApp 或邮件与您联系。</p>
              <a href="${waUrl}" target="_blank" rel="noopener noreferrer" class="btn btn-wa btn-sm">立即通过 WhatsApp 沟通 →</a>
            </div>
          `
            : `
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
          alert(
            IS_ZH
              ? "网络异常，提交失败。请直接通过 WhatsApp 联系工程师获取即时报价。"
              : "Network error sending form. Please chat with us directly on WhatsApp for immediate assistance."
          );
        }
      });
    });
  }

  /* ---------- Init ---------- */
  document.addEventListener("DOMContentLoaded", () => {
    captureAttribution();
    initLangSwitch();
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
