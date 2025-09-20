const form = document.getElementById("uploadForm");
const output = document.getElementById("output");

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const data = new FormData(form);
    output.textContent = "Running project...";
    try {
        const res = await fetch("http://YOUR_VPS_IP:5000/upload", {
            method: "POST",
            body: data
        });
        const json = await res.json();
        output.textContent = `Exit Code: ${json.exit_code}\n\nSTDOUT:\n${json.stdout}\n\nSTDERR:\n${json.stderr}`;
    } catch (err) {
        output.textContent = "Error: " + err;
    }
});
