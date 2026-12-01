/* Ссылка «Оферта» ведёт на английскую версию при английском интерфейсе (offer-en.html). */
(function () {
    function update() {
        var lang = "ru";
        try { lang = localStorage.getItem("language") || "ru"; } catch (e) {}
        var href = lang === "en" ? "offer-en.html" : "offer.html";
        var nodes = document.querySelectorAll('a[data-i18n="foot.link.offer"], a[data-i18n="note.offer"]');
        Array.prototype.forEach.call(nodes, function (a) { a.setAttribute("href", href); });
    }
    update();
    window.addEventListener("load", update);
    setTimeout(update, 800);
    document.addEventListener("click", function (e) {
        if (e.target && e.target.closest && e.target.closest(".lang-btn")) { setTimeout(update, 60); }
    });
})();
