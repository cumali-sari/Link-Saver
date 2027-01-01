const login_form = document.getElementById("loginForm");

login_form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const form_data = Object.fromEntries(new FormData(login_form).entries());

    const res = await fetch("/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form_data)
    });

    if (res.ok) {
        window.location.href = "/resources";
    } else if (res.status === 429) {
        alert("Too many attempts. Please wait a minute and try again.");
    } else {
        alert("Wrong credentials");
    }
});