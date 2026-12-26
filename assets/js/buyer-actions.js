// Loaded only on the localized pilot pages. Keep the existing submission
// handler and its acknowledgement-based generate_lead event in main.js.
(() => {
  "use strict";
  const page = document.querySelector('meta[name="kt-page"]').content;
  const lang = document.documentElement.lang;
  function measure(event, action) {
    if (typeof window.gtag === "function") {
      window.gtag("event", event, { lang, site_page: page, action_type: action });
    }
  }

  // Delegation also handles a fresh copy of the dialog on each opening.
  document.addEventListener("submit", (event) => {
    const form = event.target;
    if (!form.matches("form.lead-form")) return;
    const phone = form.elements.namedItem("whatsapp");
    const email = form.elements.namedItem("email");
    const hint = form.querySelector("[data-contact-hint]");
    if (hint && phone && email && !phone.value.trim() && !email.value.trim()) {
      event.preventDefault();
      event.stopPropagation();
      phone.setCustomValidity(hint.textContent);
      phone.reportValidity();
      phone.setCustomValidity("");
    }
  }, true);

  // main.js normally uses the selected equipment in place of the quote.
  // Preserve the original selection or sizing result alongside the message.
  document.addEventListener("formdata", (event) => {
    if (!event.target.matches("#quoteModal form.lead-form")) return;
    const data = event.formData;
    const context = data.get("product");
    if (context && data.get("equipment") && context !== data.get("equipment")) {
      data.set("message", [context, data.get("message")].filter(Boolean).join("\n"));
    }
  });

  let started = false;
  function calculatorStart(event) {
    if (!started && event.target.closest("#mtcCalcForm, #chillerCalcForm")) {
      started = true;
      measure("calculator_start", "input");
    }
  }
  document.addEventListener("input", calculatorStart);
  document.addEventListener("change", calculatorStart);
  window.addEventListener("click", (event) => {
    const target = event.target.closest("[data-guide-action] [data-action], [data-quote], #resMtcWa, #resChWa, [data-calc-mode]");
    if (!target) return;
    if (target.hasAttribute("data-calc-mode")) calculatorStart(event);
    if (target.dataset.action) measure("guide_action", target.dataset.action);
    if (target.hasAttribute("data-quote") && document.querySelector("#quoteModal.open")) {
      measure("quote_open", target.dataset.action || (target.closest("main") ? "content" : "navigation"));
    }
    if (target.matches("#resMtcWa, #resChWa")) measure("calculator_contact", "whatsapp");
  });
})();
