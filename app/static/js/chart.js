// Страница карты: «Поделиться» и подтверждение удаления без системных окон.
(function () {
  "use strict";

  // Поделиться: системное меню на телефоне, иначе копируем ссылку и пишем об этом на кнопке.
  var share = document.querySelector("[data-share]");
  if (share) {
    var label = share.innerHTML;
    share.addEventListener("click", function () {
      var url = location.href.split("?")[0];
      if (navigator.share) {
        navigator.share({ title: document.title, url: url }).catch(function () {});
        return;
      }
      navigator.clipboard.writeText(url).then(function () {
        share.textContent = "Ссылка скопирована";
        setTimeout(function () { share.innerHTML = label; }, 2200);
      });
    });
  }

  // Удаление в два нажатия: первое меняет надпись, второе отправляет форму.
  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    var button = form.querySelector("button");
    var armed = false;
    form.addEventListener("submit", function (e) {
      if (armed) return;
      e.preventDefault();
      armed = true;
      button.textContent = form.dataset.confirm + " Нажмите ещё раз";
      setTimeout(function () { armed = false; button.textContent = "Удалить карту"; }, 4000);
    });
  });
})();
