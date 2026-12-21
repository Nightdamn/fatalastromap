// Подтверждение опасных действий без системных окон: первое нажатие меняет надпись,
// второе (в течение 4 секунд) отправляет форму. Форма помечается data-confirm="Текст?".
(function () {
  "use strict";
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    var button = form.querySelector("button");
    var label = button.textContent;
    var timer = null;
    form.addEventListener("submit", function (e) {
      if (form.dataset.armed) return;
      e.preventDefault();
      form.dataset.armed = "1";
      button.textContent = form.dataset.confirm;
      button.classList.add("is-armed");
      timer = setTimeout(function () {
        delete form.dataset.armed;
        button.textContent = label;
        button.classList.remove("is-armed");
      }, 4000);
    });
  });
})();
