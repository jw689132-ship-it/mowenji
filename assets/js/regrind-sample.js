// This sample comparison stays in the browser. The cutoff belongs to the buyer.
(() => {
  "use strict";
  const box = document.getElementById("sample-rate");
  if (!box) return;
  const mass = box.querySelector("#sample-mass");
  const count = box.querySelector("#sample-count");
  const result = box.querySelector("output");
  const numbers = new Intl.NumberFormat(document.documentElement.lang, {maximumSignificantDigits: 5});
  function update() {
    const kg = mass.valueAsNumber;
    const pieces = count.valueAsNumber;
    const rate = pieces / kg;
    const valid = mass.validity.valid && count.validity.valid && kg > 0 &&
      Number.isSafeInteger(pieces) && pieces >= 0 && Number.isFinite(rate);
    result.textContent = valid ? numbers.format(rate) + " " + result.dataset.unit : result.dataset.error;
  }
  box.addEventListener("input", update);
  window.addEventListener("pageshow", update);
  update();
})();
