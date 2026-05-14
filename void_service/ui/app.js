"use strict";

const $ = (id) => document.getElementById(id);

let activeSessionId = null;
let activeSessionType = null;
let activeStartTime = null;
let pollIntervalId = null;

async function startSession(event) {
  event.preventDefault();
  const form = event.target;
  const payload = {
    session_id: form.session_id.value.trim(),
    session_type: form.session_type.value,
    intention: form.intention.value.trim() || null,
    duration: parseInt(form.duration.value, 10),
  };
  const response = await fetch("/void/start", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    alert(`Could not start: ${err.detail || response.statusText}`);
    return;
  }
  activeSessionId = payload.session_id;
  activeSessionType = payload.session_type;
  activeStartTime = Date.now();
  form.reset();
  form.duration.value = "60";
  $("new-session").classList.add("hidden");
  $("active-session").classList.remove("hidden");
  $("active-id").textContent = activeSessionId;
  $("active-type").textContent = activeSessionType;
  pollActive();
  pollIntervalId = setInterval(pollActive, 2000);
}

async function pollActive() {
  if (!activeSessionId) return;
  try {
    const response = await fetch(`/void/session/${encodeURIComponent(activeSessionId)}/data`);
    if (!response.ok) return;
    const data = await response.json();
    const seq = data.sequence || "";
    const elapsed = Math.floor((Date.now() - activeStartTime) / 1000);
    $("active-elapsed").textContent = elapsed;
    $("active-bitcount").textContent = seq.length;
    $("active-bits").textContent = seq;
  } catch (e) {
    // tolerate transient network errors during polling
  }
}

async function stopSession(event) {
  event.preventDefault();
  if (!activeSessionId) return;
  const notes = event.target.notes.value.trim() || null;
  const response = await fetch("/void/session/stop", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ session_id: activeSessionId, notes }),
  });
  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    alert(`Could not stop: ${err.detail || response.statusText}`);
    return;
  }
  clearInterval(pollIntervalId);
  pollIntervalId = null;
  activeSessionId = null;
  activeSessionType = null;
  activeStartTime = null;
  event.target.reset();
  $("active-session").classList.add("hidden");
  $("new-session").classList.remove("hidden");
  await refreshSessions();
  await refreshComparison();
}

async function refreshSessions() {
  const response = await fetch("/void/sessions");
  if (!response.ok) return;
  const data = await response.json();
  const list = $("sessions-list");
  list.innerHTML = "";
  if (!data.sessions || !data.sessions.length) {
    const li = document.createElement("li");
    li.className = "empty";
    li.textContent = "No sessions yet.";
    list.appendChild(li);
    return;
  }
  for (const meta of data.sessions) {
    const li = document.createElement("li");
    const idEl = document.createElement("span");
    idEl.className = "session-id";
    idEl.textContent = meta.session_id;
    const typeEl = document.createElement("span");
    typeEl.className = "session-type";
    typeEl.textContent = meta.session_type;
    const timeEl = document.createElement("span");
    timeEl.className = "session-time";
    timeEl.textContent = formatTime(meta.start_time);
    li.appendChild(idEl);
    li.appendChild(typeEl);
    li.appendChild(timeEl);
    li.addEventListener("click", () => showDetail(meta.session_id));
    list.appendChild(li);
  }
}

async function showDetail(sessionId) {
  const response = await fetch(`/void/sessions/${encodeURIComponent(sessionId)}`);
  if (!response.ok) {
    alert(`Could not load session ${sessionId}.`);
    return;
  }
  const data = await response.json();
  const meta = data.meta;
  $("detail-summary").textContent = `${meta.session_id} · ${meta.session_type} · ${meta.bit_count} bits · ${formatTime(meta.start_time)}`;
  $("detail-meta").textContent = JSON.stringify(meta, null, 2);
  if (data.notes) {
    $("detail-notes").textContent = data.notes;
    $("detail-notes-wrapper").classList.remove("hidden");
  } else {
    $("detail-notes-wrapper").classList.add("hidden");
  }
  $("detail-png").src = `/void/session/${encodeURIComponent(sessionId)}/visualization-image?ts=${Date.now()}`;
  $("detail-png").alt = `${sessionId} visualization`;
  $("session-detail").classList.remove("hidden");
  $("session-detail").scrollIntoView({ behavior: "smooth", block: "start" });
}

function closeDetail() {
  $("session-detail").classList.add("hidden");
}

async function refreshComparison() {
  const response = await fetch("/void/comparison");
  if (!response.ok) return;
  const data = await response.json();
  const content = $("comparison-content");
  content.innerHTML = "";
  const table = document.createElement("table");
  const thead = document.createElement("thead");
  thead.innerHTML = "<tr><th>Type</th><th class='numeric'>Sessions</th><th class='numeric'>Total bits</th><th class='numeric'>Ones</th><th class='numeric'>Zeros</th><th class='numeric'>Proportion 1s</th></tr>";
  table.appendChild(thead);
  const tbody = document.createElement("tbody");
  for (const [type, stats] of Object.entries(data.by_type)) {
    const tr = document.createElement("tr");
    const propText = stats.proportion_ones !== null ? stats.proportion_ones.toFixed(4) : "—";
    tr.innerHTML = `<td>${type}</td><td class='numeric'>${stats.session_count}</td><td class='numeric'>${stats.total_bits}</td><td class='numeric'>${stats.ones_count}</td><td class='numeric'>${stats.zeros_count}</td><td class='numeric'>${propText}</td>`;
    tbody.appendChild(tr);
  }
  table.appendChild(tbody);
  content.appendChild(table);
}

function formatTime(iso) {
  if (!iso) return "";
  try {
    return new Date(iso).toLocaleString();
  } catch {
    return iso;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  $("start-form").addEventListener("submit", startSession);
  $("stop-form").addEventListener("submit", stopSession);
  $("refresh-sessions").addEventListener("click", refreshSessions);
  $("refresh-comparison").addEventListener("click", refreshComparison);
  $("close-detail").addEventListener("click", closeDetail);
  refreshSessions();
  refreshComparison();
});
