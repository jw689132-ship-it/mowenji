/**
 * BoYuan SEO-Friendly Geo-IP Language Router & Top-Left 10-Language Switcher
 * - All 10 languages have dedicated static SEO URLs (/, /zh/, /es/, /vi/, /th/, /id/, /ms/, /hi/, /ar/, /tr/)
 * - Crawlers (Googlebot, Bingbot, Lighthouse, OG scrapers) are NEVER redirected
 * - Real visitors landing on / are automatically routed to their regional static language via IP (with TZ/browser fallback)
 * - Supports ?geo=MX|SA|TR|IN|VN|TH|ID|MY|CN|US and ?lang=es|ar|tr|hi|vi|th|id|ms|zh|en|auto
 */
(function () {
  "use strict";

  window.KT_LOCALES = window.KT_LOCALES || {};

  const ROOT_LANG = "zh";

  const LANGUAGES = [
    { code: "zh", htmlLang: "zh-CN", short: "中文", nativeName: "简体中文", region: "中国 / 华语区", dir: "ltr" },
    { code: "en", htmlLang: "en", short: "EN", nativeName: "English", region: "Global / SG / PH", dir: "ltr" },
    { code: "ko", htmlLang: "ko", short: "KO", nativeName: "한국어", region: "대한민국 · Korea", dir: "ltr" },
    { code: "es", htmlLang: "es", short: "ES", nativeName: "Español", region: "México / LatAm", dir: "ltr" },
    { code: "vi", htmlLang: "vi", short: "VI", nativeName: "Tiếng Việt", region: "Việt Nam · SEA", dir: "ltr" },
    { code: "th", htmlLang: "th", short: "TH", nativeName: "ไทย", region: "ประเทศไทย · SEA", dir: "ltr" },
    { code: "id", htmlLang: "id", short: "ID", nativeName: "Bahasa Indonesia", region: "Indonesia · SEA", dir: "ltr" },
    { code: "ms", htmlLang: "ms", short: "MS", nativeName: "Bahasa Melayu", region: "Malaysia · SEA", dir: "ltr" },
    { code: "hi", htmlLang: "hi", short: "HI", nativeName: "हिन्दी", region: "भारत · India", dir: "ltr" },
    { code: "ar", htmlLang: "ar", short: "AR", nativeName: "العربية", region: "الشرق الأوسط · MENA", dir: "rtl" },
    { code: "tr", htmlLang: "tr", short: "TR", nativeName: "Türkçe", region: "Türkiye", dir: "ltr" }
  ];

  const VALID_LANGS = new Set(LANGUAGES.map((l) => l.code));

  const COUNTRY_TO_LANG = {
    CN: "zh", HK: "zh", MO: "zh", TW: "zh",
    KR: "ko",
    VN: "vi",
    TH: "th",
    ID: "id", BN: "id",
    MY: "ms",
    SG: "en", PH: "en",
    MX: "es", AR: "es", CL: "es", CO: "es", PE: "es", EC: "es",
    GT: "es", CR: "es", PA: "es", DO: "es", UY: "es", PY: "es",
    BO: "es", SV: "es", HN: "es", NI: "es", VE: "es", ES: "es",
    CU: "es", PR: "es",
    IN: "hi",
    SA: "ar", AE: "ar", QA: "ar", KW: "ar", OM: "ar", BH: "ar",
    EG: "ar", JO: "ar", IQ: "ar", LB: "ar", MA: "ar", DZ: "ar",
    TN: "ar", LY: "ar", YE: "ar", SD: "ar", PS: "ar", SY: "ar",
    TR: "tr", CY: "tr"
  };

  const COUNTRY_NAMES = {
    CN: "China", HK: "Hong Kong", MO: "Macau", TW: "Taiwan",
    KR: "South Korea",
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
    "Asia/Seoul": "KR",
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

  // Detect crawlers / social link previewers so Googlebot & OG scrapers are never redirected
  const IS_BOT = /bot|crawl|spider|slurp|mediapartners|adsbot|lighthouse|pagespeed|chrome-lighthouse|bingpreview|facebookexternalhit|twitterbot|whatsapp|linkedinbot|telegrambot|applebot|yandex|baiduspider|duckduckbot/i.test(
    navigator.userAgent || ""
  );

  function detectPageLang() {
    const raw = (document.documentElement.lang || "en").toLowerCase().split("-")[0];
    return VALID_LANGS.has(raw) ? raw : "en";
  }

  function getMeta(name) {
    const el = document.querySelector(`meta[name="${name}"]`);
    return el ? (el.getAttribute("content") || "") : "";
  }

  const PAGE_LANG = detectPageLang();
  const SITE_ROOT = getMeta("kt-root");
  const PAGE_REL = getMeta("kt-page") || "index.html";

  const state = {
    lang: PAGE_LANG,
    country: null,
    source: "static"
  };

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
    if (!code) return ROOT_LANG;
    return COUNTRY_TO_LANG[String(code).toUpperCase()] || "en";
  }

  function buildLangUrl(targetLang) {
    const prefix = targetLang === ROOT_LANG ? SITE_ROOT : `${SITE_ROOT}${targetLang}/`;
    let rel = PAGE_REL;
    if (window.location.protocol !== "file:") {
      if (rel === "index.html") rel = "";
      else if (rel.endsWith("/index.html")) rel = rel.slice(0, -"index.html".length);
    }
    const base = (prefix + rel) || "./";
    const params = new URLSearchParams(window.location.search);
    params.delete("geo");
    params.delete("lang");
    const qs = params.toString();
    const hash = window.location.hash || "";
    return base + (qs ? "?" + qs : "") + hash;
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
    return { country: null, lang: ROOT_LANG, source: "default" };
  }

  function fetchProvider(p, timeoutMs, sharedControllers) {
    return new Promise((resolve, reject) => {
      const ctrl = typeof AbortController !== "undefined" ? new AbortController() : null;
      if (ctrl) sharedControllers.push(ctrl);
      const timer = setTimeout(() => {
        if (ctrl) try { ctrl.abort(); } catch (_) {}
        reject(new Error("timeout"));
      }, timeoutMs);

      fetch(p.url, { signal: ctrl ? ctrl.signal : undefined, cache: "no-store" })
        .then((res) => {
          if (!res.ok) throw new Error("HTTP " + res.status);
          return p.text ? res.text() : res.json();
        })
        .then((data) => {
          const cc = p.parse(data);
          if (cc && /^[A-Za-z]{2}$/.test(cc)) {
            const upper = cc.toUpperCase();
            if (upper !== "XX" && upper !== "T1") {
              clearTimeout(timer);
              resolve(upper);
              return;
            }
          }
          throw new Error("invalid cc");
        })
        .catch((err) => {
          clearTimeout(timer);
          reject(err);
        });
    });
  }

  function raceFirstCountry(providers, timeoutMs) {
    return new Promise((resolve) => {
      let settled = false;
      let pending = providers.length;
      const controllers = [];

      providers.forEach((p) => {
        fetchProvider(p, timeoutMs, controllers).then(
          (cc) => {
            if (settled) return;
            settled = true;
            controllers.forEach((c) => { try { c.abort(); } catch (_) {} });
            resolve(cc);
          },
          () => {
            pending -= 1;
            if (!settled && pending <= 0) {
              settled = true;
              resolve(null);
            }
          }
        );
      });
    });
  }

  async function detectCountryByIP() {
    const cached = safeGet(sessionStorage, "kt_geo_country");
    if (cached && /^[A-Za-z]{2}$/.test(cached)) {
      return { country: cached, lang: mapCountryToLang(cached), source: "ip-cache" };
    }

    const providers = [
      {
        url: "https://www.cloudflare.com/cdn-cgi/trace",
        text: true,
        parse: (t) => {
          const m = typeof t === "string" && t.match(/^loc=([A-Za-z]{2})$/m);
          return m ? m[1] : null;
        }
      },
      { url: "https://api.country.is/", parse: (d) => d && d.country },
      { url: "https://get.geojs.io/v1/ip/country.json", parse: (d) => d && d.country },
      { url: "https://ipwho.is/?fields=success,country_code", parse: (d) => d && d.success !== false && d.country_code }
    ];

    const cc = await raceFirstCountry(providers, 2500);
    if (cc) {
      safeSet(sessionStorage, "kt_geo_country", cc);
      return { country: cc, lang: mapCountryToLang(cc), source: "ip" };
    }

    return detectFallbackGeo();
  }

  function selectLanguage(targetLang, isManual, useReplace) {
    if (!VALID_LANGS.has(targetLang)) targetLang = ROOT_LANG;
    if (isManual) {
      safeSet(localStorage, "kt_lang_manual", targetLang);
    }
    if (targetLang === PAGE_LANG) {
      renderSwitcherUI();
      return;
    }
    const nextUrl = buildLangUrl(targetLang);
    if (useReplace) {
      window.location.replace(nextUrl);
    } else {
      window.location.href = nextUrl;
    }
  }

  function renderSwitcherUI() {
    const sw = document.querySelector(".lang-switch");
    if (!sw) return;

    const enLink = sw.querySelector('[data-lang-link="en"]');
    const zhLink = sw.querySelector('[data-lang-link="zh"]');

    if (enLink) {
      enLink.setAttribute("href", buildLangUrl("en"));
      const isEn = state.lang === "en";
      enLink.classList.toggle("active", isEn);
      if (isEn) enLink.setAttribute("aria-current", "page");
      else enLink.removeAttribute("aria-current");
    }
    if (zhLink) {
      zhLink.setAttribute("href", buildLangUrl("zh"));
      const isZh = state.lang === "zh";
      zhLink.classList.toggle("active", isZh);
      if (isZh) zhLink.setAttribute("aria-current", "page");
      else zhLink.removeAttribute("aria-current");
    }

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

    const locale = window.KT_LOCALES[state.lang];
    const ui = locale && locale.ui;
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

    // Use real <a href> links inside menu so crawlers and users can both discover all 10 static language URLs cleanly
    menu.innerHTML = `
      <div class="lang-menu-head">
        <span>${menuTitle}</span>
        ${geoBadge}
      </div>
      <div class="lang-menu-grid">
        ${LANGUAGES.map((l) => `
          <a href="${buildLangUrl(l.code)}" class="lang-opt ${l.code === state.lang ? "active" : ""}" data-select-lang="${l.code}" role="menuitem" hreflang="${l.htmlLang}">
            <span class="lang-opt-top">
              <strong class="lang-opt-native">${l.nativeName}</strong>
              <span class="lang-opt-code">${l.short}</span>
            </span>
            <span class="lang-opt-region">${l.region}</span>
          </a>
        `).join("")}
      </div>
      <div class="lang-menu-foot">
        <button type="button" class="lang-auto-btn" data-reset-auto="1">↺ ${autoLabel}</button>
      </div>
    `;

    menu.querySelectorAll("[data-select-lang]").forEach((link) => {
      link.addEventListener("click", (e) => {
        e.preventDefault();
        sw.classList.remove("open");
        trigger.setAttribute("aria-expanded", "false");
        selectLanguage(link.getAttribute("data-select-lang"), true);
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
        selectLanguage(detected.lang, false);
      });
    }
  }

  async function initI18n() {
    renderSwitcherUI();
    document.querySelectorAll("[data-footer-lang]").forEach((a) => {
      a.addEventListener("click", (e) => {
        e.preventDefault();
        selectLanguage(a.getAttribute("data-footer-lang"), true);
      });
    });

    // Never redirect search engine crawlers or social preview scrapers
    if (IS_BOT) return;

    const params = new URLSearchParams(window.location.search);
    const paramGeo = params.get("geo");
    const paramLang = params.get("lang");

    // 1. Explicit ?geo=XX simulation / campaign testing param
    if (paramGeo && /^[A-Za-z]{2}$/.test(paramGeo)) {
      const cc = paramGeo.toUpperCase();
      safeRemove(localStorage, "kt_lang_manual");
      safeSet(sessionStorage, "kt_geo_country", cc);
      state.country = cc;
      state.source = "geo-param";
      const mapped = mapCountryToLang(cc);
      if (mapped !== PAGE_LANG) {
        selectLanguage(mapped, false);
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
        const detectedAuto = await detectCountryByIP();
        state.country = detectedAuto.country;
        state.source = detectedAuto.source;
        if (detectedAuto.lang && detectedAuto.lang !== PAGE_LANG) {
          selectLanguage(detectedAuto.lang, false, true);
          return;
        }
        renderSwitcherUI();
        return;
      } else if (VALID_LANGS.has(lc)) {
        safeSet(localStorage, "kt_lang_manual", lc);
        if (lc !== PAGE_LANG) {
          selectLanguage(lc, true);
          return;
        }
        renderSwitcherUI();
        return;
      }
    }

    // 3. Respect manual language choice
    const manual = safeGet(localStorage, "kt_lang_manual");
    if (manual && VALID_LANGS.has(manual)) {
      state.country = safeGet(sessionStorage, "kt_geo_country");
      state.source = "manual";
      renderSwitcherUI();
      return;
    }

    // 4. Direct visit to any non-root localized folder (/en/, /vi/, /es/, /ar/, etc.) stays on that SEO page
    if (PAGE_LANG !== ROOT_LANG) {
      state.country = safeGet(sessionStorage, "kt_geo_country");
      renderSwitcherUI();
      return;
    }

    // 4.5 Never auto-redirect paid ad clicks (fbclid/gclid/gbraid/wbraid/ttclid/utm_source) so ad attribution stays instant
    if (params.has("fbclid") || params.has("gclid") || params.has("gbraid") || params.has("wbraid") || params.has("ttclid") || params.has("utm_source")) {
      renderSwitcherUI();
      return;
    }

    // 5. Visitor landing on root (default Chinese) -> auto-detect region by IP (4-provider parallel race) & route to regional language
    const detected = await detectCountryByIP();
    state.country = detected.country;
    state.source = detected.source;
    if (detected.lang && detected.lang !== PAGE_LANG) {
      selectLanguage(detected.lang, false, true);
    } else {
      renderSwitcherUI();
    }
  }

  window.KT_I18N = {
    get lang() { return state.lang; },
    get locale() { return window.KT_LOCALES[state.lang] || null; },
    get ui() {
      const loc = window.KT_LOCALES[state.lang];
      return (loc && loc.ui) || null;
    },
    get country() { return state.country; },
    languages: LANGUAGES,
    selectLanguage,
    mapCountryToLang
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initI18n);
  } else {
    initI18n();
  }
})();
