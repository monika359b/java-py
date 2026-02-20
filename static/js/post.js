(function () {
  const LS_TOKEN_KEY = "auth_token";
  const root = document.getElementById("postRoot");
  const postId = root?.dataset?.postId;

  const msg = document.getElementById("msg");

  function setMsg(text, type) {
    if (!msg) return;
    msg.textContent = text || "";
    msg.dataset.type = type || "";
  }

  function esc(s) {
    return String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function timeAgo(iso) {
    if (!iso) return "";
    const t = new Date(iso).getTime();
    const d = Date.now() - t;
    const m = Math.floor(d / 60000);
    if (m < 1) return "just now";
    if (m < 60) return `${m} min ago`;
    const h = Math.floor(m / 60);
    if (h < 24) return `${h} hr ago`;
    const days = Math.floor(h / 24);
    return `${days} d ago`;
  }

  async function fetchJSON(url, token) {
    const res = await fetch(url, { headers: { Authorization: `Bearer ${token}` } });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || "Request failed");
    return data;
  }

  function renderPost(p) {
    const authorName = [p.author?.name, p.author?.lastName].filter(Boolean).join(" ") || "Unknown";
    const uni = p.author?.university ? ` • ${esc(p.author.university)}` : "";
    const topic = esc(p.topic || "general");
    const cat = esc(p.category || "update");
    const when = timeAgo(p.createdAt);

    root.innerHTML = `
      <article class="post">
        <div class="post__meta">
          <span class="sub">/r/${topic}</span>
          <span class="sep">•</span>
          <span class="muted">${esc(when)} • ${esc(authorName)}${uni} • ${cat}</span>
        </div>
        <h2 class="post__title">${esc(p.title || "")}</h2>
        ${p.body ? `<p class="post__text muted">${esc(p.body)}</p>` : ""}
        <div class="post__actions">
          <span class="chipbtn" style="cursor:default;">↑ ${esc(p.counts?.upvotes ?? 0)}</span>
          <span class="chipbtn" style="cursor:default;">💬 ${esc(p.counts?.comments ?? 0)}</span>
          <button class="chipbtn" id="copyLinkBtn" type="button">Copy link</button>
        </div>
      </article>
    `;

    document.getElementById("copyLinkBtn")?.addEventListener("click", async () => {
      await navigator.clipboard.writeText(window.location.href);
      setMsg("Link copied.", "success");
      setTimeout(() => setMsg("", ""), 700);
    });
  }

  async function init() {
    const token = localStorage.getItem(LS_TOKEN_KEY) || "";
    if (!token) return window.location.replace("/signin");

    if (!postId) {
      setMsg("Missing post id.", "error");
      return;
    }

    setMsg("Loading post...", "info");
    try {
      const data = await fetchJSON(`/api/posts/${postId}`, token);
      renderPost(data.post);
      setMsg("", "");
    } catch (e) {
      setMsg(e.message, "error");
    }
  }

  init();
})();
