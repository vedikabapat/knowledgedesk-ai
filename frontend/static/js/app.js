const loginForm = document.getElementById("loginForm");
const registerForm = document.getElementById("registerForm");

if (loginForm) {
    loginForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;
        const message = document.getElementById("loginMessage");

        message.innerHTML = "Logging in...";

        try {
            const response = await fetch("/api/v1/auth/login", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Invalid email or password"
                );
            }

            // Store JWT token for future API requests
            localStorage.setItem("access_token", data.access_token);

            message.innerHTML =
                '<div class="alert alert-success">Login successful!</div>';

            // Temporary redirect; we will build the dashboard next.
            window.location.href = "/dashboard";

        } catch (error) {
            message.innerHTML =
                `<div class="alert alert-danger">${error.message}</div>`;
        }
    });
}

if (registerForm) {
    registerForm.addEventListener("submit", async function (event) {
        event.preventDefault();
        const name = document.getElementById("name").value;
        const email = document.getElementById("email").value;
        const password = document.getElementById("password").value;
        const message = document.getElementById("registerMessage");

        message.innerHTML = "Registering. Please wait...";

        try {
            const response = await fetch("/api/v1/auth/register", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    name:name,
                    email: email,
                    password: password
                })
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(
                    data.detail || "Error registering you."
                );
            }

            // Store JWT token for future API requests
            //localStorage.setItem("access_token", data.access_token);

            message.innerHTML =
                '<div class="alert alert-success">Register successful! Please Login</div>';

            // Temporary redirect; we will build the dashboard next.
            window.location.href = "/login";

        } catch (error) {
            message.innerHTML =
                `<div class="alert alert-danger">${error.message}</div>`;
        }
    });
}