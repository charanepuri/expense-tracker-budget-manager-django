
document.addEventListener("DOMContentLoaded", function () {

    const sidebar = document.getElementById("sidebar");
    const menuToggle = document.getElementById("menuToggle");
    const overlay = document.getElementById("sidebarOverlay");
    const themeToggle = document.getElementById("themeToggle");

    // Mobile sidebar

    function closeSidebar() {
        sidebar.classList.remove("open");
        overlay.classList.remove("active");
    }

    menuToggle.addEventListener("click", function () {
        sidebar.classList.toggle("open");
        overlay.classList.toggle("active");
    });

    overlay.addEventListener("click", closeSidebar);

    // Theme management

    const savedTheme = localStorage.getItem("fintrack-theme");

    if (savedTheme === "light") {
        document.body.classList.add("light-theme");
    }

    function updateThemeIcon() {
        const icon = themeToggle.querySelector("i");

        if (document.body.classList.contains("light-theme")) {
            icon.className = "fa-solid fa-moon";
        } else {
            icon.className = "fa-solid fa-sun";
        }
    }

    updateThemeIcon();

    themeToggle.addEventListener("click", function () {

        document.body.classList.toggle("light-theme");

        const theme = document.body.classList.contains("light-theme")
            ? "light"
            : "dark";

        localStorage.setItem("fintrack-theme", theme);

        updateThemeIcon();
    });

});
