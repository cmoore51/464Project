function renderStoryCard(story) {
  const date = story.created_at ? new Date(story.created_at).toLocaleDateString() : "";
  return `
    <article class="story-card">
      <a href="/story/${story.id}" class="story-image-link">
        <img src="${story.image_url || "https://picsum.photos/seed/news-placeholder/900/500"}" alt="${story.title}">
      </a>
      <div class="story-body">
        <div class="story-meta">
          <span class="chip">${story.category || "General"}</span>
          <span>${date}</span>
        </div>
        <h3><a href="/story/${story.id}">${story.title}</a></h3>
        <p>${story.snippet || ""}</p>
      </div>
    </article>
  `;
}

async function loadStories(category) {
  const grid = document.getElementById("storyGrid");
  if (!grid) return;

  let url = "/api/stories";
  if (category) {
    url += `?category=${encodeURIComponent(category)}`;
  }

  try {
    const res = await fetch(url);
    const data = await res.json();
    const stories = data.stories || [];

    if (!stories.length) {
      grid.innerHTML = "<p>No stories found for this category.</p>";
      return;
    }

    grid.innerHTML = stories.map(renderStoryCard).join("");
  } catch (_err) {
    grid.innerHTML = "<p>Failed to load stories.</p>";
  }
}

document.addEventListener("DOMContentLoaded", () => {
  const chips = document.querySelectorAll(".chip-btn");
  if (!chips.length) return;

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      chips.forEach((c) => c.classList.remove("active"));
      chip.classList.add("active");
      const category = chip.dataset.category || "";
      loadStories(category);

      const url = category ? `/news?category=${encodeURIComponent(category)}` : "/news";
      window.history.replaceState({}, "", url);
    });
  });
});
