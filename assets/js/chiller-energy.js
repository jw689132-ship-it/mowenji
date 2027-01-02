// Meter deltas and production counts stay in the browser.
(() => {
  "use strict";
  const box = document.getElementById("energy-rate");
  if (!box) return;
  const energy = box.querySelector("#shift-kwh");
  const count = box.querySelector("#accepted-parts");
  const output = box.querySelector("output");
  const error = output.textContent;
  const numbers = new Intl.NumberFormat(document.documentElement.lang, {maximumSignificantDigits: 6});
  function update() {
    const kWh = energy.valueAsNumber;
    const parts = count.valueAsNumber;
    const perThousand = kWh / parts * 1000;
    const valid = energy.validity.valid && count.validity.valid &&
      kWh >= 0 && parts > 0 && Number.isSafeInteger(parts) && Number.isFinite(perThousand);
    output.textContent = valid ? numbers.format(perThousand) : error;
  }
  box.addEventListener("input", update);
  window.addEventListener("pageshow", update);
  update();
  box.hidden = false;
})();
