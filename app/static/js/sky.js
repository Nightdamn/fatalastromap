// Режим «Небо над горизонтом»: настоящее небо над местом рождения (или над твоим городом сейчас).
// Как планисфера: зенит в центре, горизонт по краю, север сверху, восток слева (смотришь вверх).
// Звёзды и линии созвездий — каталог J2000 (static/data/sky.json, сборка scripts/build_sky_data.py),
// прецессия к дате, затем высота и азимут по местному звёздному времени и широте.
// Планеты и звёздное время считает сервер (app/astro/calc.py → sky_view), они в #sky-params.
// Безель с румбами вращается пальцем (за кольцо) или кнопками — вместе с ним поворачивается небо.
(function () {
  "use strict";

  var params = document.getElementById("sky-params");
  var host = document.querySelector("[data-sky]");
  var W = window.FamWheel;
  if (!params || !host || !W) return;
  var P = JSON.parse(params.textContent);
  var wheel = document.querySelector(".wheel");
  var switches = document.querySelectorAll("[data-view]");
  var NATAL = !!P.natal;

  var SIZE = 640, C = 320, R_RIM = 318, R_BEZEL = 304, R_DIAL = 256, R_HOR = 250;
  var rad = Math.PI / 180;
  var NS = "http://www.w3.org/2000/svg";
  var WINDS = ["север", "северо-восток", "восток", "юго-восток", "юг", "юго-запад", "запад", "северо-запад"];
  var WINDS_SHORT = ["С", "СВ", "В", "ЮВ", "Ю", "ЮЗ", "З", "СЗ"];
  var SIGNS = ["Овна", "Тельца", "Близнецов", "Рака", "Льва", "Девы", "Весов", "Скорпиона", "Стрельца", "Козерога", "Водолея", "Рыб"];

  var built = false, svg = null, rotor = null, labels = [], turn = 0;

  // ---------- астрономия ----------
  function precess(ra0, dec0) {           // J2000 → дата, формулы Ньюкома/Лиске
    var T = (P.jd - 2451545) / 36525;
    var zeta = (2306.2181 * T + 0.30188 * T * T) / 3600 * rad;
    var z = (2306.2181 * T + 1.09468 * T * T) / 3600 * rad;
    var th = (2004.3109 * T - 0.42665 * T * T) / 3600 * rad;
    var a = ra0 * rad + zeta, d = dec0 * rad;
    var A = Math.cos(d) * Math.sin(a);
    var B = Math.cos(th) * Math.cos(d) * Math.cos(a) - Math.sin(th) * Math.sin(d);
    var Cc = Math.sin(th) * Math.cos(d) * Math.cos(a) + Math.cos(th) * Math.sin(d);
    return [(Math.atan2(A, B) + z) / rad, Math.asin(Cc) / rad];
  }
  function altaz(ra, dec) {
    var H = (P.lst - ra) * rad, d = dec * rad, f = P.lat * rad;
    var alt = Math.asin(Math.sin(f) * Math.sin(d) + Math.cos(f) * Math.cos(d) * Math.cos(H));
    var az = Math.atan2(-Math.cos(d) * Math.sin(H), Math.sin(d) * Math.cos(f) - Math.cos(d) * Math.sin(f) * Math.cos(H));
    return [alt / rad, ((az / rad) + 360) % 360];
  }
  function eclLon(ra, dec) {
    var e = P.eps * rad, a = ra * rad, d = dec * rad;
    return ((Math.atan2(Math.sin(a) * Math.cos(e) + Math.tan(d) * Math.sin(e), Math.cos(a)) / rad) + 360) % 360;
  }
  // Стереографическая проекция от зенита: горизонт — окружность R_HOR, восток слева.
  function xy(alt, az) {
    var r = R_HOR * Math.tan((90 - alt) * rad / 2);
    return [C - r * Math.sin(az * rad), C - r * Math.cos(az * rad)];
  }
  function wind(az) { return WINDS[Math.round(az / 45) % 8]; }
  function where(alt, az) { return "Высота " + Math.round(alt) + "° · " + wind(az); }

  // ---------- построение ----------
  function el(name, attrs, parent) {
    var n = document.createElementNS(NS, name);
    for (var k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  function label(parent, x, y, text, cls) {
    var t = el("text", { x: x.toFixed(1), y: y.toFixed(1), "class": cls }, parent);
    t.textContent = text;
    labels.push(t);
    return t;
  }

  function build(data) {
    svg = el("svg", { "class": "sky", viewBox: "0 0 " + SIZE + " " + SIZE, role: "group",
                      "aria-label": NATAL ? "Небо над местом рождения" : "Небо над городом сейчас" });
    // материалы и маска горизонта — те же градиенты, что у круга карты
    svg.innerHTML = wheel.querySelector("defs").outerHTML.replace(/id="m-/g, 'id="s-').replace(/url\(#m-/g, "url(#s-") +
      '<clipPath id="s-horizon"><circle cx="' + C + '" cy="' + C + '" r="' + R_HOR + '"/></clipPath>';
    el("circle", { "class": "w-rim", cx: C, cy: C, r: R_RIM, fill: "url(#s-rim)" }, svg);
    rotor = el("g", { "class": "sky-rotor" }, svg);
    var bezel = el("g", { "class": "sky-bezel" }, rotor);
    el("circle", { "class": "w-band", cx: C, cy: C, r: R_BEZEL, fill: "url(#s-steel)" }, bezel);
    var ticks = "";
    for (var a = 0; a < 360; a += 2) {
      var len = a % 10 === 0 ? 12 : 6, s = Math.sin(a * rad), c = Math.cos(a * rad);
      ticks += "M" + (C - R_BEZEL * s).toFixed(1) + " " + (C - R_BEZEL * c).toFixed(1) +
               "L" + (C - (R_BEZEL - len) * s).toFixed(1) + " " + (C - (R_BEZEL - len) * c).toFixed(1);
    }
    el("path", { "class": "w-tick", d: ticks, filter: "url(#s-engrave)" }, bezel);
    var winds = el("g", { filter: "url(#s-engrave)" }, bezel);
    for (var i = 0; i < 8; i++) {
      var az = i * 45, p = [C - 276 * Math.sin(az * rad), C - 276 * Math.cos(az * rad)];
      label(winds, p[0], p[1], WINDS_SHORT[i], i % 2 ? "sky-wind minor" : "sky-wind");
    }
    // хват безеля: за кольцо можно крутить
    el("circle", { "class": "sky-grip", cx: C, cy: C, r: (R_BEZEL + R_DIAL) / 2, "stroke-width": R_BEZEL - R_DIAL + 14 }, bezel);
    el("circle", { "class": "sky-dial", cx: C, cy: C, r: R_DIAL }, rotor);

    var sky = el("g", { "clip-path": "url(#s-horizon)" }, rotor);
    // круги высоты 30° и 60° и меридиан — тонкая сетка
    [30, 60].forEach(function (h) {
      el("circle", { "class": "sky-grid", cx: C, cy: C, r: (R_HOR * Math.tan((90 - h) * rad / 2)).toFixed(1) }, sky);
    });
    el("path", { "class": "sky-grid", d: "M" + C + " " + (C - R_HOR) + "V" + (C + R_HOR) }, sky);

    // эклиптика — путь Солнца и планет
    var ecl = [], path = "", pen = false;
    for (var L = 0; L <= 360; L += 2) {
      var e = P.eps * rad, l = L * rad;
      var ra = ((Math.atan2(Math.sin(l) * Math.cos(e), Math.cos(l)) / rad) + 360) % 360;
      var dec = Math.asin(Math.sin(e) * Math.sin(l)) / rad;
      var h = altaz(ra, dec);
      if (h[0] > -2) { var q = xy(h[0], h[1]); path += (pen ? "L" : "M") + q[0].toFixed(1) + " " + q[1].toFixed(1); pen = true; }
      else pen = false;
    }
    if (path) el("path", { "class": "sky-ecliptic", d: path }, sky);

    // созвездия: линии + подпись; зодиакальные ярче
    var zodiac = {};
    data.zodiac.forEach(function (k) { zodiac[k] = 1; });
    Object.keys(data.lines).forEach(function (id) {
      var d = "", any = false;
      data.lines[id].forEach(function (seg) {
        var started = false;
        seg.forEach(function (pt) {
          var eq = precess(pt[0], pt[1]), h = altaz(eq[0], eq[1]);
          if (h[0] < -8) { started = false; return; }
          var q = xy(h[0], h[1]);
          d += (started ? "L" : "M") + q[0].toFixed(1) + " " + q[1].toFixed(1);
          started = true;
          if (h[0] > 0) any = true;
        });
      });
      var nm = data.names[id];
      var ceq = precess(nm[1], nm[2]), ch = altaz(ceq[0], ceq[1]);
      if (!any && ch[0] <= 0) return;
      var g = el("g", { "class": "sky-con" + (zodiac[id] ? " zod" : ""), "data-el": "c-" + id, tabindex: "0", role: "button", "aria-label": nm[0] }, sky);
      if (d) { el("path", { "class": "sky-con-hit", d: d }, g); el("path", { "class": "sky-con-line", d: d }, g); }
      if (ch[0] > 4 && (zodiac[id] || nm[3] <= 2)) {
        var cq = xy(ch[0], ch[1]);
        label(g, cq[0], cq[1] + 14, nm[0], "sky-con-name");
      }
      W.info["c-" + id] = conCard(id, nm[0], ceq, ch, !!zodiac[id]);
    });

    // звёзды
    var stars = el("g", { "class": "sky-stars" }, sky);
    data.stars.forEach(function (s, i) {
      var eq = precess(s[0], s[1]), h = altaz(eq[0], eq[1]);
      if (h[0] <= 0) return;
      var q = xy(h[0], h[1]), r = Math.max(.55, 3.1 - .52 * s[2]);
      var name = data.named[i];
      if (name) {
        var g = el("g", { "class": "sky-star-g", "data-el": "st-" + i, tabindex: "0", role: "button", "aria-label": name }, stars);
        el("circle", { "class": "sky-star-hit", cx: q[0].toFixed(1), cy: q[1].toFixed(1), r: 11 }, g);
        el("circle", { "class": "sky-star bright", cx: q[0].toFixed(1), cy: q[1].toFixed(1), r: r.toFixed(2) }, g);
        label(g, q[0] + 7, q[1] - 7, name, "sky-star-name");
        W.info["st-" + i] = { title: name, meta: where(h[0], h[1]) + " · звёздная величина " + s[2].toFixed(1).replace(".", ","),
                              text: starText(name), href: NATAL ? null : "#order", cta: "Построить свою карту" };
      } else {
        el("circle", { "class": "sky-star", cx: q[0].toFixed(1), cy: q[1].toFixed(1), r: r.toFixed(2),
                       opacity: Math.min(1, 1.25 - s[2] * .14).toFixed(2) }, stars);
      }
    });

    // планеты: латунные глифы; под горизонтом — перечислим в подписи
    var below = [], sunUp = false;
    P.bodies.forEach(function (b) {
      var h = altaz(b.ra, b.dec);
      if (b.key === "sun" && h[0] > -6) sunUp = h[0] > 0;
      if (h[0] <= 0) { below.push(b.name); return; }
      var q = xy(h[0], h[1]);
      var g = el("g", { "class": "w-planet-g sky-planet" + (b.key === "sun" || b.key === "moon" ? " lum" : ""),
                        "data-el": "sp-" + b.key, tabindex: "0", role: "button", "aria-label": b.name }, sky);
      el("circle", { "class": "w-planet-hit", cx: q[0].toFixed(1), cy: q[1].toFixed(1), r: 15 }, g);
      el("circle", { "class": "w-star" + (b.key === "sun" || b.key === "moon" ? " lum" : ""), cx: q[0].toFixed(1), cy: q[1].toFixed(1), r: 3.2 }, g);
      var u = el("g", { "class": "w-planet" }, g);
      el("use", { href: "#g-" + b.key, x: (q[0] - 9).toFixed(1), y: (q[1] - 27).toFixed(1), width: 18, height: 18 }, u);
      labels.push(u);
      var base = W.info["p-" + b.key] || {};
      W.info["sp-" + b.key] = { title: b.name + (NATAL ? " в момент рождения" : " сейчас"), meta: where(h[0], h[1]),
                                text: base.text || "", href: base.href, cta: base.cta };
    });

    el("circle", { "class": "sky-horizon", cx: C, cy: C, r: R_HOR }, rotor);
    // ось прибора
    el("circle", { "class": "w-pivot", cx: C, cy: C, r: 6, fill: "url(#s-brass)" }, svg);
    // неподвижная латунная метка «вверх»: какая сторона света сейчас перед глазами
    el("path", { "class": "sky-index", d: "M" + C + " " + (C - R_RIM + 1) + "l-7 -0 7 13 7 -13z", fill: "url(#s-brass)" }, svg);

    host.querySelector(".sky-stage").appendChild(svg);
    var note = host.querySelector(".sky-note");
    var bits = [];
    if (sunUp) bits.push((NATAL ? "Солнце было над горизонтом: днём этих звёзд не видно, но они там были." : "Солнце над горизонтом: днём звёзд не видно, но они там."));
    if (below.length) bits.push("Под горизонтом: " + below.join(", ") + ".");
    if (P.noon) bits.push("Время рождения неизвестно, небо показано на полдень.");
    note.textContent = bits.join(" ");
    bindRotate();
    built = true;
  }

  function conCard(id, name, eq, h, zod) {
    var when = NATAL ? "В момент рождения " : "Сейчас ";
    var pos = h[0] > 0 ? when.toLowerCase().trim() + " над горизонтом" : "почти скрылось за горизонтом";
    var text;
    if (id === "Oph") {
      text = "Змееносец: через него тоже проходит путь Солнца, но в зодиак его не взяли. Знаков двенадцать, созвездий на эклиптике тринадцать.";
    } else if (zod) {
      var sign = SIGNS[Math.floor(eclLon(eq[0], eq[1]) / 30)];
      text = "Через это созвездие идёт путь Солнца и планет. Его центр сейчас в знаке " + sign +
             ": знаки отсчитывают от весеннего равноденствия, а оно за две тысячи лет сползло относительно звёзд.";
    } else {
      text = "В трактовках не участвует, но над тобой было именно оно.";
      if (!NATAL) text = "В трактовках не участвует, просто висит над твоим городом.";
    }
    return { title: name, meta: (h[0] > 0 ? where(h[0], h[1]) : pos), text: text,
             href: NATAL ? null : "#order", cta: "Построить свою карту" };
  }
  function starText(name) {
    if (name === "Полярная") return "Почти точно над северным полюсом мира: всё небо проворачивается вокруг неё.";
    return NATAL ? "Одна из самых ярких звёзд неба. В натальной карте не считается, но в момент рождения светила тебе именно она."
                 : "Одна из самых ярких звёзд неба. Сейчас она над твоим городом.";
  }

  // ---------- вращение ----------
  function apply() {
    rotor.setAttribute("transform", "rotate(" + turn.toFixed(2) + " " + C + " " + C + ")");
    // подписи остаются читаемыми: каждую поворачиваем обратно вокруг её точки
    labels.forEach(function (t) {
      var x, y;
      if (t.tagName === "text") { x = +t.getAttribute("x"); y = +t.getAttribute("y"); }
      else { var u = t.firstChild; x = +u.getAttribute("x") + 9; y = +u.getAttribute("y") + 9; }
      t.setAttribute("transform", "rotate(" + (-turn).toFixed(2) + " " + x + " " + y + ")");
    });
    var facing = ((turn % 360) + 360) % 360;
    host.querySelector(".sky-facing").textContent = "Сверху: " + wind(facing);
  }
  function bindRotate() {
    var grip = svg.querySelector(".sky-grip"), start = null, base = 0;
    function angle(e) {
      var r = svg.getBoundingClientRect();
      return Math.atan2(e.clientY - (r.top + r.height / 2), e.clientX - (r.left + r.width / 2)) / rad;
    }
    grip.addEventListener("pointerdown", function (e) {
      start = angle(e); base = turn; grip.setPointerCapture(e.pointerId); e.preventDefault();
      svg.classList.add("is-turning");
    });
    grip.addEventListener("pointermove", function (e) {
      if (start === null) return;
      turn = base + (angle(e) - start); apply();
    });
    function end() { start = null; svg.classList.remove("is-turning"); }
    grip.addEventListener("pointerup", end);
    grip.addEventListener("pointercancel", end);
    host.querySelectorAll("[data-turn]").forEach(function (b) {
      b.addEventListener("click", function () {
        var v = b.getAttribute("data-turn");
        animateTo(v === "0" ? 0 : turn + parseFloat(v));
      });
    });
    apply();
  }
  function animateTo(target) {
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) { turn = target; apply(); return; }
    var from = turn, t0 = performance.now(), dur = 520;
    (function step(now) {
      var k = Math.min(1, (now - t0) / dur), ease = 1 - Math.pow(1 - k, 4);
      turn = from + (target - from) * ease; apply();
      if (k < 1) requestAnimationFrame(step);
    })(t0);
  }

  // ---------- переключатель «Карта | Небо» ----------
  function show(view) {
    W.close();
    switches.forEach(function (b) { b.setAttribute("aria-pressed", b.getAttribute("data-view") === view ? "true" : "false"); });
    var sky = view === "sky";
    wheel.style.display = sky ? "none" : "";
    host.hidden = !sky;
    if (sky && !built) {
      host.classList.add("is-loading");
      fetch("/static/data/sky.json?v=1").then(function (r) { return r.json(); }).then(function (data) {
        host.classList.remove("is-loading");
        build(data);
      });
    }
  }
  switches.forEach(function (b) { b.addEventListener("click", function () { show(b.getAttribute("data-view")); }); });
})();
