/**
 * NewsPortal client interactions
 * Handles: like, save, hide, delete
 */

async function apiPost(url) {
  const res = await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" } });
  if (res.status === 401 || res.redirected) {
    window.location.href = "/login";
    return null;
  }
  return res.json();
}

async function apiDelete(url) {
  const res = await fetch(url, { method: "DELETE" });
  if (res.status === 401 || res.redirected) {
    window.location.href = "/login";
    return null;
  }
  return res.json();
}

// --- Like ---
document.addEventListener("click", async (e) => {
  const btn = e.target.closest(".like-btn");
  if (!btn) return;
  const id = btn.dataset.id;
  const data = await apiPost(`/api/stories/${id}/like`);
  if (!data) return;
  btn.classList.toggle("active", data.liked);
  const countEl = btn.querySelector(".like-count");
  if (countEl) countEl.textContent = data.count;
});

// --- Save ---
document.addEventListener("click", async (e) => {
  const btn = e.target.closest(".save-btn");
  if (!btn) return;
  const id = btn.dataset.id;
  const data = await apiPost(`/api/stories/${id}/save`);
  if (!data) return;
  btn.classList.toggle("active", data.saved);
  btn.textContent = data.saved ? "★ Saved" : "☆ Save";
});

// --- Hide ---
document.addEventListener("click", async (e) => {
  const btn = e.target.closest(".hide-btn");
  if (!btn) return;
  const id = btn.dataset.id;
  const data = await apiPost(`/api/stories/${id}/hide`);
  if (!data) return;
  if (data.hidden) {
    const card = document.getElementById(`card-${id}`);
    if (card) {
      card.style.transition = "opacity 0.3s, transform 0.3s";
      card.style.opacity = "0";
      card.style.transform = "scale(0.95)";
      setTimeout(() => card.remove(), 320);
    }
  }
});

// --- Delete ---
document.addEventListener("click", async (e) => {
  const btn = e.target.closest(".delete-btn");
  if (!btn) return;
  if (!confirm("Delete this story? This cannot be undone.")) return;
  const id = btn.dataset.id;
  const data = await apiDelete(`/api/stories/${id}`);
  if (!data) return;
  if (data.message) {
    // Try card removal
    const card = document.getElementById(`card-${id}`);
    if (card) {
      card.style.transition = "opacity 0.3s";
      card.style.opacity = "0";
      setTimeout(() => card.remove(), 320);
    }
    // Try manage table row removal
    const row = document.getElementById(`manage-row-${id}`);
    if (row) {
      row.style.transition = "opacity 0.3s";
      row.style.opacity = "0";
      setTimeout(() => row.remove(), 320);
    }
    // If on story detail page, redirect
    if (window.location.pathname.startsWith("/story/")) {
      setTimeout(() => window.location.href = "/manage", 400);
    }
  } else {
    alert(data.error || "Could not delete.");
  }
});