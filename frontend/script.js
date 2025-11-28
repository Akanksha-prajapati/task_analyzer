const API_BASE = "http://127.0.0.1:8000/api/tasks";

const tasks = [];

const form = document.getElementById("task-form");
const statusEl = document.getElementById("status");
const taskListEl = document.getElementById("task-list");
const jsonInput = document.getElementById("json-input");
const loadJsonBtn = document.getElementById("load-json-btn");
const analyzeBtn = document.getElementById("analyze-btn");
const strategySelect = document.getElementById("strategy");

form.addEventListener("submit", (e) => {
  e.preventDefault();

  const title = document.getElementById("title").value.trim();
  const due_date = document.getElementById("due_date").value;
  const estimated_hours = parseFloat(
    document.getElementById("estimated_hours").value
  );
  const importance = parseInt(
    document.getElementById("importance").value,
    10
  );
  const depsRaw = document.getElementById("dependencies").value.trim();

  if (!title || !due_date || isNaN(estimated_hours) || isNaN(importance)) {
    statusEl.textContent = "Please fill all required fields.";
    return;
  }

  let dependencies = [];
  if (depsRaw) {
    dependencies = depsRaw
      .split(",")
      .map((s) => s.trim())
      .filter((s) => s.length > 0)
      .map((s) => parseInt(s, 10))
      .filter((n) => !isNaN(n));
  }

  tasks.push({
    title,
    due_date,
    estimated_hours,
    importance,
    dependencies,
  });

  statusEl.textContent = `Task added. Total tasks: ${tasks.length}`;
  form.reset();
});

loadJsonBtn.addEventListener("click", () => {
  const text = jsonInput.value.trim();
  if (!text) {
    statusEl.textContent = "JSON input is empty.";
    return;
  }
  try {
    const parsed = JSON.parse(text);
    if (!Array.isArray(parsed)) {
      statusEl.textContent = "JSON must be an array of task objects.";
      return;
    }
    tasks.length = 0;
    parsed.forEach((t) => tasks.push(t));
    statusEl.textContent = `Loaded ${tasks.length} tasks from JSON.`;
  } catch (err) {
    console.error(err);
    statusEl.textContent = "Invalid JSON.";
  }
});

analyzeBtn.addEventListener("click", async () => {
  if (tasks.length === 0) {
    statusEl.textContent = "Add at least one task before analyzing.";
    return;
  }

  const strategy = strategySelect.value;
  statusEl.textContent = "Analyzing tasks...";

  try {
    const res = await fetch(`${API_BASE}/analyze/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        strategy,
        tasks,
      }),
    });

    if (!res.ok) {
      const errData = await res.json();
      statusEl.textContent = `Error: ${errData.detail || res.statusText}`;
      return;
    }

    const data = await res.json();
    statusEl.textContent = `Got ${data.length} tasks, sorted by priority.`;
    renderTasks(data);
  } catch (err) {
    console.error(err);
    statusEl.textContent = "Network error while analyzing tasks.";
  }
});

function renderTasks(taskResults) {
  taskListEl.innerHTML = "";

  taskResults.forEach((t, idx) => {
    const card = document.createElement("div");
    card.className = "task-card";

    const header = document.createElement("div");
    header.className = "task-header";

    const titleEl = document.createElement("div");
    titleEl.textContent = `${idx + 1}. ${t.title}`;

    const badge = document.createElement("span");
    badge.classList.add("badge");
    if (t.priority_band === "High") {
      badge.classList.add("badge-high");
    } else if (t.priority_band === "Medium") {
      badge.classList.add("badge-medium");
    } else {
      badge.classList.add("badge-low");
    }
    badge.textContent = `${t.priority_band} • ${t.score}`;

    header.appendChild(titleEl);
    header.appendChild(badge);

    const meta = document.createElement("div");
    meta.className = "task-meta";
    meta.textContent = `Due: ${t.due_date} · Hours: ${t.estimated_hours} · Importance: ${t.importance}`;

    const explain = document.createElement("div");
    explain.className = "task-explanation";
    explain.textContent = t.explanation;

    card.appendChild(header);
    card.appendChild(meta);
    card.appendChild(explain);

    taskListEl.appendChild(card);
  });
}
