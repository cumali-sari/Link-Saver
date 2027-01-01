const form = document.getElementById("register_form");

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const password = document.getElementById("password").value;
    const check_password = document.getElementById("check_password").value;

    if (password.length < 8) {
        alert("Password length must be at least 8 characters");
        return;
    }

    if (password !== check_password) {
        alert("Passwords do not match");
        return;
    }

    const data = Object.fromEntries(new FormData(form).entries());

    const response = await fetch("/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
            email: data.email,
            password: password,
            password_confirm: check_password
        })
    });

    if (response.ok) {
        alert("Registration successful");
        window.location.href = "/login";
    } else if (response.status === 429) {
        alert("Too many attempts. Please wait a minute.");
    } else {
        const res = await response.json();
        alert(Array.isArray(res.detail) ? res.detail[0].msg : res.detail);
    }
});