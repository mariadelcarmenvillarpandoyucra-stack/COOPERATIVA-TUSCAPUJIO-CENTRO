(function () {
    "use strict";

    var menuToggle = document.getElementById("menuToggle");
    var sidebar = document.getElementById("sidebar");
    var overlay = document.getElementById("overlayMenu");

    function closeMenu() {
        if (sidebar) sidebar.classList.remove("active");
        if (menuToggle) menuToggle.setAttribute("aria-expanded", "false");
    }

    if (menuToggle && sidebar) {
        menuToggle.setAttribute("aria-expanded", "false");
        menuToggle.addEventListener("click", function () {
            var isOpen = sidebar.classList.toggle("active");
            menuToggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
        });
    }

    if (overlay) overlay.addEventListener("click", closeMenu);

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") closeMenu();
    });

    if (sidebar) {
        var currentPath = window.location.pathname.replace(/\/+$/, "") || "/";
        var activeLink = null;
        var longestMatch = -1;

        sidebar.querySelectorAll(".menu-item, .submenu-item").forEach(function (link) {
            if (link.classList.contains("salir")) return;

            var targetPath = (link.getAttribute("href") || "")
                .split("?")[0]
                .replace(/\/+$/, "") || "/";
            var matches = targetPath === "/"
                ? currentPath === "/"
                : currentPath === targetPath || currentPath.indexOf(targetPath + "/") === 0;

            if (matches && targetPath.length > longestMatch) {
                activeLink = link;
                longestMatch = targetPath.length;
            }
        });

        if (activeLink) {
            activeLink.classList.add("active");
            activeLink.setAttribute("aria-current", "page");
            var menuSection = activeLink.closest(".menu-section");
            if (menuSection) menuSection.classList.add("abierta");
        }

        sidebar.addEventListener("click", function (event) {
            if (event.target.closest("a")) closeMenu();
        });
    }

    var pageTitle = document.getElementById("tituloPagina");
    if (pageTitle && document.title) {
        var title = document.title.split(" | ")[0].split(" - ")[0].trim();
        if (title) pageTitle.textContent = title;
    }
})();