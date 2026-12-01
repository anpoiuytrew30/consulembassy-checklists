/* Пункты меню «Чек-листы» и «Какая виза нужна?» на главной: подпись и адрес по языку интерфейса. */
(function () {
    var L = {
        ru: ["/checklists/", "Чек-листы", "/navigator/", "Какая виза нужна?"],
        en: ["/checklists/en/", "Checklists", "/navigator/en/", "Which visa?"],
        ar: ["/checklists/ar/", "قوائم التحقق", "/navigator/ar/", "أي تأشيرة؟"]
    };
    function update() {
        var lang = "ru";
        try { lang = localStorage.getItem("language") || "ru"; } catch (e) {}
        var v = L[lang] || L.ru;
        var a = document.querySelectorAll("a[data-nvlink]");
        Array.prototype.forEach.call(a, function (el) {
            var k = el.getAttribute("data-nvlink") === "cl" ? 0 : 2;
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
