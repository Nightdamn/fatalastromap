// Страница карты: «Поделиться». Подтверждение удаления — static/js/confirm.js.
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

})();
