const board = document.getElementById("board");
const summary = document.getElementById("summary");
const errorBox = document.getElementById("error");
const form = document.getElementById("ticket-form");
const filters = ["search", "severity", "status", "sort"].map((id) => document.getElementById(id));

function timeAgo(iso) {
  const minutes = Math.round((Date.now() - new Date(iso)) / 60000);
  if (minutes < 60) return `${minutes}m ago`;
  if (minutes < 60 * 24) return `${Math.floor(minutes / 60)}h ago`;
  return `${Math.floor(minutes / 1440)}d ago`;
}

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

async function api(method, path, body) {
  const res = await fetch(path, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) throw new Error(`Something went wrong (${res.status})`);
  return res.status === 204 ? null : res.json();
}

function card(t) {
  return `
    <article class="card ${t.status}">
      <div class="card-top">
        <span class="badge sev-${t.severity || "none"}">${t.severity || "not set"}</span>
        <span class="id">#${t.id} · ${timeAgo(t.created_at)}</span>
      </div>
      <h3>${t.title}</h3>
      <p class="reporter">${t.reporter}</p>
      <p class="description">${t.description}</p>
      <p class="meta">
        ${t.status === "resolved" ? "✔ Resolved" : "Open"} ·
        ${t.assignee ? `Assigned to ${t.assignee}` : "Unassigned"}
      </p>
      <div class="actions">
        ${t.status === "open" ? `<button data-action="resolve" data-id="${t.id}">Resolve</button>` : ""}
        <button data-action="assign" data-id="${t.id}" class="secondary">Assign</button>
        <button data-action="delete" data-id="${t.id}" class="danger">Delete</button>
      </div>
    </article>`;
}

async function render() {
  errorBox.hidden = true;
  const [search, severity, status, sort] = filters.map((el) => el.value);
  const params = new URLSearchParams({ q: search, severity, status, sort });
  try {
    const tickets = await api("GET", `/api/tickets?${params}`);
    summary.textContent = `${tickets.length} ticket${tickets.length === 1 ? "" : "s"}`;
    board.innerHTML = tickets.map(card).join("") || `<p class="empty">No tickets match.</p>`;
  } catch (e) {
    showError(e.message);
  }
}

board.addEventListener("click", async (event) => {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const id = button.dataset.id;
  try {
    if (button.dataset.action === "resolve") await api("POST", `/api/tickets/${id}/resolve`);
    if (button.dataset.action === "assign") {
      const assignee = prompt("Assign to:");
      if (assignee === null) return;
      await api("POST", `/api/tickets/${id}/assign`, { assignee });
    }
    if (button.dataset.action === "delete") {
      if (!confirm(`Delete ticket #${id}?`)) return;
      await api("DELETE", `/api/tickets/${id}`);
    }
    render();
  } catch (e) {
    showError(e.message);
  }
});

document.getElementById("new-ticket").addEventListener("click", () => {
  form.hidden = false;
  form.title.focus();
});
document.getElementById("cancel").addEventListener("click", () => {
  form.reset();
  form.hidden = true;
});
form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = Object.fromEntries(new FormData(form));
  try {
    await api("POST", "/api/tickets", data);
    form.reset();
    form.hidden = true;
    render();
  } catch (e) {
    showError(e.message);
  }
});

filters.forEach((el) => el.addEventListener("input", render));
render();
