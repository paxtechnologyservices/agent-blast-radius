/* README badges page. Copy buttons only. Nothing is sent anywhere. */
(function () {
  "use strict";
  if (typeof document === "undefined") return;

  function init() {
    const buttons = document.querySelectorAll("button[data-copy]");
    Array.prototype.forEach.call(buttons, function (btn) {
      btn.addEventListener("click", function () {
        const src = document.getElementById(btn.getAttribute("data-copy"));
        const label = btn.getAttribute("data-label") || btn.textContent;
        if (!src) return;
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(src.textContent).then(function () {
            btn.textContent = "Copied";
            setTimeout(function () { btn.textContent = label; }, 1600);
          }, function () { btn.textContent = "Select and copy"; });
        } else {
          btn.textContent = "Select and copy";
        }
      });
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
