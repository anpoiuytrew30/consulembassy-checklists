/* Пункты меню «Чек-листы» и «Какая виза нужна?» на главной: подпись и адрес по языку интерфейса. */
(function () {
    var L = {
        ru: ["/checklists/", "Чек-листы", "/navigator/", "Какая виза нужна?", "/r/cards/", "Маршрутные карты", "/reviews/", "Отзывы", "/support/", "Сообщить о проблеме"],
        en: ["/checklists/en/", "Checklists", "/navigator/en/", "Which visa?", "/r/en/cards/", "Route cards", "/reviews/en/", "Reviews", "/support/en/", "Report a problem"],
        ar: ["/checklists/ar/", "قوائم التحقق", "/navigator/ar/", "أي تأشيرة؟", "/r/ar/cards/", "بطاقات المسار", "/reviews/ar/", "آراء العملاء", "/support/ar/", "الإبلاغ عن مشكلة"]
    };
    function update() {
        var lang = "ru";
        try { lang = localStorage.getItem("language") || "ru"; } catch (e) {}
        var v = L[lang] || L.ru;
        var a = document.querySelectorAll("a[data-nvlink]");
        Array.prototype.forEach.call(a, function (el) {
            var w = el.getAttribute("data-nvlink"); var k = w === "cl" ? 0 : (w === "rc" ? 4 : (w === "rv" ? 6 : (w === "sp" ? 8 : 2)));
            el.setAttribute("href", v[k]);
            el.textContent = v[k + 1];
        });
    }
    update();
    window.addEventListener("load", update);
    setTimeout(update, 800);
    document.addEventListener("click", function (e) {
        if (e.target && e.target.closest && e.target.closest(".lang-btn")) { setTimeout(update, 60); }
    });
})();
