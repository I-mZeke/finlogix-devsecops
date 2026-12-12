let accessToken = null;
const statusEl = document.querySelector("#status");
const resultsEl = document.querySelector("#results");
const loadButton = document.querySelector("#load");

document.querySelector("#login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  statusEl.textContent = "Validando credenciales…";
  try {
    const response = await fetch("/api/v1/auth/login", {
      method: "POST",
      headers: {"Content-Type": "application/json"},
      body: JSON.stringify({
        username: document.querySelector("#username").value,
        password: document.querySelector("#password").value
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "No fue posible iniciar sesión");
    accessToken = data.access_token;
    loadButton.disabled = false;
    statusEl.textContent = "Sesión iniciada. Token válido por tiempo limitado.";
  } catch (error) {
    accessToken = null;
    loadButton.disabled = true;
    statusEl.textContent = error.message;
  }
});

loadButton.addEventListener("click", async () => {
  resultsEl.textContent = "Consultando…";
  try {
    const response = await fetch("/api/v1/liquidaciones", {
      headers: {"Authorization": `Bearer ${accessToken}`}
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Consulta rechazada");
    resultsEl.textContent = JSON.stringify(data, null, 2);
  } catch (error) {
    resultsEl.textContent = error.message;
  }
});
