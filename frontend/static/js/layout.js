
document.addEventListener("DOMContentLoaded", async () => {

    const token = localStorage.getItem("access_token");

    // Check login
    if (!token) {
        window.location.href = "/login";
        return;
    }

    // Fetch logged-in user
    try {

        const response = await fetch("/api/v1/auth/me", {
            headers: {
                "Authorization": `Bearer ${token}`
            }
        });

        if (!response.ok) {
            throw new Error("Authentication failed");
        }

        const user = await response.json();

        const userName =
            user.full_name ||
            user.name ||
            user.email ||
            "User";

        const userEmail = user.email || "";

        document.getElementById("sidebarUserName").textContent =
            userName;

        document.getElementById("sidebarUserEmail").textContent =
            userEmail;

        document.getElementById("topbarUserName").textContent =
            userName;

        const initial = userName.charAt(0).toUpperCase();

        document.getElementById("userAvatar").textContent = initial;
        document.getElementById("topbarAvatar").textContent = initial;

    } catch (error) {

        localStorage.removeItem("access_token");
        window.location.href = "/login";
        return;

    }

    // Sidebar toggle
    const menuToggle = document.getElementById("menuToggle");
    const sidebar = document.getElementById("sidebar");

    if (menuToggle && sidebar) {
        menuToggle.addEventListener("click", () => {
            sidebar.classList.toggle("show");
        });
    }

    // Logout
    const logoutButton = document.getElementById("logoutButton");

    if (logoutButton) {
        logoutButton.addEventListener("click", () => {

            localStorage.removeItem("access_token");

            window.location.href = "/login";

        });
    }

});
