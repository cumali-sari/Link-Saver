const addBtn = document.getElementById("Add");
const form = document.getElementById("resourceForm");

function createInput(name, maxLength) {
    const input = document.createElement("input");
    input.type = "text";
    input.name = name;
    input.maxLength = maxLength;
    if (name === "title") input.setAttribute("aria-required", "true");
    return input;
}

addBtn.addEventListener("click", () => {
    const inputs = document.getElementById("inputs");

    if (inputs.children.length >= 50) {
        alert("You can add at most 50 rows at a time.");
        return;
    }

    const div = document.createElement("div");
    div.className = "extra";

    div.appendChild(createInput("title", 100));
    div.appendChild(createInput("url", 2048));
    div.appendChild(createInput("tags", 200));
    div.appendChild(createInput("description", 1000));

    inputs.appendChild(div);
});

form.addEventListener("submit", async (e) => {
    e.preventDefault();

    const rows = document.querySelectorAll("#inputs > div");
    const data = [];

    for (const row of rows) {
        const titleInput = row.querySelector('input[name="title"]');
        const title = titleInput.value.trim();
        const url = row.querySelector('input[name="url"]').value;
        const tags = row.querySelector('input[name="tags"]').value;
        const description = row.querySelector('input[name="description"]').value;

        if (!title && !url && !tags && !description) {
            continue;
        }

        if (!title) {
            alert("A title is required for each saved link. URL, tags, and description are optional.");
            titleInput.focus();
            return;
        }

        data.push({
            title: title,
            url: url,
            tags: tags,
            description: description
        });
    }

    if (data.length === 0) {
        alert("Fill out at least one row.");
        return;
    }

    const response = await fetch("/resources", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data)
    });

    if (response.ok) {
        document.querySelectorAll(".extra").forEach(el => el.remove());
        form.reset();
        alert("Links saved successfully");
    } else if (response.status === 401) {
        window.location.href = "/login";
    } else if (response.status === 422) {
        alert("Please check your input. A title is required and fields must be within their allowed lengths.");
    } else {
        alert("Could not save links.");
    }
});