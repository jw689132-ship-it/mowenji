/**
 * KronTherm Geo-IP Auto-Language & Multi-Language Runtime Engine
 * Supported Languages (10):
 * - en: English (Global default / SG / PH)
 * - zh: Simplified Chinese (CN / HK / TW / MO — dedicated /zh/ pages)
 * - es: Spanish (Mexico & Latin America)
 * - vi: Vietnamese (Vietnam · Southeast Asia)
 * - th: Thai (Thailand · Southeast Asia)
 * - id: Indonesian (Indonesia · Southeast Asia)
 * - ms: Malay (Malaysia · Southeast Asia)
 * - hi: Hindi (India)
 * - ar: Arabic (Middle East & North Africa — full RTL support)
 * - tr: Turkish (Türkiye)
 *
 * Testing / Ad Campaign Query Params:
 * - ?geo=MX | SA | TR | IN | VN | TH | ID | MY | CN | US  (simulate visitor IP country)
 * - ?lang=es | ar | tr | hi | vi | th | id | ms | zh | en | auto
 */
(function () {
  "use strict";

  window.KT_LOCALES = window.KT_LOCALES || {};

  const SCRIPT_EL = document.currentScript || document.querySelector('script[src*="i18n.js"]');
  const SCRIPT_BASE = SCRIPT_EL ? SCRIPT_EL.getAttribute("src").replace(/i18n\.js(?:\?.*)?$/, "") : "assets/js/";
  const IS_ZH_PAGE = (document.documentElement.lang || "").toLowerCase().startsWith("zh");

  const LANGUAGES = [
    { code: "en", short: "EN", nativeName: "English", region: "Global / SG / PH", dir: "ltr" },
    { code: "zh", short: "中文", nativeName: "简体中文", region: "中国 / 华语区", dir: "ltr" },
    { code: "es", short: "ES", nativeName: "Español", region: "México / LatAm", dir: "ltr" },
    { code: "vi", short: "VI", nativeName: "Tiếng Việt", region: "Việt Nam · SEA", dir: "ltr" },
    { code: "th", short: "TH", nativeName: "ไทย", region: "ประเทศไทย · SEA", dir: "ltr" },
    { code: "id", short: "ID", nativeName: "Bahasa Indonesia", region: "Indonesia · SEA", dir: "ltr" },
    { code: "ms", short: "MS", nativeName: "Bahasa Melayu", region: "Malaysia · SEA", dir: "ltr" },
    { code: "hi", short: "HI", nativeName: "हिन्दी", region: "भारत · India", dir: "ltr" },
    { code: "ar", short: "AR", nativeName: "العربية", region: "الشرق الأوسط · MENA", dir: "rtl" },
    { code: "tr", short: "TR", nativeName: "Türkçe", region: "Türkiye", dir: "ltr" }
  ];

  const VALID_LANGS = new Set(LANGUAGES.map((l) => l.code));

  const COUNTRY_TO_LANG = {
    // China / Greater China
    CN: "zh", HK: "zh", MO: "zh", TW: "zh",
    // Southeast Asia
    VN: "vi",
    TH: "th",
    ID: "id", BN: "id",
    MY: "ms",
    SG: "en", PH: "en",
    // Mexico & Latin America / Spain
    MX: "es", AR: "es", CL: "es", CO: "es", PE: "es", EC: "es",
    GT: "es", CR: "es", PA: "es", DO: "es", UY: "es", PY: "es",
    BO: "es", SV: "es", HN: "es", NI: "es", VE: "es", ES: "es",
    CU: "es", PR: "es",
    // India
    IN: "hi",
    // Middle East & North Africa
    SA: "ar", AE: "ar", QA: "ar", KW: "ar", OM: "ar", BH: "ar",
    EG: "ar", JO: "ar", IQ: "ar", LB: "ar", MA: "ar", DZ: "ar",
    TN: "ar", LY: "ar", YE: "ar", SD: "ar", PS: "ar", SY: "ar",
    // Türkiye
    TR: "tr", CY: "tr"
  };

  const COUNTRY_NAMES = {
    CN: "China", HK: "Hong Kong", MO: "Macau", TW: "Taiwan",
    VN: "Vietnam", TH: "Thailand", ID: "Indonesia", MY: "Malaysia", SG: "Singapore", PH: "Philippines",
    MX: "Mexico", AR: "Argentina", CL: "Chile", CO: "Colombia", PE: "Peru", ES: "Spain",
    IN: "India",
    SA: "Saudi Arabia", AE: "UAE", QA: "Qatar", KW: "Kuwait", OM: "Oman", BH: "Bahrain",
    EG: "Egypt", JO: "Jordan", IQ: "Iraq", LB: "Lebanon", MA: "Morocco", DZ: "Algeria", TN: "Tunisia",
    TR: "Türkiye", US: "United States", GB: "United Kingdom", DE: "Germany"
  };

  const TZ_TO_COUNTRY = {
    "Asia/Shanghai": "CN", "Asia/Chongqing": "CN", "Asia/Harbin": "CN", "Asia/Urumqi": "CN",
    "Asia/Hong_Kong": "HK", "Asia/Macau": "MO", "Asia/Taipei": "TW",
    "Asia/Ho_Chi_Minh": "VN", "Asia/Saigon": "VN",
    "Asia/Bangkok": "TH",
    "Asia/Jakarta": "ID", "Asia/Makassar": "ID", "Asia/Jayapura": "ID", "Asia/Pontianak": "ID",
    "Asia/Kuala_Lumpur": "MY", "Asia/Kuching": "MY",
    "Asia/Kolkata": "IN", "Asia/Calcutta": "IN",
    "America/Mexico_City": "MX", "America/Monterrey": "MX", "America/Tijuana": "MX",
    "America/Cancun": "MX", "America/Merida": "MX", "America/Chihuahua": "MX",
    "America/Mazatlan": "MX", "America/Hermosillo": "MX", "America/Bogota": "CO",
    "America/Lima": "PE", "America/Santiago": "CL", "America/Argentina/Buenos_Aires": "AR",
    "Europe/Madrid": "ES",
    "Asia/Riyadh": "SA", "Asia/Dubai": "AE", "Asia/Qatar": "QA", "Asia/Kuwait": "KW",
    "Asia/Muscat": "OM", "Asia/Bahrain": "BH", "Africa/Cairo": "EG", "Asia/Amman": "JO",
    "Asia/Baghdad": "IQ", "Asia/Beirut": "LB", "Africa/Casablanca": "MA",
    "Africa/Algiers": "DZ", "Africa/Tunis": "TN",
    "Europe/Istanbul": "TR", "Asia/Istanbul": "TR"
  };

  const SCRIPT_FONTS = {
    ar: "https://fonts.googleapis.com/css2?family=Noto+Sans+Arabic:wght@400;500;600;700&display=swap",
    th: "https://fonts.googleapis.com/css2?family=Noto+Sans+Thai:wght@400;500;600;700&display=swap",
    hi: "https://fonts.googleapis.com/css2?family=Noto+Sans+Devanagari:wght@400;500;600;700&display=swap"
  };

  const state = {
    lang: IS_ZH_PAGE ? "zh" : "en",
    country: null,
    source: IS_ZH_PAGE ? "page" : "default",
    locale: null
  };

  const origTextMap = new WeakMap();
  const origHtmlMap = new WeakMap();
  const origAttrMap = new WeakMap();
  const loadedFonts = new Set();
  let origTitle = null;
  let origDesc = null;

  function safeGet(storage, key) {
    try { return storage.getItem(key); } catch (_) { return null; }
  }
  function safeSet(storage, key, val) {
    try { storage.setItem(key, val); } catch (_) {}
  }
  function safeRemove(storage, key) {
    try { storage.removeItem(key); } catch (_) {}
  }

  function mapCountryToLang(code) {
    if (!code) return "en";
    return COUNTRY_TO_LANG[String(code).toUpperCase()] || "en";
  }

  function detectFallbackGeo() {
    try {
      const tz = Intl.DateTimeFormat().resolvedOptions().timeZone;
      if (tz && TZ_TO_COUNTRY[tz]) {
        const c = TZ_TO_COUNTRY[tz];
        return { country: c, lang: mapCountryToLang(c), source: "timezone" };
      }
    } catch (_) {}

    const langs = (navigator.languages && navigator.languages.length ? navigator.languages : [navigator.language || "en"]);
    for (const raw of langs) {
      const base = String(raw || "").toLowerCase().split("-")[0];
      if (VALID_LANGS.has(base)) {
        return { country: null, lang: base, source: "browser" };
      }
    }
    return { country: null, lang: "en", source: "default" };
  }

  async function fetchJsonWithTimeout(url, timeoutMs) {
    const ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
    const timer = ctrl ? setTimeout(() => ctrl.abort(), timeoutMs) : null;
    try {
      const res = await fetch(url, { signal: ctrl ? ctrl.signal : undefined, cache: "no-store" });
      if (!res.ok) throw new Error("HTTP " + res.status);
      return await res.json();
    } finally {
      if (timer) clearTimeout(timer);
    }
  }

  async function detectCountryByIP() {
    const cached = safeGet(sessionStorage, "kt_geo_country");
    if (cached) {
      return { country: cached, lang: mapCountryToLang(cached), source: "ip-cache" };
    }

    const providers = [
      { url: "https://api.country.is/", parse: (d) => d && d.country },
      { url: "https://get.geojs.io/v1/ip/country.json", parse: (d) => d && d.country },
      { url: "https://ipwho.is/?fields=success,country_code", parse: (d) => d && d.success !== false && d.country_code }
    ];

    for (const p of providers) {
      try {
        const data = await fetchJsonWithTimeout(p.url, 2200);
        const cc = p.parse(data);
        if (cc && /^[A-Za-z]{2}$/.test(cc)) {
          const upper = cc.toUpperCase();
          safeSet(sessionStorage, "kt_geo_country", upper);
          return { country: upper, lang: mapCountryToLang(upper), source: "ip" };
        }
      } catch (_) {
        // Try next provider
      }
    }

    return detectFallbackGeo();
  }

  function loadScript(src) {
    return new Promise((resolve, reject) => {
      const s = document.createElement("script");
      s.src = src;
      s.async = true;
      s.onload = () => resolve();
      s.onerror = () => reject(new Error("Failed to load " + src));
      document.head.appendChild(s);
    });
  }

  function ensureScriptFont(lang) {
    const url = SCRIPT_FONTS[lang];
    if (!url || loadedFonts.has(lang)) return;
    loadedFonts.add(lang);
    const link = document.createElement("link");
    link.rel = "stylesheet";
    link.href = url;
    document.head.appendChild(link);
  }

  async function ensureLocale(lang) {
    if (lang === "en" || lang === "zh") return null;
    if (window.KT_LOCALES[lang]) return window.KT_LOCALES[lang];
    await loadScript(`${SCRIPT_BASE}locales/${lang}.js`);
    return window.KT_LOCALES[lang] || null;
  }

  function getCounterpartHref(target) {
    const el = document.querySelector(`[data-lang-link="${target}"]`);
    return el ? el.getAttribute("href") : null;
  }

  function buildTargetUrl(href, extraParams) {
    if (!href) return null;
    const params = new URLSearchParams(window.location.search);
    params.delete("geo");
    params.delete("lang");
    if (extraParams) {
      Object.keys(extraParams).forEach((k) => {
        if (extraParams[k] == null) params.delete(k);
        else params.set(k, extraParams[k]);
      });
    }
    const qs = params.toString();
    const hash = window.location.hash || "";
    const cleanHref = href.split("?")[0].split("#")[0];
    return cleanHref + (qs ? "?" + qs : "") + hash;
  }

  function norm(str) {
    return String(str || "").replace(/\s+/g, " ").trim();
  }

  function preserveEdgeSpaces(original, translated) {
    const lead = (original.match(/^\s*/) || [""])[0];
    const trail = (original.match(/\s*$/) || [""])[0];
    return lead + translated + trail;
  }

  const SKIP_IDS = new Set(["fProcBtns", "fNeedBtns", "fResultSeries", "fResultDesc", "fResultSpecs", "szTonVal", "szQtyVal", "szModel", "szKw", "appTiles", "pkgTitle", "pkgDesc", "pkgTags", "modalProductName"]);
  const ATTR_NAMES = ["placeholder", "data-quote", "data-wa-msg"];

  function translateSubtree(rootEl, lang, locale) {
    if (!rootEl || IS_ZH_PAGE) return;
    const activeLang = lang || state.lang;
    const activeLocale = locale !== undefined ? locale : state.locale;
    const dictText = (activeLocale && activeLocale.text) || {};
    const dictHtml = (activeLocale && activeLocale.html) || {};

    // 1. Mixed inline-HTML elements marked with data-i18n-html
    rootEl.querySelectorAll("[data-i18n-html]").forEach((el) => {
      if (!origHtmlMap.has(el)) origHtmlMap.set(el, el.innerHTML);
      const key = el.getAttribute("data-i18n-html");
      if (activeLang === "en") {
        el.innerHTML = origHtmlMap.get(el);
      } else if (dictHtml[key]) {
        el.innerHTML = dictHtml[key];
      }
    });

    // 2. Attributes (placeholder, data-quote, data-wa-msg)
    rootEl.querySelectorAll("[placeholder], [data-quote], [data-wa-msg]").forEach((el) => {
      if (el.closest(".lang-switch")) return;
      let saved = origAttrMap.get(el);
      if (!saved) {
        saved = {};
        ATTR_NAMES.forEach((a) => {
          if (el.hasAttribute(a)) saved[a] = el.getAttribute(a);
        });
        origAttrMap.set(el, saved);
      }
      ATTR_NAMES.forEach((a) => {
        if (saved[a] === undefined) return;
        if (activeLang === "en") {
          el.setAttribute(a, saved[a]);
        } else {
          const t = dictText[norm(saved[a])];
          if (t) el.setAttribute(a, t);
        }
      });
    });

    // 3. Text nodes
    const walker = document.createTreeWalker(rootEl, NodeFilter.SHOW_TEXT, {
      acceptNode(node) {
        const parent = node.parentElement;
        if (!parent) return NodeFilter.FILTER_REJECT;
        const tag = parent.tagName;
        if (tag === "SCRIPT" || tag === "STYLE" || tag === "NOSCRIPT") return NodeFilter.FILTER_REJECT;
        if (parent.closest("svg, .lang-switch, [data-i18n-html], [data-brand-name], [data-wa-display], [data-email-display]")) {
          return NodeFilter.FILTER_REJECT;
        }
        if (SKIP_IDS.has(parent.id)) return NodeFilter.FILTER_REJECT;
        return node.nodeValue && node.nodeValue.trim() ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT;
      }
    });

    const nodes = [];
    let cur;
    while ((cur = walker.nextNode())) nodes.push(cur);

    nodes.forEach((node) => {
      if (!origTextMap.has(node)) origTextMap.set(node, node.nodeValue);
      const orig = origTextMap.get(node);
      if (activeLang === "en") {
        node.nodeValue = orig;
      } else {
        const key = norm(orig);
        const translated = dictText[key];
        if (translated) {
          node.nodeValue = preserveEdgeSpaces(orig, translated);
        }
      }
    });
  }

  function applyDomTranslations(lang, locale) {
    if (IS_ZH_PAGE) return;

    const htmlEl = document.documentElement;
    const langInfo = LANGUAGES.find((l) => l.code === lang) || LANGUAGES[0];
    htmlEl.lang = lang;
    htmlEl.dir = langInfo.dir || "ltr";
    ensureScriptFont(lang);

    const dictText = (locale && locale.text) || {};

    // Title & meta description
    if (origTitle === null) origTitle = document.title;
    document.title = lang === "en" ? origTitle : (dictText[norm(origTitle)] || origTitle);

    const metaDesc = document.querySelector('meta[name="description"]');
    if (metaDesc) {
      if (origDesc === null) origDesc = metaDesc.getAttribute("content") || "";
      metaDesc.setAttribute("content", lang === "en" ? origDesc : (dictText[norm(origDesc)] || origDesc));
    }

    translateSubtree(document.body, lang, locale);
  }

  /* ---------- Top-Left Multi-Language Switcher Enhancement ---------- */
  function renderSwitcherUI() {
    const sw = document.querySelector(".lang-switch");
    if (!sw) return;

    const enLink = sw.querySelector('[data-lang-link="en"]');
    const zhLink = sw.querySelector('[data-lang-link="zh"]');

    // Update active state of quick EN / 中文 buttons
    if (enLink) {
      const isEn = state.lang === "en";
      enLink.classList.toggle("active", isEn);
      if (isEn) enLink.setAttribute("aria-current", "page");
      else enLink.removeAttribute("aria-current");
    }
    if (zhLink) {
      const isZh = state.lang === "zh";
      zhLink.classList.toggle("active", isZh);
      if (isZh) zhLink.setAttribute("aria-current", "page");
      else zhLink.removeAttribute("aria-current");
    }

    // Create dropdown trigger & panel once
    let trigger = sw.querySelector(".lang-more-btn");
    let menu = sw.querySelector(".lang-menu");

    if (!trigger) {
      sw.classList.add("lang-switch--multi");

      trigger = document.createElement("button");
      trigger.type = "button";
      trigger.className = "lang-switch-btn lang-more-btn";
      trigger.setAttribute("aria-haspopup", "true");
      trigger.setAttribute("aria-expanded", "false");
      trigger.setAttribute("aria-label", "More languages");
      sw.appendChild(trigger);

      menu = document.createElement("div");
      menu.className = "lang-menu";
      menu.setAttribute("role", "menu");
      sw.appendChild(menu);

      trigger.addEventListener("click", (e) => {
        e.stopPropagation();
        const open = sw.classList.toggle("open");
        trigger.setAttribute("aria-expanded", String(open));
      });

      document.addEventListener("click", (e) => {
        if (!sw.contains(e.target)) {
          sw.classList.remove("open");
          trigger.setAttribute("aria-expanded", "false");
        }
      });

      document.addEventListener("keydown", (e) => {
        if (e.key === "Escape") {
          sw.classList.remove("open");
          trigger.setAttribute("aria-expanded", "false");
        }
      });

      // Intercept quick EN / 中文 links so manual choice is saved cleanly
      if (enLink) {
        enLink.addEventListener("click", (e) => {
          e.preventDefault();
          selectLanguage("en", true);
        });
      }
      if (zhLink) {
        zhLink.addEventListener("click", (e) => {
          e.preventDefault();
          selectLanguage("zh", true);
        });
      }
    }

    const activeInfo = LANGUAGES.find((l) => l.code === state.lang) || LANGUAGES[0];
    const isOther = state.lang !== "en" && state.lang !== "zh";
    trigger.classList.toggle("active", isOther);
    trigger.innerHTML = `
      <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>
      <span>${isOther ? activeInfo.short : ""}</span>
      <svg class="lang-caret" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg>
    `;

    const ui = state.locale && state.locale.ui;
    const menuTitle = state.lang === "zh"
      ? "选择语言与地区"
      : ((ui && ui.geoMenuTitle) || "Language & Region");
    const autoLabel = state.lang === "zh"
      ? "按访客地区自动匹配 (IP)"
      : ((ui && ui.geoAutoLabel) || "Auto-detect by IP location");

    let geoBadge = "";
    if (state.country) {
      const cName = COUNTRY_NAMES[state.country] || state.country;
      const badgeText = state.lang === "zh"
        ? `识别地区：${cName} (${state.country})`
        : ((ui && ui.geoDetectedTpl) ? ui.geoDetectedTpl.replace("{country}", `${cName} (${state.country})`) : `Region: ${cName} (${state.country})`);
      geoBadge = `<span class="lang-menu-geo">${badgeText}</span>`;
    }

    menu.innerHTML = `
      <div class="lang-menu-head">
        <span>${menuTitle}</span>
        ${geoBadge}
      </div>
      <div class="lang-menu-grid">
        ${LANGUAGES.map((l) => `
          <button type="button" class="lang-opt ${l.code === state.lang ? "active" : ""}" data-select-lang="${l.code}" role="menuitem">
            <span class="lang-opt-top">
              <strong class="lang-opt-native">${l.nativeName}</strong>
              <span class="lang-opt-code">${l.short}</span>
            </span>
            <span class="lang-opt-region">${l.region}</span>
          </button>
        `).join("")}
      </div>
      <div class="lang-menu-foot">
        <button type="button" class="lang-auto-btn" data-reset-auto="1">↺ ${autoLabel}</button>
      </div>
    `;

    menu.querySelectorAll("[data-select-lang]").forEach((btn) => {
      btn.addEventListener("click", () => {
        sw.classList.remove("open");
        trigger.setAttribute("aria-expanded", "false");
        selectLanguage(btn.getAttribute("data-select-lang"), true);
      });
    });

    const resetBtn = menu.querySelector("[data-reset-auto]");
    if (resetBtn) {
      resetBtn.addEventListener("click", async () => {
        sw.classList.remove("open");
        trigger.setAttribute("aria-expanded", "false");
        safeRemove(localStorage, "kt_lang_manual");
        safeRemove(sessionStorage, "kt_geo_country");
        const detected = await detectCountryByIP();
        state.country = detected.country;
        state.source = detected.source;
        await selectLanguage(detected.lang, false);
      });
    }
  }

  let switchSeq = 0;

  async function selectLanguage(targetLang, isManual) {
    if (!VALID_LANGS.has(targetLang)) targetLang = "en";
    const mySeq = ++switchSeq;

    if (isManual) {
      safeSet(localStorage, "kt_lang_manual", targetLang);
    }

    // Navigating into /zh/
    if (targetLang === "zh") {
      if (!IS_ZH_PAGE) {
        const zhHref = getCounterpartHref("zh");
        if (zhHref) {
          window.location.href = buildTargetUrl(zhHref);
          return;
        }
      }
      state.lang = "zh";
      state.locale = null;
      renderSwitcherUI();
      return;
    }

    // Navigating out of /zh/ to EN or another dynamic locale
    if (IS_ZH_PAGE) {
      const enHref = getCounterpartHref("en");
      if (enHref) {
        if (!isManual) safeSet(sessionStorage, "kt_geo_target_lang", targetLang);
        window.location.href = buildTargetUrl(enHref);
        return;
      }
    }

    // Apply on EN base page dynamically
    try {
      const locale = targetLang === "en" ? null : await ensureLocale(targetLang);
      if (mySeq !== switchSeq) return;
      state.lang = locale ? targetLang : "en";
      state.locale = locale;
      applyDomTranslations(state.lang, state.locale);
      renderSwitcherUI();
      window.dispatchEvent(new CustomEvent("kt:langchange", {
        detail: { lang: state.lang, locale: state.locale, country: state.country }
      }));
    } catch (err) {
      if (mySeq !== switchSeq) return;
      console.warn("[KronTherm i18n] Failed to load locale:", targetLang, err);
      state.lang = "en";
      state.locale = null;
      renderSwitcherUI();
    }
  }

  async function initI18n() {
    renderSwitcherUI();

    const params = new URLSearchParams(window.location.search);
    const paramGeo = params.get("geo");
    const paramLang = params.get("lang");

    // 1. Explicit ?geo=XX simulation / campaign param
    if (paramGeo && /^[A-Za-z]{2}$/.test(paramGeo)) {
      const cc = paramGeo.toUpperCase();
      safeRemove(localStorage, "kt_lang_manual");
      safeSet(sessionStorage, "kt_geo_country", cc);
      state.country = cc;
      state.source = "geo-param";
      const mapped = mapCountryToLang(cc);
      if (mapped !== state.lang) {
        await selectLanguage(mapped, false);
        return;
      }
      renderSwitcherUI();
      return;
    }

    // 2. Explicit ?lang=xx param
    if (paramLang) {
      const lc = paramLang.toLowerCase();
      if (lc === "auto") {
        safeRemove(localStorage, "kt_lang_manual");
        safeRemove(sessionStorage, "kt_geo_country");
      } else if (VALID_LANGS.has(lc)) {
        state.source = "lang-param";
        if (lc !== state.lang) {
          await selectLanguage(lc, true);
          return;
        }
        safeSet(localStorage, "kt_lang_manual", lc);
        renderSwitcherUI();
        return;
      }
    }

    // 3. Pending geo redirect from /zh/
    const pendingGeoLang = safeGet(sessionStorage, "kt_geo_target_lang");
    if (pendingGeoLang && VALID_LANGS.has(pendingGeoLang)) {
      safeRemove(sessionStorage, "kt_geo_target_lang");
      state.country = safeGet(sessionStorage, "kt_geo_country");
      if (pendingGeoLang !== state.lang) {
        await selectLanguage(pendingGeoLang, false);
        return;
      }
    }

    // 4. Manual user preference stored in localStorage
    const manual = safeGet(localStorage, "kt_lang_manual");
    if (manual && VALID_LANGS.has(manual)) {
      state.country = safeGet(sessionStorage, "kt_geo_country");
      state.source = "manual";
      // Respect direct visits to /zh/ unless user manually chose another language via switcher
      if (IS_ZH_PAGE && manual === "zh") {
        renderSwitcherUI();
        return;
      }
      if (!IS_ZH_PAGE && manual !== "en") {
        await selectLanguage(manual, false);
        return;
      }
      renderSwitcherUI();
      return;
    }

    // 5. Direct /zh/ URL with no override stays in Chinese, while recording IP region for the dropdown badge
    if (IS_ZH_PAGE) {
      const geo = await detectCountryByIP();
      state.country = geo.country;
      state.source = geo.source;
      renderSwitcherUI();
      return;
    }

    // 6. Auto-detect visitor location by IP (with timezone & browser fallback)
    const detected = await detectCountryByIP();
    state.country = detected.country;
    state.source = detected.source;
    if (detected.lang && detected.lang !== "en") {
      await selectLanguage(detected.lang, false);
    } else {
      renderSwitcherUI();
    }
  }

  window.KT_I18N = {
    get lang() { return state.lang; },
    get locale() { return state.locale; },
    get ui() { return (state.locale && state.locale.ui) || null; },
    get country() { return state.country; },
    languages: LANGUAGES,
    selectLanguage,
    translateSubtree,
    mapCountryToLang
  };

  document.addEventListener("DOMContentLoaded", () => {
    initI18n();
  });
})();
