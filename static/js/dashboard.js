(function () {
  const LS_TOKEN_KEY = "auth_token";

  const msg = document.getElementById("msg");
  const logoutBtn = document.getElementById("logoutBtn");

  const pName = document.getElementById("pName");
  const pEmail = document.getElementById("pEmail");
  const pUniversity = document.getElementById("pUniversity");
  const pVerified = document.getElementById("pVerified");

  // NEW: summary/recent nodes
  const summaryCard = document.getElementById("summaryCard");
  const sumProjects = document.getElementById("sumProjects");
  const sumOpenMilestones = document.getElementById("sumOpenMilestones");
  const sumUnread = document.getElementById("sumUnread");
  const recentProjects = document.getElementById("recentProjects");
  const recentMilestones = document.getElementById("recentMilestones");

  const feedList = document.getElementById("feedList"); // NEW

  // NEW: create post nodes
  const createPostBtn = document.getElementById("createPostBtn");
  const createPostModal = document.getElementById("createPostModal");
  const createPostForm = document.getElementById("createPostForm");
  const createPostMsg = document.getElementById("createPostMsg");

  // NEW: drawer nodes
  const menuBtn = document.getElementById("menuBtn");
  const drawer = document.getElementById("drawer");
  const drawerNav = document.getElementById("drawerNav"); // NEW

  function setMsg(text, type) {
    if (!msg) return;
    msg.textContent = text || "";
    msg.dataset.type = type || "";
  }

  function setCreateMsg(text, type) {
    if (!createPostMsg) return;
    createPostMsg.textContent = text || "";
    createPostMsg.dataset.type = type || "";
  }

  function getToken() {
    return localStorage.getItem(LS_TOKEN_KEY) || "";
  }

  async function fetchJSON(url, token) {
    const res = await fetch(url, {
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || "Unauthorized");
    return data;
  }

  async function postJSON(url, token, payload) {
    const res = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(payload),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || data.message || "Request failed");
    return data;
  }

  async function delJSON(url, token) {
    const res = await fetch(url, { method: "DELETE", headers: { Authorization: `Bearer ${token}` } });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || data.message || "Request failed");
    return data;
  }

  async function fetchMe(token) {
    const data = await fetchJSON("/me", token);
    return data.user;
  }

  async function fetchSummary(token) {
    return fetchJSON("/dashboard/summary", token);
  }

  async function fetchNav() {
    const res = await fetch("/nav");
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || "Failed to load nav");
    return data;
  }

  function getParams() {
    const p = new URLSearchParams(window.location.search);
    return {
      topic: (p.get("topic") || "").trim(),
      category: (p.get("category") || "").trim(),
      q: (p.get("q") || "").trim(),
      sort: (p.get("sort") || "new").trim(),
    };
  }

  async function fetchFeed(token) {
    const { topic, category, q, sort } = getParams();
    const qs = new URLSearchParams();
    if (topic) qs.set("topic", topic);
    if (category) qs.set("category", category);
    if (q) qs.set("q", q);
    if (sort) qs.set("sort", sort);
    const url = `/feed${qs.toString() ? `?${qs.toString()}` : ""}`;
    return fetchJSON(url, token);
  }

  function renderUser(user) {
    const fullName = [user.name, user.lastName].filter(Boolean).join(" ");
    pName.textContent = fullName || "—";
    pEmail.textContent = user.email || "—";
    pUniversity.textContent = user.university || "—";
    pVerified.textContent = user.emailVerified ? "Yes" : "No";
  }

  function esc(s) {
    return String(s ?? "")
      .replaceAll("&", "&amp;")
      .replaceAll("<", "&lt;")
      .replaceAll(">", "&gt;")
      .replaceAll('"', "&quot;")
      .replaceAll("'", "&#039;");
  }

  function renderRecent(container, items, kind) {
    if (!container) return;
    container.innerHTML = "";

    if (!items || items.length === 0) {
      container.innerHTML = `<div class="stack__item"><div class="stack__p muted">No ${kind} yet.</div></div>`;
      return;
    }

    for (const it of items) {
      const title = esc(it.title || "Untitled");
      const meta =
        kind === "milestones"
          ? esc(it.status || "")
          : esc(it.visibility || "");

      const el = document.createElement("div");
      el.className = "stack__item";
      el.innerHTML = `
        <div class="stack__h">${title}</div>
        <div class="stack__p muted">${meta}</div>
      `;
      container.appendChild(el);
    }
  }

  function renderSummary(summary) {
    if (!summary || !summary.counts) return;

    summaryCard && (summaryCard.hidden = false);

    if (sumProjects) sumProjects.textContent = summary.counts.projects ?? "0";
    if (sumOpenMilestones) sumOpenMilestones.textContent = summary.counts.openMilestones ?? "0";
    if (sumUnread) sumUnread.textContent = summary.counts.unreadNotifications ?? "0";

    renderRecent(recentProjects, summary.recent?.projects || [], "projects");
    renderRecent(recentMilestones, summary.recent?.milestones || [], "milestones");
  }

  function renderDrawerNav(cfg) {
    if (!drawerNav) return;

    const primary = cfg?.primary || [];
    const topics = cfg?.topics || [];

    const primaryHtml = primary
      .map(
        (i) => `
        <a class="drawer__item" href="${esc(i.href)}" data-feed="1" data-topic="" data-sort="${esc(i.sort || "new")}">
          ${esc(i.label)}
        </a>`
      )
      .join("");

    const topicsHtml = topics
      .map(
        (t) => `
        <a class="drawer__item" href="/dashboard?topic=${encodeURIComponent(t.key)}" data-feed="1" data-topic="${esc(t.key)}">
          ${esc(t.label)}
        </a>`
      )
      .join("");

    drawerNav.innerHTML = `
      ${primaryHtml}
      <div class="drawer__sep"></div>
      <div class="drawer__section">SUBS (Topics)</div>
      ${topicsHtml}
    `;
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

  function postUrl(postId) {
    return `${window.location.origin}/posts/${postId}`;
  }

  async function sharePost(token, postId, title) {
    const url = postUrl(postId);

    // track share in backend (best-effort)
    fetch(`/posts/${postId}/share`, { method: "POST", headers: { Authorization: `Bearer ${token}` } }).catch(() => {});

    if (navigator.share) {
      await navigator.share({ title: title || "Post", url });
      return;
    }
    await navigator.clipboard.writeText(url);
    setMsg("Link copied to clipboard.", "success");
  }

  function renderFeed(items) {
    if (!feedList) return;
    feedList.innerHTML = "";

    if (!items || items.length === 0) {
      feedList.innerHTML = `
        <article class="post">
          <div class="post__meta">
            <span class="sub">Feed</span><span class="sep">•</span>
            <span class="muted">No posts yet</span>
          </div>
          <h2 class="post__title">Create your first update</h2>
          <p class="post__text muted">Create your first post on this topic</p>
        </article>
      `;
      return;
    }

    for (const p of items) {
      const authorName = [p.author?.name, p.author?.lastName].filter(Boolean).join(" ") || "Unknown";
      const uni = p.author?.university ? ` • ${esc(p.author.university)}` : "";
      const topic = esc(p.topic || "general");
      const title = esc(p.title || "");
      const body = p.body ? `<p class="post__text muted">${esc(p.body)}</p>` : "";
      const when = timeAgo(p.createdAt);

      const up = p.counts?.upvotes ?? 0;
      const com = p.counts?.comments ?? 0;

      const el = document.createElement("article");
      el.className = "post";
      el.id = `post-${p.id}`;
      el.innerHTML = `
        <div class="post__meta">
          <span class="sub">/r/${topic}</span>
          <span class="sep">•</span>
          <span class="muted">${esc(when)} • ${esc(authorName)}${uni}</span>
        </div>
        <h2 class="post__title">${title}</h2>
        ${body}
        <div class="post__actions">
          <button class="chipbtn" type="button" data-action="upvote" data-id="${esc(p.id)}">↑ <span data-up>${esc(up)}</span></button>
          <button class="chipbtn" type="button">💬 ${esc(com)}</button>
          <button class="chipbtn" type="button" data-action="share" data-id="${esc(p.id)}" data-title="${esc(p.title || "")}">Share</button>
        </div>
      `;
      feedList.appendChild(el);
    }
  }

  // NEW: event delegation for upvote/share
  feedList?.addEventListener("click", async (e) => {
    const btn = e.target?.closest?.("button[data-action]");
    if (!btn) return;

    const token = getToken();
    if (!token) return window.location.replace("/signin");

    const action = btn.dataset.action;
    const postId = btn.dataset.id;

    try {
      if (action === "upvote") {
        const upEl = btn.querySelector("[data-up]");
        const current = Number(upEl?.textContent || 0);

        // naive toggle: if it increased before, user refresh resets; acceptable for MVP
        // Try upvote; if already upvoted, unvote.
        try {
          await postJSON(`/posts/${postId}/upvote`, token, {});
          if (upEl) upEl.textContent = String(current + 1);
        } catch {
          await delJSON(`/posts/${postId}/upvote`, token);
          if (upEl) upEl.textContent = String(Math.max(0, current - 1));
        }
      }

      if (action === "share") {
        await sharePost(token, postId, btn.dataset.title || "");
      }
    } catch (err) {
      setMsg(err.message, "error");
    }
  });

  function openModal() {
    if (!createPostModal) return;
    createPostModal.hidden = false;
    setCreateMsg("", "");
    createPostForm?.reset();
  }

  function closeModal() {
    if (!createPostModal) return;
    createPostModal.hidden = true;
  }

  createPostBtn?.addEventListener("click", openModal);

  createPostModal?.addEventListener("click", (e) => {
    const t = e.target;
    if (t?.dataset?.close) closeModal();
  });

  createPostForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    const token = getToken();
    if (!token) return window.location.replace("/signin");

    setCreateMsg("Posting...", "info");

    try {
      const fd = new FormData(createPostForm);
      const payload = {
        title: (fd.get("title") || "").toString().trim(),
        body: (fd.get("body") || "").toString().trim() || null,
        topic: (fd.get("topic") || "").toString().trim() || "general",
        category: (fd.get("category") || "").toString().trim() || "update",
      };

      await postJSON("/posts", token, payload);

      // refresh feed
      const feed = await fetchFeed(token);
      renderFeed(feed.items || []);

      setCreateMsg("Posted.", "success");
      setTimeout(closeModal, 250);
    } catch (err) {
      setCreateMsg(err.message, "error");
    }
  });

  function openDrawer() {
    if (!drawer) return;
    drawer.hidden = false;
  }

  function closeDrawer() {
    if (!drawer) return;
    drawer.hidden = true;
  }

  menuBtn?.addEventListener("click", openDrawer);
  drawer?.addEventListener("click", (e) => {
    const t = e.target;
    if (t?.dataset?.close) closeDrawer();
    const a = t?.closest?.("a[data-feed]");
    if (a) closeDrawer();
  });

  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape") closeDrawer();
  });

  async function init() {
    const token = getToken();
    if (!token) {
      window.location.replace("/signin");
      return;
    }

    setMsg("Loading dashboard...", "info");
    try {
      const [user, summary, feed, nav] = await Promise.all([
        fetchMe(token),
        fetchSummary(token),
        fetchFeed(token),
        fetchNav(), // NEW
      ]);

      renderDrawerNav(nav); // NEW
      renderUser(user);
      renderSummary(summary);
      renderFeed(feed.items || []);

      setMsg("", "");
    } catch (e) {
      setMsg("Session expired. Please sign in again.", "error");
      localStorage.removeItem(LS_TOKEN_KEY);
      setTimeout(() => window.location.replace("/signin"), 600);
    }
  }

  logoutBtn?.addEventListener("click", () => {
    localStorage.removeItem(LS_TOKEN_KEY);
    window.location.replace("/signin");
  });

  init();
})();
