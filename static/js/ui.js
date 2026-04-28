function toggleSidebar() {
    const sidebar = document.getElementById("sidebar");
    if (!sidebar) return;

    sidebar.classList.toggle("sidebar-open");
}

function toggleDropdown(event) {
    if (event) event.stopPropagation();

    const dropdown = document.getElementById("dropdown");
    if (!dropdown) return;

    dropdown.classList.toggle("show-dropdown");
}

function toggleNotification(event) {
    if (event) event.stopPropagation();

    window.location.href = "/exams/notifications/";
}

function toggleTheme() {
    document.body.classList.toggle("dark-mode");
}

function goBack() {
    window.history.back();
}

document.addEventListener("click", function () {
    const dropdown = document.getElementById("dropdown");
    if (dropdown) dropdown.classList.remove("show-dropdown");
});