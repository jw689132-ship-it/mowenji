/**
 * BoYuan Core Frontend Logic (10-Language Static SEO Edition)
 * - Auto-loads GA4 / Google Ads / Meta Pixel / TikTok Pixel when configured in SITE_CONFIG
 * - Hydrates centralized brand & contact info from SITE_CONFIG + active static locale
 * - Captures UTM / gclid / ttclid ad parameters into sessionStorage
 * - Builds pre-filled WhatsApp inquiry links with source tracking
 * - Powers Machine Finder, Chiller Sizer, Industry Packages (WebP), Gallery (WebP), Modals, Forms
 */
(function () {
  "use strict";

  const CFG = window.SITE_CONFIG || {
    brandName: "BOYUAN",
    brandNameZh: "博远制冷设备",
    brandTagline: "REFRIGERATION & MOLD TEMPERATURE SYSTEMS",
    brandTaglineZh: "专业制冷 · 全球智造 · 定制护航",
    whatsappNumber: "8613527924231",
    whatsappDisplay: "+86 135 2792 4231",
    whatsappUrl: "https://wa.me/8613527924231?s=p",
    facebookUrl: "https://www.facebook.com/share/1Px76ThkbB/?mibextid=wwXIfr",
    lineUrl: "https://line.me/ti/p/ZYuceMzYcw",
    lineId: "ZYuceMzYcw",
    zaloUrl: "https://zaloapp.com/qr/p/1nq85luob3xya?src=qr",
    zaloName: "Lý Ngọc Linh",
    zaloId: "1nq85luob3xya",
    email: "lyl312849@gmail.com",
    address: "5F, Building 2, No. 9 Kechuang Avenue, Lilin Town, Zhongkai High-tech Zone, Huizhou, Guangdong, China",
    addressZh: "广东省惠州市仲恺高新区沥林镇科创大道9号（2号厂房）5楼",
    formEndpoint: "",
    tracking: {}
  };

  function getLang() {
    if (window.KT_I18N && window.KT_I18N.lang) return window.KT_I18N.lang;
    return (document.documentElement.lang || "en").toLowerCase().split("-")[0] || "en";
  }

  function isZh() {
    return getLang() === "zh";
  }

  function getUI() {
    const lang = getLang();
    if (window.KT_LOCALES && window.KT_LOCALES[lang] && window.KT_LOCALES[lang].ui) {
      return window.KT_LOCALES[lang].ui;
    }
    if (window.KT_I18N && window.KT_I18N.ui) return window.KT_I18N.ui;
    return null;
  }

  function tpl(str, vars) {
    return String(str).replace(/\{(\w+)\}/g, (_, k) => (vars[k] !== undefined ? vars[k] : ""));
  }

  /* ---------- 0. Auto-Load Analytics / Ad Pixels When Configured in SITE_CONFIG ---------- */
  function initTrackingScripts() {
    const tr = CFG.tracking || {};
    const primaryGtag = tr.ga4Id || tr.googleAdsId;
    if (primaryGtag && !window.gtag) {
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { window.dataLayer.push(arguments); };
      window.gtag("js", new Date());
      if (tr.ga4Id) {
        const page = new URL(location.origin + location.pathname.replace(/\/index\.html$/, "/"));
        // Retain standard campaign identifiers only, never arbitrary query strings.
        for (const [key, value] of new URLSearchParams(location.search)) {
          if (/^(utm_(source|medium|campaign|id|content|term)|gclid|gbraid|wbraid)$/.test(key)
              && /^[a-zA-Z0-9._ -]{1,120}$/.test(value) && !/\d{8,}/.test(value)) page.searchParams.set(key, value);
        }
        window.gtag("config", tr.ga4Id, {
          page_location: page.href,
          page_referrer: document.referrer ? new URL(document.referrer).origin : "",
          allow_google_signals: false, allow_ad_personalization_signals: false
        });
      }
      if (tr.googleAdsId) window.gtag("config", tr.googleAdsId);
      const s = document.createElement("script");
      s.async = true;
      s.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(primaryGtag)}`;
      document.head.appendChild(s);
    }
    if (tr.metaPixelId && !window.fbq) {
      /* eslint-disable */
      !(function (f, b, e, v, n, t, s) {
        if (f.fbq) return; n = f.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
        if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = "2.0"; n.queue = [];
        t = b.createElement(e); t.async = !0; t.src = v;
        s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
      })(window, document, "script", "https://connect.facebook.net/en_US/fbevents.js");
      /* eslint-enable */
      window.fbq("init", tr.metaPixelId);
      window.fbq("track", "PageView");
    }
    if (tr.tiktokPixelId && !window.ttq) {
      /* eslint-disable */
      !(function (w, d, t) {
        w.TiktokAnalyticsObject = t;
        var ttq = (w[t] = w[t] || []);
        ttq.methods = ["page", "track", "identify", "instances", "debug", "on", "off", "once", "ready", "alias", "group", "enableCookie", "disableCookie"];
        ttq.setAndDefer = function (t, e) { t[e] = function () { t.push([e].concat(Array.prototype.slice.call(arguments, 0))); }; };
        for (var i = 0; i < ttq.methods.length; i++) ttq.setAndDefer(ttq, ttq.methods[i]);
        ttq.instance = function (t) { for (var e = ttq._i[t] || [], n = 0; n < ttq.methods.length; n++) ttq.setAndDefer(e, ttq.methods[n]); return e; };
        ttq.load = function (e, n) {
          var i = "https://analytics.tiktok.com/i18n/pixel/events.js";
          ttq._i = ttq._i || {}; ttq._i[e] = []; ttq._i[e]._u = i;
          ttq._t = ttq._t || {}; ttq._t[e] = +new Date();
          ttq._o = ttq._o || {}; ttq._o[e] = n || {};
          var o = d.createElement("script"); o.type = "text/javascript"; o.async = !0; o.src = i + "?sdkid=" + encodeURIComponent(e) + "&lib=" + t;
          var a = d.getElementsByTagName("script")[0]; a.parentNode.insertBefore(o, a);
        };
      })(window, document, "ttq");
      /* eslint-enable */
      window.ttq.load(tr.tiktokPixelId);
      window.ttq.page();
    }

    // Fire ViewContent on product detail pages & ad landing pages for Meta/TikTok retargeting
    const ktPageMeta = document.querySelector('meta[name="kt-page"]');
    const ktPage = ktPageMeta ? (ktPageMeta.getAttribute("content") || "") : "";
    if (ktPage !== "products/index.html" && (ktPage.startsWith("products/") || ktPage.startsWith("lp/"))) {
      const contentName = document.title || ktPage;
      const contentType = ktPage.startsWith("lp/") ? "landing_page" : "product";
      if (typeof window.fbq === "function") {
        window.fbq("track", "ViewContent", { content_name: contentName, content_category: contentType, content_ids: [ktPage], content_type: "product" });
      }
      if (typeof window.ttq === "object" && typeof window.ttq.track === "function") {
        window.ttq.track("ViewContent", { content_name: contentName, content_type: "product", content_id: ktPage });
      }
      if (typeof window.gtag === "function") {
        window.gtag("event", "view_item", { items: [{ item_id: ktPage, item_name: contentName, item_category: contentType }], lang: getLang() });
      }
    }
  }

  /* ---------- 1. Capture Organic + Ad UTM / Click IDs & Source Channel ---------- */
  function inferSourceChannel(attr) {
    const src = (attr.utm_source || "").toLowerCase();
    const med = (attr.utm_medium || "").toLowerCase();
    const ref = (attr.referrer || document.referrer || "").toLowerCase();
    if (attr.gclid || (src.includes("google") && (med.includes("cpc") || med.includes("ppc") || med.includes("paid")))) return "Google Ads";
    if (attr.fbclid || src.includes("facebook") || src === "fb" || src.includes("instagram") || src === "ig" || src.includes("meta")) return "Facebook / Meta";
    if (attr.ttclid || src.includes("tiktok") || src === "tt") return "TikTok";
    if (src) return attr.utm_medium ? `${attr.utm_source} (${attr.utm_medium})` : attr.utm_source;
    if (!ref || ref === "direct") return "Direct / Bookmark / QR";
    if (ref.includes("google.")) return "Google Organic SEO";
    if (ref.includes("bing.")) return "Bing Organic SEO";
    if (ref.includes("naver.")) return "Naver SEO";
    if (ref.includes("yahoo.")) return "Yahoo SEO";
    if (ref.includes("baidu.")) return "Baidu SEO";
    if (ref.includes("facebook.") || ref.includes("fb.com") || ref.includes("instagram.")) return "Facebook Organic";
    if (ref.includes("tiktok.")) return "TikTok Organic";
    if (ref.includes("youtube.") || ref.includes("youtu.be")) return "YouTube";
    if (ref.includes("linkedin.")) return "LinkedIn";
    try { return new URL(ref).hostname.replace(/^www\./, ""); } catch (_) { return "Referral"; }
  }

  function isAppsScriptEndpoint(url) {
    return /script\.google\.com\/macros\/s\//i.test(String(url || "").trim());
  }

  function captureAttribution() {
    const params = new URLSearchParams(window.location.search);
    const keys = ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "gclid", "fbclid", "ttclid"];
    let existing = {};
    try {
      const raw = sessionStorage.getItem("kt_attribution");
      if (raw) existing = JSON.parse(raw) || {};
    } catch (_) {}

    const next = Object.assign({}, existing);
    if (!next.landing_page) next.landing_page = window.location.pathname;
    if (!next.referrer) {
      const ref = document.referrer || "";
      next.referrer = (ref && !ref.includes(window.location.hostname)) ? ref : "direct";
    }
    if (!next.first_visit_at) next.first_visit_at = new Date().toISOString();

    keys.forEach((k) => {
      const v = params.get(k);
      if (v) next[k] = v;
    });
    next.source_channel = inferSourceChannel(next);
    try { sessionStorage.setItem("kt_attribution", JSON.stringify(next)); } catch (_) {}
  }

  function getAttribution() {
    try {
      const raw = sessionStorage.getItem("kt_attribution");
      if (raw) {
        const obj = JSON.parse(raw) || {};
        if (!obj.source_channel) obj.source_channel = inferSourceChannel(obj);
        return obj;
      }
    } catch (_) {}
    const fallback = {
      landing_page: window.location.pathname,
      referrer: document.referrer || "direct"
    };
    fallback.source_channel = inferSourceChannel(fallback);
    return fallback;
  }

  function formatChinaTime(date) {
    try {
      return new Intl.DateTimeFormat("zh-CN", {
        timeZone: "Asia/Shanghai",
        hour12: false,
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
        second: "2-digit"
      }).format(date);
    } catch (_) {
      return date.toISOString();
    }
  }

  function getClientEnv() {
    let tz = "";
    try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (_) {}
    return {
      device: /Mobi|Android|iPhone|iPad/i.test(navigator.userAgent || "") ? "Mobile" : "Desktop",
      timezone: tz,
      browser_lang: navigator.language || ""
    };
  }

  async function postToWebhook(endpoint, payload) {
    const bodyStr = JSON.stringify(payload);
    if (isAppsScriptEndpoint(endpoint)) {
      // Google Apps Script Web App rejects OPTIONS preflight; text/plain avoids CORS preflight!
      // An unreadable response may already have written the lead. Never replay it.
      const res = await fetch(endpoint, {
        method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" },
        body: bodyStr, redirect: "follow", signal: AbortSignal.timeout(20000)
      });
      if (res.ok) {
        const reply = await res.json();
        if (reply && (reply.ok === true || reply.success === true || reply.status === "success")) {
          return { ok: true, mode: "apps_script" };
        }
      }
      throw new Error("Google Sheets Webhook returned non-OK status");
    }

    const res = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: bodyStr
    });
    if (!res.ok) throw new Error("Form endpoint returned status " + res.status);
    return { ok: true, mode: "json" };
  }

  function logChannelClickToSheet(eventType, detail, attr) {
    const endpoint = String(CFG.formEndpoint || "").trim();
    if (!endpoint || CFG.trackClicksToSheet === false || !isAppsScriptEndpoint(endpoint)) return;
    if (eventType === "generate_lead") return;
    const now = new Date();
    const clickPayload = Object.assign({
      event_type: "channel_click",
      clicked_at_utc: now.toISOString(),
      clicked_at_cn: formatChinaTime(now),
      channel: eventType,
      detail: String(detail || "").slice(0, 180),
      lang: getLang(),
      page: window.location.pathname,
      page_title: document.title,
      source_channel: attr.source_channel || inferSourceChannel(attr),
      landing_page: attr.landing_page || window.location.pathname,
      referrer: attr.referrer || "direct",
      utm_source: attr.utm_source || "",
      utm_campaign: attr.utm_campaign || ""
    }, getClientEnv());
    try {
      const bodyStr = JSON.stringify(clickPayload);
      if (navigator.sendBeacon) {
        const blob = new Blob([bodyStr], { type: "text/plain;charset=utf-8" });
        navigator.sendBeacon(endpoint, blob);
      } else {
        fetch(endpoint, {
          method: "POST",
          mode: "no-cors",
          keepalive: true,
          headers: { "Content-Type": "text/plain;charset=utf-8" },
          body: bodyStr
        }).catch(() => {});
      }
    } catch (_) {}
  }

  /* ---------- 2. Conversion Tracking Hooks (GA4 / Google Ads / Meta / TikTok / Google Sheets) ---------- */
  function aiSource(attr) {
    let host = "";
    try { host = new URL(attr.referrer).hostname; } catch (_) {}
    const source = (attr.utm_source || host).toLowerCase().replace(/^www\./, "");
    return new Map([["chatgpt.com","chatgpt"],["chat.openai.com","chatgpt"],
      ["perplexity.ai","perplexity"],["gemini.google.com","gemini"],
      ["copilot.microsoft.com","copilot"],["claude.ai","claude"]]).get(source);
  }

  function trackConversion(eventType, detail) {
    const attr = getAttribution();
    const payload = { lang: getLang(), site_page: document.querySelector('meta[name="kt-page"]')?.content || "unknown" };

    if (typeof window.gtag === "function") {
      const ai = aiSource(attr);
      if (ai) payload.ai_source = ai;
      window.gtag("event", eventType, payload);
      if (CFG.tracking && CFG.tracking.googleAdsLeadLabel && eventType === "generate_lead") {
        window.gtag("event", "conversion", { send_to: CFG.tracking.googleAdsLeadLabel });
      }
    }
    if (typeof window.fbq === "function") {
      const isContactEvt = ["whatsapp_click", "messenger_click", "line_click", "zalo_click", "facebook_click"].includes(eventType);
      window.fbq("track", isContactEvt ? "Contact" : "Lead", { content_name: detail });
    }
    if (typeof window.ttq === "object" && typeof window.ttq.track === "function") {
      const isContactEvt = ["whatsapp_click", "messenger_click", "line_click", "zalo_click", "facebook_click"].includes(eventType);
      window.ttq.track(isContactEvt ? "Contact" : "SubmitForm", { content_name: detail });
    }
    logChannelClickToSheet(eventType, detail, attr);
  }

  /* ---------- 3. WhatsApp Link Builder ---------- */
  function buildWhatsAppUrl(message) {
    const attr = getAttribution();
    const ui = getUI();
    const fallback = ui && ui.waDefault
      ? ui.waDefault
      : (isZh()
          ? "您好，我想咨询贵司的模温机、工业冷水机或塑料粉碎机报价与选型。"
          : "Hi, I am interested in your mold temperature controllers, chillers, or granulators.");
    let fullMsg = message || fallback;
    if (attr.utm_source || attr.utm_campaign) {
      const ref = [attr.utm_source, attr.utm_campaign].filter(Boolean).join("/");
      fullMsg += ` [Ref: ${ref}]`;
    }
    return `https://wa.me/${CFG.whatsappNumber}?s=p&text=${encodeURIComponent(fullMsg)}`;
  }

  function hydrateBrandAndContacts() {
    const ui = getUI();
    const zh = isZh();
    const brandName = (zh && CFG.brandNameZh) ? CFG.brandNameZh : CFG.brandName;
    const brandTagline = (ui && ui.brandTagline)
      ? ui.brandTagline
      : ((zh && CFG.brandTaglineZh) ? CFG.brandTaglineZh : CFG.brandTagline);
    const address = (ui && ui.address)
      ? ui.address
      : ((zh && CFG.addressZh) ? CFG.addressZh : CFG.address);

    document.querySelectorAll("[data-brand-name]").forEach((el) => { el.textContent = brandName; });
    document.querySelectorAll("[data-brand-tagline]").forEach((el) => { el.textContent = brandTagline; });
    document.querySelectorAll("[data-wa-display]").forEach((el) => { el.textContent = CFG.whatsappDisplay; });
    document.querySelectorAll("[data-email-display]").forEach((el) => {
      el.textContent = CFG.email;
      if (el.tagName === "A") el.href = "mailto:" + CFG.email;
    });
    document.querySelectorAll("[data-address-display]").forEach((el) => { el.textContent = address; });
    document.querySelectorAll("[data-line-id]").forEach((el) => { if (CFG.lineId) el.textContent = CFG.lineId; });
    document.querySelectorAll("[data-zalo-name]").forEach((el) => { if (CFG.zaloName) el.textContent = CFG.zaloName; });
    document.querySelectorAll("[data-zalo-id]").forEach((el) => { if (CFG.zaloId) el.textContent = CFG.zaloId; });

    if (CFG.prices) {
      const sym = CFG.prices.symbol || "$";
      document.querySelectorAll("[data-price-val]").forEach((el) => {
        const key = el.getAttribute("data-price-val");
        const val = CFG.prices[key];
        if (val !== undefined && val !== null && val !== "") {
          const num = Number(val);
          el.textContent = Number.isFinite(num) ? `${sym}${num.toLocaleString("en-US")}` : `${sym}${val}`;
        }
      });
    }

    // Route static links, calculator results, rebuilt modals and dispatch buttons alike.
    const phone = navigator.userAgentData?.mobile ||
      /iPhone|iPod|Android.*Mobile|Windows Phone/i.test(navigator.userAgent);
    const waSelector = '[data-wa-msg], [data-qr-zoom="whatsapp"], [data-dispatch="waUrl"], a[href^="https://wa.me/"], [data-wa-desktop]';
    if (!isZh()) {
      document.addEventListener("click", (e) => {
        const el = e.target.closest(waSelector);
        if (!el) return;
        if (!phone) {
          e.preventDefault();
          e.stopImmediatePropagation();
          openQrZoomLightbox("whatsapp");
        } else if (el.matches('[data-qr-zoom="whatsapp"]')) {
          e.preventDefault();
          e.stopImmediatePropagation();
          trackConversion("whatsapp_click", "qr_mobile");
          location.assign(CFG.whatsappUrl);
        }
      }, true);
      if (!phone) {
        const makeQrButton = (a) => {
          a.dataset.waDesktop = "1";
          a.removeAttribute("href");
          a.removeAttribute("target");
          a.setAttribute("role", "button");
          a.tabIndex = 0;
          a.style.cursor = "pointer";
        };
        const links = 'a[href^="https://wa.me/"]';
        document.addEventListener("keydown", (e) => {
          if ((e.key === "Enter" || e.key === " ") && e.target.closest("a[data-wa-desktop]")) {
            e.preventDefault();
            e.target.closest("a[data-wa-desktop]").click();
          }
        });
        new MutationObserver((changes) => {
          for (const change of changes) {
            if (change.type === "attributes") {
              if (change.target.matches(links)) makeQrButton(change.target);
            } else for (const node of change.addedNodes) {
              if (node.matches?.(links)) makeQrButton(node);
              node.querySelectorAll?.(links).forEach(makeQrButton);
            }
          }
        }).observe(document.body, {childList:true, subtree:true, attributes:true, attributeFilter:["href"]});
        document.querySelectorAll(links).forEach(makeQrButton);
      }
    }

    document.querySelectorAll("[data-wa-msg]").forEach((link) => {
      const msg = link.getAttribute("data-wa-msg");
      link.setAttribute("href", buildWhatsAppUrl(msg));
      link.setAttribute("target", "_blank");
      link.setAttribute("rel", "noopener noreferrer");
      if (link.dataset.waBound !== "1") {
        link.dataset.waBound = "1";
        link.addEventListener("click", () => trackConversion("whatsapp_click", link.getAttribute("data-wa-msg")));
      }
    });

    function openQrZoomLightbox(kind) {
      const isWa = kind === "whatsapp";
      const isLine = kind === "line";
      const rootMeta = document.querySelector('meta[name="kt-root"]');
      const siteRoot = rootMeta ? rootMeta.getAttribute("content") : "";
      const imgWebp = siteRoot + (isWa ? "assets/images/whatsapp-qr.webp" : (isLine ? "assets/images/line-qr.webp" : "assets/images/zalo-qr.webp?v=2"));
      const imgJpg = siteRoot + (isWa ? "assets/images/whatsapp-qr.jpg" : (isLine ? "assets/images/line-qr.jpg" : "assets/images/zalo-qr.jpg?v=2"));
      const badgeCls = isWa ? "intl-qr-card-badge--wa" : (isLine ? "intl-qr-card-badge--line" : "intl-qr-card-badge--zalo");
      const badgeTxt = isWa ? "WhatsApp QR" : (isLine ? "LINE QR" : "Zalo QR");
      const titleTxt = isWa ? "WhatsApp Official" : (isLine ? "LINE Official" : ("Zalo · " + (CFG.zaloName || "Lý Ngọc Linh")));
      const idLabel = isWa ? "WhatsApp:" : "ID:";
      const idVal = isWa ? (CFG.whatsappDisplay || "+86 135 2792 4231") : (isLine ? (CFG.lineId || "ZYuceMzYcw") : (CFG.zaloId || "1nq85luob3xya"));
      const copyDefaultTxt = isWa ? "Copy Number" : "Copy ID";

      let modal = document.getElementById("qrZoomModal");
      if (!modal) {
        modal = document.createElement("div");
        modal.id = "qrZoomModal";
        modal.className = "modal-backdrop";
        modal.setAttribute("role", "dialog");
        modal.setAttribute("aria-modal", "true");
        modal.setAttribute("aria-label", "QR Code Zoom");
        modal.innerHTML =
          '<div class="modal-dialog qr-lightbox-dialog">' +
            '<button type="button" class="modal-close" aria-label="Close">×</button>' +
            '<span id="qrZoomBadge" class="intl-qr-card-badge"></span>' +
            '<h3 id="qrZoomTitle" class="h3" style="margin-top:8px;font-size:1.05rem;"></h3>' +
            '<div class="qr-lightbox-img"><picture><source id="qrZoomWebp" type="image/webp"><img id="qrZoomImg" alt="QR Code" width="640" height="640"></picture></div>' +
            '<div class="qr-lightbox-id"><span id="qrZoomIdLabel">ID:</span><strong id="qrZoomIdVal"></strong></div>' +
            '<div class="qr-lightbox-actions">' +
              '<button type="button" id="qrZoomCopyBtn" class="qr-copy-btn">Copy ID</button>' +
            '</div>' +
          '</div>';
        document.body.appendChild(modal);
        const closeLb = () => modal.classList.remove("open");
        modal.querySelector(".modal-close").addEventListener("click", closeLb);
        modal.addEventListener("click", (ev) => {
          if (ev.target === modal) closeLb();
        });
        document.addEventListener("keydown", (ev) => {
          if (ev.key === "Escape" && modal.classList.contains("open")) closeLb();
        });
      }

      const badgeEl = modal.querySelector("#qrZoomBadge");
      badgeEl.className = "intl-qr-card-badge " + badgeCls;
      badgeEl.textContent = badgeTxt;
      modal.querySelector("#qrZoomTitle").textContent = titleTxt;
      modal.querySelector("#qrZoomWebp").setAttribute("srcset", imgWebp);
      const imgEl = modal.querySelector("#qrZoomImg");
      imgEl.setAttribute("src", imgJpg);
      imgEl.setAttribute("alt", titleTxt + " QR Code");
      const idLblEl = modal.querySelector("#qrZoomIdLabel");
      if (idLblEl) idLblEl.textContent = idLabel;
      modal.querySelector("#qrZoomIdVal").textContent = idVal;

      const copyBtn = modal.querySelector("#qrZoomCopyBtn");
      copyBtn.textContent = copyDefaultTxt;
      copyBtn.onclick = () => {
        const done = () => {
          copyBtn.textContent = "Copied ✓ (" + idVal + ")";
          setTimeout(() => { copyBtn.textContent = copyDefaultTxt; }, 2000);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(idVal).then(done).catch(done);
        } else {
          const ta = document.createElement("textarea");
          ta.value = idVal;
          document.body.appendChild(ta);
          ta.select();
          try { document.execCommand("copy"); } catch (_) {}
          ta.remove();
          done();
        }
      };

      modal.classList.add("open");
      trackConversion(isWa ? "whatsapp_qr_zoom" : (isLine ? "line_qr_zoom" : "zalo_qr_zoom"), idVal);
    }

    document.querySelectorAll("[data-qr-zoom]").forEach((el) => {
      if (el.dataset.qrZoomBound === "1") return;
      el.dataset.qrZoomBound = "1";
      const kind = el.getAttribute("data-qr-zoom");
      el.addEventListener("click", (e) => {
        e.preventDefault();
        openQrZoomLightbox(kind);
      });
      if (el.tagName !== "BUTTON") {
        el.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            el.click();
          }
        });
      }
    });

    document.querySelectorAll("[data-fb-link]").forEach((link) => {
      const fUrl = (CFG.facebookUrl || "https://www.facebook.com/share/1Px76ThkbB/?mibextid=wwXIfr").trim();
      link.setAttribute("href", fUrl);
      link.setAttribute("target", "_blank");
      link.setAttribute("rel", "noopener noreferrer");
      if (link.dataset.fbBound !== "1") {
        link.dataset.fbBound = "1";
        link.addEventListener("click", () => trackConversion("facebook_click", document.title || "facebook"));
      }
    });

    document.querySelectorAll("[data-messenger-link]").forEach((link) => {
      const mUrl = (CFG.messengerUrl || CFG.facebookUrl || "").trim();
      if (mUrl) {
        link.setAttribute("href", mUrl);
        link.setAttribute("target", "_blank");
        link.setAttribute("rel", "noopener noreferrer");
        if (link.dataset.msgBound !== "1") {
          link.dataset.msgBound = "1";
          link.addEventListener("click", () => trackConversion("messenger_click", document.title || "messenger"));
        }
      } else {
        link.setAttribute("href", "#lp-form");
        if (link.dataset.msgBound !== "1") {
          link.dataset.msgBound = "1";
          link.addEventListener("click", (e) => {
            const form = document.getElementById("lp-form");
            if (form) {
              e.preventDefault();
              form.scrollIntoView({ behavior: "smooth", block: "start" });
              const waIn = form.querySelector("input[name='whatsapp']") || form.querySelector("input[name='name']");
              if (waIn) setTimeout(() => waIn.focus(), 400);
            }
          });
        }
      }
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

    document.querySelectorAll(".tool-tab[data-tool]").forEach((tab) => {
      tab.addEventListener("click", () => {
        const target = tab.dataset.tool;
        document.querySelectorAll(".tool-tab[data-tool]").forEach((t) => t.classList.toggle("active", t === tab));
        const pFinder = document.getElementById("panel-finder");
        const pSizer = document.getElementById("panel-sizer");
        if (pFinder) pFinder.classList.toggle("hidden", target !== "finder");
        if (pSizer) pSizer.classList.toggle("hidden", target !== "sizer");
      });
    });

    const EN_PROCS = ["Injection Molding", "Extrusion", "Blow Molding", "Die Casting"];
    const ZH_PROCS = ["注塑成型", "挤出成型", "吹塑成型", "压铸成型"];

    const EN_NEEDS = {
      water: "Mold Heating (≤180°C Water)",
      oil: "High-Temp Oil (≤350°C)",
      chill: "Process Cooling (Chiller)",
      gran: "Scrap Recycling (Granulator)"
    };
    const ZH_NEEDS = {
      water: "模具控温（≤180°C 水式）",
      oil: "高温油温机（≤350°C 油式）",
      chill: "工艺冷却（工业冷水机）",
      gran: "水口回收（塑料粉碎机）"
    };

    const EN_OUT = {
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

    const ZH_OUT = {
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
    };

    const NEED_IDS = ["water", "oil", "chill", "gran"];
    let fProcIdx = 0;
    let fNeed = "water";

    function render() {
      const ui = getUI();
      const zh = isZh();
      const procs = (ui && ui.finderProcs) ? ui.finderProcs : (zh ? ZH_PROCS : EN_PROCS);
      const needsMap = (ui && ui.finderNeeds) ? ui.finderNeeds : (zh ? ZH_NEEDS : EN_NEEDS);
      const outMap = (ui && ui.finderOut) ? ui.finderOut : (zh ? ZH_OUT : EN_OUT);

      procWrap.innerHTML = procs.map(
        (p, idx) => `<button type="button" class="choice-btn ${idx === fProcIdx ? "active" : ""}" data-fp-idx="${idx}">${p}</button>`
      ).join("");
      needWrap.innerHTML = NEED_IDS.map(
        (id) => `<button type="button" class="choice-btn ${id === fNeed ? "active" : ""}" data-fn="${id}">${needsMap[id]}</button>`
      ).join("");

      const procName = procs[fProcIdx] || procs[0];
      const o = outMap[fNeed];
      document.getElementById("fResultSeries").textContent = o.series;
      document.getElementById("fResultDesc").textContent = zh ? `${procName}：${o.desc}` : `${procName}: ${o.desc}`;
      document.getElementById("fResultSpecs").innerHTML = o.specs
        .map(([k, v]) => `<div><div class="tool-spec-k">${k}</div><div class="tool-spec-v">${v}</div></div>`)
        .join("");

      const qText = (ui && ui.finderQuoteTpl)
        ? tpl(ui.finderQuoteTpl, { series: o.series, proc: procName })
        : (zh ? `${procName} — ${o.series}` : `${o.series} for ${procName}`);
      const waText = (ui && ui.finderWaTpl)
        ? tpl(ui.finderWaTpl, { qText })
        : (zh ? `您好，请发送 ${qText} 的参数表和出厂报价。` : `Hi, please send specs and price for ${qText}`);

      const qBtn = document.getElementById("fQuoteBtn");
      const wBtn = document.getElementById("fWaBtn");
      if (qBtn) qBtn.dataset.quote = qText;
      if (wBtn) {
        if (zh) wBtn.dataset.quote = qText;
        else wBtn.href = buildWhatsAppUrl(waText);
      }
    }

    procWrap.addEventListener("click", (e) => {
      const b = e.target.closest("[data-fp-idx]");
      if (b) { fProcIdx = Number(b.dataset.fpIdx); render(); }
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
      const ui = getUI();
      const zh = isZh();
      const t = Number(tonEl.value);
      const q = Number(qtyEl.value);

      const tonUnit = (ui && ui.sizerTonUnit) ? ui.sizerTonUnit : (zh ? "吨" : "T");
      const unitLabel = ui
        ? (q > 1 ? ui.sizerUnitPlural : ui.sizerUnitSingle)
        : (zh ? "台" : (q > 1 ? "Units" : "Unit"));

      document.getElementById("szTonVal").textContent = `${t} ${tonUnit}`;
      document.getElementById("szQtyVal").textContent = `${q} ${unitLabel}`;

      const loadKw = (t * q / 60) * 2.9;
      const hpNeed = loadKw / 2.85;
      const pick = HP_STEPS.find((m) => m >= hpNeed);
      const pre = coolType === "Air-Cooled" ? "AC" : "WC";
      const centralLabel = (ui && ui.sizerCentral) ? ui.sizerCentral : (zh ? "中央螺杆式冷水机" : "Central Screw Chiller");
      const model = pick && pick < 40 ? `${pre}-${Math.max(pre === "WC" ? 5 : 3, pick)}HP` : centralLabel;

      document.getElementById("szModel").textContent = model;
      document.getElementById("szKw").textContent = `${loadKw.toFixed(1)} kW`;

      const coolLabel = coolType === "Air-Cooled"
        ? ((ui && ui.sizerAir) ? ui.sizerAir : (zh ? "风冷式冷水机" : "Air-Cooled Chiller"))
        : ((ui && ui.sizerWater) ? ui.sizerWater : (zh ? "水冷式冷水机" : "Water-Cooled Chiller"));

      const msg = (ui && ui.sizerMsgTpl)
        ? tpl(ui.sizerMsgTpl, { cool: coolLabel, model, qty: q, ton: t })
        : (zh ? `${coolLabel} ${model}（配套 ${q} 台 ${t}T 注塑机）` : `${coolLabel} ${model} (for ${q} × ${t}T machines)`);
      const waText = (ui && ui.sizerWaTpl)
        ? tpl(ui.sizerWaTpl, { msg })
        : (zh ? `您好，请帮我报价：${msg}` : `Hi, please quote ${msg}`);

      const qBtn = document.getElementById("szQuoteBtn");
      const wBtn = document.getElementById("szWaBtn");
      if (qBtn) qBtn.dataset.quote = msg;
      if (wBtn) {
        if (zh) wBtn.dataset.quote = msg;
        else wBtn.href = buildWhatsAppUrl(waText);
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

  /* ---------- 7. Interactive Industry Applications (WebP + Explicit Dimensions) ---------- */
  function initApplications() {
    const wrap = document.getElementById("appTiles");
    if (!wrap) return;
    const base = wrap.dataset.imgBase || "assets/images/";

    const APP_IDS = [
      { id: "inj", img: "app-injection.jpg" },
      { id: "ext", img: "app-extrusion.jpg" },
      { id: "blow", img: "app-blow.jpg" },
      { id: "die", img: "app-diecast.jpg" },
      { id: "rub", img: "app-rubber.jpg" },
      { id: "pcb", img: "app-pcb.jpg" }
    ];

    const EN_APPS = {
      inj: { name: "Injection Molding", desc: "Synchronize mold thermal stability, hydraulic/mold chilling, and beside-press sprue recycling to shorten cycle time and cut scrap.", tags: ["MT-W 9–24kW", "AC Chiller 5–30HP", "GR Beside-Press"] },
      ext: { name: "Extrusion", desc: "Uniform roller and barrel heating paired with continuous closed-loop process cooling and edge-trim granulation.", tags: ["MT-O 300°C", "WC Screw Chiller", "Heavy Crusher"] },
      blow: { name: "Blow Molding", desc: "Low-temperature 5°C chilled water accelerates bottle & container solidification, increasing hourly output by up to 20%.", tags: ["5°C Chiller", "Dual-Zone MTC", "Bottle Granulator"] },
      die: { name: "Die Casting", desc: "Pre-heat and stabilize aluminum & zinc dies up to 350°C to reduce thermal shock, extend die life, and eliminate startup scrap.", tags: ["MT-O 350°C", "180°C Water MTC", "Oil Cooler"] },
      rub: { name: "Rubber", desc: "Accurate vulcanizing press and extruder thermal loops with automated heating-to-cooling changeover.", tags: ["Oil Type MTC", "Closed-Loop Chiller", "Heavy Granulator"] },
      pcb: { name: "PCB / Precision", desc: "Ultra-stable ±0.1°C temperature control for connectors, optical lenses, and multi-layer lamination presses.", tags: ["±0.1°C Precision MTC", "Stainless Chiller", "Low-Dust Granulator"] }
    };

    const ZH_APPS = {
      inj: { name: "注塑成型", desc: "同步实现模具恒温控制、液压/模具冷却及机边水口即时粉碎回收，大幅缩短成型周期并降低废品率。", tags: ["MT-W 9–24kW 水式模温机", "AC 5–30HP 风冷冷水机", "GR 机边粉碎机"] },
      ext: { name: "挤出成型", desc: "高精度辊筒/机筒分段加热，搭配闭式循环工艺冷却系统与边角料重型破碎回收方案。", tags: ["MT-O 300°C 油温机", "WC 螺杆式冷水机", "重型破碎机"] },
      blow: { name: "吹塑成型", desc: "5°C 低温冷冻水加速瓶坯与中空容器定型，帮助吹塑产线小时产能提升最高达 20%。", tags: ["5°C 低温冷水机", "双回路模温机", "瓶坯粉碎机"] },
      die: { name: "压铸成型", desc: "最高 350°C 导热油预热并稳定铝/锌合金压铸模具温度，减少热冲击、延长模具寿命、消除开机冷隔废品。", tags: ["MT-O 350°C 高温油温机", "180°C 高温水温机", "油冷却机"] },
      rub: { name: "橡胶 / 硅胶", desc: "精准控制硫化机热板与挤出机温区，支持加热/冷却自动切换，保障产品硫化一致性。", tags: ["油式模温机", "闭式工业冷水机", "重型粉碎机"] },
      pcb: { name: "PCB / 精密电子", desc: "±0.1°C 超稳态温控，配合 304 不锈钢洁净管路与低粉尘粉碎机，满足连接器、光学镜片及层压工艺需求。", tags: ["±0.1°C 精密模温机", "不锈钢冷水机", "低粉尘粉碎机"] }
    };

    let curId = "inj";
    function render() {
      const ui = getUI();
      const zh = isZh();
      const appMap = (ui && ui.apps) ? ui.apps : (zh ? ZH_APPS : EN_APPS);

      wrap.innerHTML = APP_IDS.map((meta) => {
        const a = appMap[meta.id] || EN_APPS[meta.id];
        const webp = meta.img.replace(/\.jpg$/i, ".webp");
        return `<button type="button" class="app-tile ${meta.id === curId ? "active" : ""}" data-app="${meta.id}">
          <div class="app-tile-img"><picture><source srcset="${base}${webp}" type="image/webp"><img src="${base}${meta.img}" alt="${a.name}" width="1200" height="805" loading="lazy" decoding="async"></picture></div>
          <div class="app-tile-name">${a.name}</div>
        </button>`;
      }).join("");

      const cur = appMap[curId] || EN_APPS[curId];
      document.getElementById("pkgTitle").textContent = (ui && ui.pkgTitleTpl)
        ? tpl(ui.pkgTitleTpl, { name: cur.name })
        : (zh ? `${cur.name} — 一站式辅机成套方案` : `${cur.name} — Integrated Auxiliary Package`);
      document.getElementById("pkgDesc").textContent = cur.desc;
      document.getElementById("pkgTags").innerHTML = cur.tags.map((t) => `<span class="tag-chip">${t}</span>`).join("");

      const btn = document.getElementById("pkgQuoteBtn");
      if (btn) {
        btn.dataset.quote = (ui && ui.pkgQuoteTpl)
          ? tpl(ui.pkgQuoteTpl, { name: cur.name, tags: cur.tags.join(" + ") })
          : (zh ? `${cur.name} 成套方案（${cur.tags.join(" + ")}）` : `${cur.name} Turnkey Package (${cur.tags.join(" + ")})`);
      }
    }

    wrap.addEventListener("click", (e) => {
      const b = e.target.closest("[data-app]");
      if (b) { curId = b.dataset.app; render(); }
    });
    render();
  }

  /* ---------- 8. Product Detail Gallery (Supports <picture> WebP) ---------- */
  function initGallery() {
    const mainImg = document.getElementById("pdMainImg");
    const thumbs = document.querySelectorAll(".pd-thumb");
    if (!mainImg || thumbs.length === 0) return;
    const mainSource = mainImg.parentElement && mainImg.parentElement.tagName === "PICTURE"
      ? mainImg.parentElement.querySelector('source[type="image/webp"]')
      : null;

    thumbs.forEach((btn) => {
      btn.addEventListener("click", () => {
        const src = btn.getAttribute("data-src");
        if (src) {
          mainImg.src = src;
          if (mainSource) mainSource.srcset = src.replace(/\.jpg(\?.*)?$/i, ".webp$1");
        }
        thumbs.forEach((t) => t.classList.toggle("active", t === btn));
      });
    });
  }

  /* ---------- 9. Quote Modal & Video Modal ---------- */
  function initModals() {
    const qModal = document.getElementById("quoteModal");
    const qBody = document.getElementById("quoteModalBody");
    const qOrigTemplate = qBody ? qBody.innerHTML : "";

    if (qModal && qBody) {
      document.addEventListener("click", (e) => {
        const trigger = e.target.closest("[data-quote]");
        if (!trigger) return;
        e.preventDefault();
        const ui = getUI();
        const zh = isZh();
        const fallback = (ui && ui.modalDefaultQuote) ? ui.modalDefaultQuote : (zh ? "厂家直供报价" : "Factory Quote");
        const item = trigger.getAttribute("data-quote") || fallback;
        qBody.innerHTML = qOrigTemplate;
        const prodEl = qBody.querySelector("#modalProductName");
        const hiddenInput = qBody.querySelector("input[name='product']");
        const waLink = qBody.querySelector("#modalWaLink");
        if (prodEl) prodEl.textContent = item;
        if (hiddenInput) hiddenInput.value = item;
        if (waLink) {
          const waMsg = (ui && ui.modalWaTpl)
            ? tpl(ui.modalWaTpl, { item })
            : (zh ? `您好，请帮我报价：${item}` : `Hi, please quote: ${item}`);
          waLink.href = buildWhatsAppUrl(waMsg);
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

  /* ---------- 10. Unified Form Submission (Google Sheets Webhook / Formspree + Zero-Loss Fallback) ---------- */
  function buildRichInquiryText(p) {
    const parts = [
      `[BoYuan Quote Request · ${p.lead_id}]`,
      p.product ? `Equipment: ${p.product}` : "",
      p.name ? `Name: ${p.name}` : "",
      p.whatsapp ? `WhatsApp/Phone: ${p.whatsapp}` : "",
      p.email ? `Email: ${p.email}` : "",
      p.country ? `Country: ${p.country}` : "",
      p.buyer_type ? `Buyer Type: ${p.buyer_type}` : "",
      p.voltage ? `Voltage: ${p.voltage}` : "",
      p.quantity ? `Quantity: ${p.quantity}` : "",
      p.message ? `Requirements: ${p.message}` : "",
      `Page: ${p.page} (${p.lang.toUpperCase()})`
    ];
    return parts.filter(Boolean).join("\n");
  }

  function escapeHtml(s) {
    return String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  }

  const equipmentLabels = {
    en: "Equipment needed|Mold temperature controller|Industrial chiller|Plastic granulator|Complete auxiliary line|Other equipment|Help me choose",
    ko: "필요한 장비|금형 온도 조절기|산업용 냉각기|플라스틱 분쇄기|주변기기 일체|기타 장비|장비 선정 상담",
    es: "Equipo que necesita|Termorregulador de moldes|Enfriador industrial|Molino para plástico|Línea completa de equipos auxiliares|Otro equipo|Necesito asesoría para elegir",
    vi: "Thiết bị cần mua|Máy điều nhiệt khuôn|Máy làm lạnh nước công nghiệp|Máy nghiền nhựa|Trọn bộ thiết bị phụ trợ|Thiết bị khác|Cần tư vấn chọn máy",
    th: "อุปกรณ์ที่ต้องการ|เครื่องควบคุมอุณหภูมิแม่พิมพ์|ชิลเลอร์อุตสาหกรรม|เครื่องบดพลาสติก|ชุดอุปกรณ์เสริมครบชุด|อุปกรณ์อื่น ๆ|ต้องการคำแนะนำในการเลือกเครื่อง",
    id: "Peralatan yang dibutuhkan|Pengontrol suhu cetakan|Chiller industri|Mesin penghancur plastik|Paket lengkap peralatan pendukung|Peralatan lain|Perlu bantuan memilih",
    ms: "Peralatan diperlukan|Pengawal suhu acuan|Penyejuk industri|Mesin penghancur plastik|Set lengkap peralatan tambahan|Peralatan lain|Perlukan bantuan memilih",
    hi: "कौन सी मशीन चाहिए?|मोल्ड तापमान नियंत्रक|औद्योगिक चिलर|प्लास्टिक ग्रैनुलेटर|सहायक उपकरणों का पूरा सेट|अन्य उपकरण|चयन में मदद चाहिए",
    ar: "المعدات المطلوبة|جهاز التحكم بدرجة حرارة القالب|مبرد صناعي|كسارة بلاستيك|خط كامل للمعدات المساعدة|معدات أخرى|أحتاج إلى مساعدة في الاختيار",
    tr: "İhtiyaç duyduğunuz ekipman|Kalıp şartlandırıcı|Endüstriyel soğutucu|Plastik kırma makinesi|Komple yardımcı ekipman seti|Diğer ekipman|Seçim için destek istiyorum"
  };

  function addEquipmentChoice(form) {
    if (isZh() || form.querySelector('select[name="message"]')) return;
    const [label, ...choices] = (equipmentLabels[getLang()] || equipmentLabels.en).split("|");
    const existing = form.querySelector('select[name="product"]');
    if (existing) {
      existing.prepend(new Option(label, "", true, true));
      choices.slice(-2).forEach(text => existing.add(new Option(text, text)));
      return;
    }
    const field = document.createElement("label");
    field.className = "field";
    field.style.minWidth = "0";
    field.textContent = label;
    const select = document.createElement("select");
    select.name = "equipment";
    select.style.cssText = "width:100%;max-width:100%;min-width:0";
    const context = form.elements.product?.value;
    select.add(new Option(context || "—", ""));
    choices.forEach(text => select.add(new Option(text, text)));
    field.append(select);
    form.prepend(field);
  }

  function bindForms(root) {
    (root || document).querySelectorAll("form.lead-form").forEach((form) => {
      if (form.dataset.bound === "1") return;
      form.dataset.bound = "1";
      addEquipmentChoice(form);

      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        const ui = getUI();
        const zh = isZh();
        const submitBtn = form.querySelector("button[type='submit']");
        const phone = form.elements.namedItem("whatsapp");
        const email = form.elements.namedItem("email");
        if (phone && email && !phone.value.trim() && !email.value.trim()) {
          email.setCustomValidity("Enter a phone number or an email address.");
          email.reportValidity();
          email.setCustomValidity("");
          return;
        }
        const origText = submitBtn ? submitBtn.textContent : "";
        if (submitBtn) {
          submitBtn.disabled = true;
          submitBtn.textContent = (ui && ui.formSending) ? ui.formSending : (zh ? "正在提交..." : "Sending...");
        }

        const data = Object.fromEntries(new FormData(form).entries());
        const attr = getAttribution();
        const now = new Date();
        const leadId = "BY-" + now.toISOString().slice(0, 10).replace(/-/g, "") + "-" + Math.random().toString(36).slice(2, 6).toUpperCase();
        const env = getClientEnv();
        const prod = data.equipment || (data.product || "").trim() || ((ui && ui.formDefaultProduct) ? ui.formDefaultProduct : (zh ? "塑机辅机设备" : "Mold Temp Controller / Chiller / Granulator"));

        const payload = {
          event_type: "lead_submit",
          lead_id: leadId,
          submitted_at_utc: now.toISOString(),
          submitted_at_cn: formatChinaTime(now),
          lang: getLang(),
          page: window.location.pathname,
          page_url: window.location.href,
          page_title: document.title,
          source_channel: attr.source_channel || inferSourceChannel(attr),
          landing_page: attr.landing_page || window.location.pathname,
          referrer: attr.referrer || document.referrer || "direct",
          utm_source: attr.utm_source || "",
          utm_medium: attr.utm_medium || "",
          utm_campaign: attr.utm_campaign || "",
          utm_term: attr.utm_term || "",
          utm_content: attr.utm_content || "",
          gclid: attr.gclid || "",
          fbclid: attr.fbclid || "",
          ttclid: attr.ttclid || "",
          device: env.device,
          timezone: env.timezone,
          browser_lang: env.browser_lang,
          name: (data.name || "").trim(),
          whatsapp: (data.whatsapp || "").trim(),
          email: (data.email || "").trim(),
          country: (data.country || "").trim(),
          buyer_type: (data.buyer_type || "").trim(),
          product: prod,
          voltage: (data.voltage || "").trim(),
          quantity: (data.quantity || "").trim(),
          message: (data.message || "").trim()
        };

        const summaryText = buildRichInquiryText(payload);
        const waUrl = buildWhatsAppUrl(summaryText);
        const mailSubject = encodeURIComponent(`[BoYuan Quote ${leadId}] ${prod} — ${payload.name || "Website Buyer"}`);
        const mailBody = encodeURIComponent(summaryText);
        const mailtoUrl = `mailto:${CFG.email || "lyl312849@gmail.com"}?subject=${mailSubject}&body=${mailBody}`;

        // Keep private prefilled messages out of outbound link analytics.
        form.addEventListener("click", (event) => {
          const action = event.target.closest("[data-dispatch]")?.dataset.dispatch;
          if (action === "waUrl") window.open(waUrl, "_blank", "noopener,noreferrer");
          if (action === "mailtoUrl") window.location.href = mailtoUrl;
        });
        // Save resilient local backup so buyer never loses typed details
        try {
          const hist = JSON.parse(localStorage.getItem("boyuan_lead_history") || "[]");
          hist.unshift(payload);
          localStorage.setItem("boyuan_lead_history", JSON.stringify(hist.slice(0, 10)));
        } catch (_) {}

        const endpoint = String(CFG.formEndpoint || "").trim();
        let deliveredToWebhook = false;

        try {
          if (endpoint) {
            await postToWebhook(endpoint, payload);
            deliveredToWebhook = true;
          }

          if (deliveredToWebhook) trackConversion("generate_lead", prod || window.location.pathname);

          const cta = (ui && ui.formSuccessWa) ? ui.formSuccessWa : (zh ? "立即通过 WhatsApp 沟通 →" : "Fast-Track on WhatsApp →");

          if (deliveredToWebhook) {
            const title = (ui && ui.formSuccessTitle) ? ui.formSuccessTitle : (zh ? "询盘已提交成功" : "Inquiry Received");
            const desc = (ui && ui.formSuccessDesc) ? ui.formSuccessDesc : (zh ? "我们的应用工程师将在 1 个工作小时内通过 WhatsApp 或邮件与您联系。" : "Your quote request has been logged with our engineering team. Expect a reply via WhatsApp or email within 1 business hour.");
            form.innerHTML = `
              <div class="form-success">
                <div class="form-success-icon">✓</div>
                <h3 style="margin-top:12px;">${escapeHtml(title)}</h3>
                <div class="form-ref-badge">Ref: ${escapeHtml(leadId)}</div>
                <p class="text-sm muted" style="margin:8px 0 16px;">${escapeHtml(desc)}</p>
                <div class="form-dispatch-actions">
                  <button type="button" data-dispatch="waUrl" class="btn btn-wa btn-sm">${escapeHtml(cta)}</button>
                </div>
              </div>
            `;
          } else {
            // Zero-Loss Direct Dispatch mode when formEndpoint is not yet pasted (never silently swallow leads!)
            form.innerHTML = `
              <div class="form-success">
                <div class="form-success-icon">→</div>
                <h3 style="margin-top:12px;">One-Click Send to BoYuan Engineer</h3>
                <div class="form-ref-badge">Ref: ${escapeHtml(leadId)}</div>
                <p class="text-sm muted" style="margin:8px 0 12px;">Your details are pre-filled below. Tap WhatsApp or Email to send immediately to our Huizhou factory engineer (reply within 1 hour):</p>
                <div class="form-dispatch-actions">
                  <button type="button" data-dispatch="waUrl" class="btn btn-wa btn-sm">Send via WhatsApp (Fastest) →</button>
                  <button type="button" data-dispatch="mailtoUrl" class="btn btn-primary btn-sm">Send via Email (${escapeHtml(CFG.email)})</button>
                  <button type="button" class="form-copy-btn" data-copy-inquiry>Copy Details</button>
                </div>
              </div>
            `;
            const copyBtn = form.querySelector("[data-copy-inquiry]");
            if (copyBtn) {
              copyBtn.addEventListener("click", () => {
                if (navigator.clipboard && navigator.clipboard.writeText) {
                  navigator.clipboard.writeText(summaryText).then(() => {
                    copyBtn.textContent = "Copied ✓";
                    setTimeout(() => { copyBtn.textContent = "Copy Details"; }, 1800);
                  }).catch(() => {});
                }
              });
            }
          }
        } catch (err) {
          if (submitBtn) {
            submitBtn.disabled = false;
            submitBtn.textContent = origText;
          }
          // Network failure fallback: offer instant pre-filled WhatsApp & Email instead of losing the lead
          form.innerHTML = `
            <div class="form-success">
              <div class="form-success-icon">!</div>
              <h3 style="margin-top:12px;">Confirm your request</h3>
              <div class="form-ref-badge">Ref: ${escapeHtml(leadId)}</div>
              <p class="text-sm muted" style="margin:8px 0 12px;">Receipt could not be confirmed. Send your request directly with the same reference:</p>
              <div class="form-dispatch-actions">
                <button type="button" data-dispatch="waUrl" class="btn btn-wa btn-sm">Send via WhatsApp →</button>
                <button type="button" data-dispatch="mailtoUrl" class="btn btn-primary btn-sm">Send via Email (${escapeHtml(CFG.email)})</button>
              </div>
            </div>
          `;
        }
      });
    });
  }

  /* ---------- 11. Category Filter Tabs (Sub-models & Guides) ---------- */
  function initFilterTabs() {
    document.querySelectorAll("[data-filter-group]").forEach((bar) => {
      const group = bar.getAttribute("data-filter-group");
      const items = document.querySelectorAll(`[data-filter-item="${group}"]`);
      if (!items.length) return;
      bar.querySelectorAll("[data-filter]").forEach((btn) => {
        btn.addEventListener("click", () => {
          const val = btn.getAttribute("data-filter");
          bar.querySelectorAll("[data-filter]").forEach((b) => b.classList.toggle("active", b === btn));
          items.forEach((el) => {
            const cat = el.getAttribute("data-cat") || "";
            el.classList.toggle("hidden-card", val !== "all" && cat !== val);
          });
        });
      });
    });
  }

  /* ---------- 12. Real Workshop Video Slots & LP Quick-Model Selector ---------- */
  function toEmbedUrl(raw) {
    if (!raw) return null;
    const s = String(raw).trim();
    if (/youtube\.com\/watch\?v=([^&]+)/i.test(s)) {
      return `https://www.youtube.com/embed/${RegExp.$1}?autoplay=1&rel=0`;
    }
    if (/youtu\.be\/([^?]+)/i.test(s)) {
      return `https://www.youtube.com/embed/${RegExp.$1}?autoplay=1&rel=0`;
    }
    if (/youtube\.com\/embed\//i.test(s) || /player\.vimeo\.com/i.test(s)) return s;
    return null;
  }

  function initWorkshopVideos() {
    const videos = CFG.videos || {};
    const rootMeta = document.querySelector('meta[name="kt-root"]');
    const siteRoot = rootMeta ? (rootMeta.getAttribute("content") || "") : "";

    document.querySelectorAll("[data-video-slot]").forEach((card) => {
      const key = card.getAttribute("data-video-slot");
      const mediaUrl = videos[key] || "";
      const stage = card.querySelector(".video-stage");
      const btn = card.querySelector("[data-play-slot]");
      if (!btn || !stage) return;

      btn.addEventListener("click", () => {
        if (mediaUrl) {
          const embed = toEmbedUrl(mediaUrl);
          if (embed) {
            stage.innerHTML = `<iframe src="${embed}" title="BoYuan Workshop Video" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen style="width:100%;height:100%;border:0;"></iframe>`;
            return;
          }
          const src = /^https?:\/\//i.test(mediaUrl) ? mediaUrl : (siteRoot + mediaUrl.replace(/^\/+/, ""));
          stage.innerHTML = `<video src="${src}" controls autoplay playsinline style="width:100%;height:100%;object-fit:cover;background:#000;"></video>`;
          return;
        }
        const vModal = document.getElementById("videoModal");
        if (vModal) vModal.classList.add("open");
      });
    });
  }

  function initLpQuickModels() {
    document.querySelectorAll("[data-lp-model]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const model = btn.getAttribute("data-lp-model");
        const form = document.getElementById("lp-form");
        if (form) {
          const prodInput = form.querySelector("input[name='product']");
          if (prodInput && model) prodInput.value = model;
          const sel = form.querySelector("select[name='message']");
          if (sel && model) {
            let opt = Array.from(sel.options).find((o) => o.value === model);
            if (!opt) {
              opt = document.createElement("option");
              opt.value = model;
              opt.textContent = model;
              sel.insertBefore(opt, sel.firstChild);
            }
            sel.value = model;
          }
          form.scrollIntoView({ behavior: "smooth", block: "start" });
          const nameInput = form.querySelector("input[name='name']");
          if (nameInput) setTimeout(() => nameInput.focus(), 450);
        }
      });
    });
  }

  function initWeChatDock() {
    document.querySelectorAll("[data-wechat-toggle]").forEach((btn) => {
      const wrap = btn.closest(".pc-float-wechat");
      if (!wrap) return;
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const isOpen = wrap.classList.toggle("open");
        btn.setAttribute("aria-expanded", String(isOpen));
        if (isOpen) trackConversion("wechat_click", "pc_float_qr");
      });
    });
    document.addEventListener("click", (e) => {
      document.querySelectorAll(".pc-float-wechat.open").forEach((wrap) => {
        if (!wrap.contains(e.target)) {
          wrap.classList.remove("open");
          const b = wrap.querySelector("[data-wechat-toggle]");
          if (b) b.setAttribute("aria-expanded", "false");
        }
      });
    });
  }

  /* ---------- Init ---------- */
  function boot() {
    initTrackingScripts();
    captureAttribution();
    const ai = aiSource(getAttribution());
    if (ai && typeof window.gtag === "function") {
      window.gtag("event", "ai_page_view", { ai_source: ai, lang: getLang() });
    }
    hydrateBrandAndContacts();
    initMobileNav();
    initMachineFinder();
    initChillerSizer();
    initApplications();
    initGallery();
    initFilterTabs();
    initWorkshopVideos();
    initLpQuickModels();
    initWeChatDock();
    initModals();
    bindForms(document);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
