/* Adds a "Copy page for AI" button under the page title.
 * It copies this page's raw Markdown (served next to index.html by hooks.py)
 * so a human can paste the full page - code fences included - to an agent. */
(function () {
  function rawMarkdownUrl() {
    const p = window.location.pathname;
    if (p.endsWith("/")) return p + "index.md";
    return p.replace(/\.html$/, ".md");
  }

  async function copyPage(btn) {
    const label = btn.textContent;
    try {
      const res = await fetch(rawMarkdownUrl(), { cache: "no-store" });
      if (!res.ok) throw new Error("HTTP " + res.status);
      await navigator.clipboard.writeText(await res.text());
      btn.textContent = "Copied Markdown";
    } catch (err) {
      btn.textContent = "Copy failed";
      console.error("Copy for AI failed:", err);
    }
    window.setTimeout(function () {
      btn.textContent = label;
    }, 1800);
  }

  function addButton() {
    const article = document.querySelector(".md-content__inner");
    if (!article || article.querySelector(".copy-ai")) return;
    const h1 = article.querySelector("h1");
    if (!h1) return;

    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "md-button copy-ai";
    btn.textContent = "Copy page for AI";
    btn.title = "Copy this page as raw Markdown for an AI agent";
    btn.addEventListener("click", function () {
      copyPage(btn);
    });
    h1.insertAdjacentElement("afterend", btn);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", addButton);
  } else {
    addButton();
  }
})();
