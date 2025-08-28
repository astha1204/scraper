const API = (path) => {
  const base = window.BACKEND_URL || "http://localhost:8000";
  return `${base}${path}`;
};

function show(el, data) {
  el.textContent =
    typeof data === "string" ? data : JSON.stringify(data, null, 2);
}

document.getElementById("checkHealth").addEventListener("click", async (e) => {
  e.preventDefault();
  const out = document.getElementById("healthOut");
  try {
    const r = await fetch(API("/health"));
    show(out, await r.json());
  } catch (err) {
    show(out, String(err));
  }
});

document.getElementById("startCrawl").addEventListener("click", async (e) => {
  e.preventDefault();
  const out = document.getElementById("crawlOut");
  const seedStr = document.getElementById("seedUrls").value.trim();
  const seeds = seedStr.split(",").map((s) => s.trim()).filter(Boolean);
  const maxDepth = parseInt(document.getElementById("maxDepth").value, 10) || 1;
  const sameDomain =
    document.getElementById("sameDomain").value === "true";
  const delay =
    parseFloat(document.getElementById("delay").value) || 0.5;

  try {
    const r = await fetch(API("/crawl/start"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        seed_urls: seeds,
        max_depth: maxDepth,
        same_domain: sameDomain,
        delay,
      }),
    });
    show(out, await r.json());
  } catch (err) {
    show(out, String(err));
  }
});

document.getElementById("checkJob").addEventListener("click", async (e) => {
  e.preventDefault();
  const out = document.getElementById("statusOut");
  const jobId = document.getElementById("jobId").value.trim();
  if (!jobId) return show(out, "Enter job id");
  try {
    const r = await fetch(API(`/crawl/status/${encodeURIComponent(jobId)}`));
    show(out, await r.json());
  } catch (err) {
    show(out, String(err));
  }
});

document.getElementById("doSearch").addEventListener("click", async (e) => {
  e.preventDefault();
  const results = document.getElementById("results");
  const q = document.getElementById("query").value.trim();
  results.innerHTML = "";
  if (!q) return;
  try {
    const r = await fetch(API("/search"), {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: q, limit: 10, offset: 0 }),
    });
    const data = await r.json();
    for (const item of data.results || []) {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = item.url;
      a.target = "_blank";
      a.textContent = item.title || item.url;
      const p = document.createElement("div");
      p.textContent = item.snippet || "";
      li.appendChild(a);
      li.appendChild(p);
      results.appendChild(li);
    }
  } catch (err) {
    const li = document.createElement("li");
    li.textContent = String(err);
    results.appendChild(li);
  }
});
