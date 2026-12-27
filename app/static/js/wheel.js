// Круг карты: нажатие на любой элемент (планета, знак, дом, ось, линия аспекта) открывает
// карточку с кратким смыслом и ссылкой на трактовку. Данные карточек сервер кладёт в
// <script type="application/json" id="wheel-info"> (app/wheel_info.py), ключи — data-el в SVG.
(function () {
  "use strict";

  var src = document.getElementById("wheel-info");
  var wheel = document.querySelector(".wheel");
  if (!src || !wheel) return;
  var info = JSON.parse(src.textContent);

  // Карточка: одна на страницу, живёт рядом с кругом.
  var card = document.createElement("aside");
  card.className = "wcard";
  card.setAttribute("role", "dialog");
  card.setAttribute("aria-live", "polite");
  card.hidden = true;
  card.innerHTML =
    '<button type="button" class="wcard-close" aria-label="Закрыть"><svg class="gl" aria-hidden="true"><use href="#g-close"/></svg></button>' +
    '<p class="wcard-meta"></p><h2 class="wcard-title"></h2><p class="wcard-text"></p>' +
    '<a class="wcard-link"></a>';
  (wheel.closest(".plate") || document.body).appendChild(card);
  var q = function (sel) { return card.querySelector(sel); };

  var current = null;

  function open(el) {
    var data = info[el.getAttribute("data-el")];
    if (!data) return;
    if (current) current.classList.remove("is-on");
    current = el;
    el.classList.add("is-on");
    q(".wcard-title").textContent = data.title;
    q(".wcard-meta").textContent = data.meta || "";
    q(".wcard-text").textContent = data.text || "";
    var link = q(".wcard-link");
    if (data.href && document.querySelector(data.href)) {
      link.hidden = false;
      link.href = data.href;
      link.innerHTML = "";
      link.appendChild(document.createTextNode(data.cta + " "));
      link.insertAdjacentHTML("beforeend", '<svg class="gl" aria-hidden="true"><use href="#g-arrow"/></svg>');
    } else {
      link.hidden = true;
    }
    card.hidden = false;
    requestAnimationFrame(function () { card.classList.add("is-open"); });
  }

  function close() {
    if (current) current.classList.remove("is-on");
    current = null;
    card.classList.remove("is-open");
    card.hidden = true;
  }

  wheel.addEventListener("click", function (e) {
    var el = e.target.closest("[data-el]");
    if (el) { e.stopPropagation(); open(el); }
  });
  wheel.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    var el = e.target.closest("[data-el]");
    if (el) { e.preventDefault(); open(el); }
  });
  q(".wcard-close").addEventListener("click", close);
  document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !card.hidden) close(); });
  // Тап мимо круга и карточки — закрыть.
  document.addEventListener("click", function (e) {
    if (!card.hidden && !card.contains(e.target) && !wheel.contains(e.target)) close();
  });

  // «Читать полностью»: плавно к трактовке и короткая подсветка, чтобы глаз нашёл место.
  q(".wcard-link").addEventListener("click", function (e) {
    var target = document.querySelector(this.getAttribute("href"));
    if (!target) return;
    e.preventDefault();
    close();
    target.scrollIntoView({ behavior: "smooth", block: "start" });
    history.replaceState(null, "", this.getAttribute("href"));
    target.classList.remove("is-target");
    void target.offsetWidth;
    target.classList.add("is-target");
    setTimeout(function () { target.classList.remove("is-target"); }, 2600);
  });
})();
