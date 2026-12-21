// Формы рождения: маски даты и времени, «время неизвестно», подсказки городов.
// Работает для любого числа блоков на странице: блок — элемент [data-birth],
// внутри поля с data-role="place|lat|lon|tz|time|unknown" и список [data-role=suggest].
(function () {
  "use strict";

  // Маски: ДД.ММ.ГГГГ и ЧЧ:ММ — точки и двоеточие подставляются сами.
  document.querySelectorAll("[data-mask]").forEach(function (input) {
    input.addEventListener("input", function () {
      var digits = input.value.replace(/\D/g, "");
      input.value = input.dataset.mask === "date"
        ? [digits.slice(0, 2), digits.slice(2, 4), digits.slice(4, 8)].filter(Boolean).join(".")
        : [digits.slice(0, 2), digits.slice(2, 4)].filter(Boolean).join(":");
    });
  });

  function initBlock(block) {
    var role = function (name) { return block.querySelector('[data-role="' + name + '"]'); };
    var unknown = role("unknown"), timeInput = role("time");
    if (unknown && timeInput) {
      var syncTime = function () { timeInput.disabled = unknown.checked; };
      unknown.addEventListener("change", syncTime); syncTime();
    }

    var place = role("place"), list = role("suggest");
    if (!place || !list) return;
    var lat = role("lat"), lon = role("lon"), tz = role("tz");
    var timer = null, items = [], active = -1;

    function close() { list.hidden = true; active = -1; place.setAttribute("aria-expanded", "false"); }
    function choose(c) {
      place.value = c.label;
      lat.value = c.lat.toFixed(4);
      lon.value = c.lon.toFixed(4);
      tz.value = c.tz;
      close();
    }
    function render() {
      list.innerHTML = "";
      items.forEach(function (c, i) {
        var li = document.createElement("li");
        li.textContent = c.label;
        li.setAttribute("role", "option");
        if (i === active) { li.className = "active"; li.setAttribute("aria-selected", "true"); }
        li.addEventListener("mousedown", function (e) { e.preventDefault(); choose(c); });
        list.appendChild(li);
      });
      list.hidden = items.length === 0;
      place.setAttribute("aria-expanded", items.length ? "true" : "false");
    }
    place.addEventListener("input", function () {
      // Город поменяли руками — старые координаты больше не подходят.
      lat.value = ""; lon.value = ""; tz.value = "";
      clearTimeout(timer);
      var q = place.value.trim();
      if (q.length < 2) { items = []; render(); return; }
      timer = setTimeout(function () {
        fetch("/api/cities?q=" + encodeURIComponent(q))
          .then(function (r) { return r.json(); })
          .then(function (data) { items = data; active = -1; render(); })
          .catch(function () { items = []; render(); });
      }, 200);
    });
    place.addEventListener("keydown", function (e) {
      if (list.hidden) return;
      if (e.key === "ArrowDown") { active = Math.min(active + 1, items.length - 1); render(); e.preventDefault(); }
      else if (e.key === "ArrowUp") { active = Math.max(active - 1, 0); render(); e.preventDefault(); }
      else if (e.key === "Enter" && active >= 0) { choose(items[active]); e.preventDefault(); }
      else if (e.key === "Escape") { close(); }
    });
    place.addEventListener("blur", function () { setTimeout(close, 100); });
    // Координаты ввели вручную — пояс определит сервер.
    [lat, lon].forEach(function (el) { el.addEventListener("input", function () { tz.value = ""; }); });
  }

  document.querySelectorAll("[data-birth]").forEach(initBlock);

  // Совместимость: выбрана сохранённая карта — поля новой карты прячем.
  document.querySelectorAll("[data-saved]").forEach(function (group) {
    var target = document.getElementById(group.dataset.saved);
    function sync() {
      var picked = group.querySelector("input:checked");
      if (target) target.hidden = !!(picked && picked.value);
    }
    group.addEventListener("change", sync); sync();
  });
})();
