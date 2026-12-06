/* Sort and filter for the MCP servers table. The table works without JS; this only enhances it. */
(function () {
  "use strict";
  let table = document.getElementById("srv-table");
  if (!table) return;
  let body = table.tBodies[0];
  let rows = Array.prototype.slice.call(body.rows);
  let q = document.getElementById("srv-q");
  let kind = document.getElementById("srv-kind");
  let cat = document.getElementById("srv-cat");
  let cap = document.getElementById("srv-cap");
  let count = document.getElementById("srv-count");

  function applyFilter() {
    let term = q.value.trim().toLowerCase();
    let shown = 0;
    rows.forEach(function (r) {
      let text = r.textContent.toLowerCase();
      let ok = (!term || text.indexOf(term) !== -1) &&
        (!kind.value || r.getAttribute("data-kind") === kind.value) &&
        (!cat.value || r.getAttribute("data-cat") === cat.value) &&
        (!cap.value || r.getAttribute("data-caps").indexOf(cap.value) !== -1);
      r.hidden = !ok;
      if (ok) shown += 1;
    });
    count.textContent = "Showing " + shown + " of " + rows.length + " servers.";
  }

  function cellValue(r, idx, type) {
    let c = r.cells[idx];
    let v = c.getAttribute("data-v");
    if (v === null) v = c.textContent.trim();
    return type === "num" ? parseFloat(v) || 0 : String(v).toLowerCase();
  }

  function sortBy(th, idx) {
    let type = th.getAttribute("data-type");
    let dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
    Array.prototype.forEach.call(table.tHead.rows[0].cells, function (h) { h.removeAttribute("aria-sort"); });
    th.setAttribute("aria-sort", dir);
    let sign = dir === "ascending" ? 1 : -1;
    rows.sort(function (a, b) {
      let x = cellValue(a, idx, type);
      let y = cellValue(b, idx, type);
      if (x < y) return -1 * sign;
      if (x > y) return 1 * sign;
      return 0;
    });
    rows.forEach(function (r) { body.appendChild(r); });
  }

  Array.prototype.forEach.call(table.tHead.rows[0].cells, function (th, idx) {
    let b = th.querySelector("button");
    if (b) b.addEventListener("click", function () { sortBy(th, idx); });
  });
  [q, kind, cat, cap].forEach(function (el) {
    el.addEventListener("input", applyFilter);
    el.addEventListener("change", applyFilter);
  });
})();
