(function () {
  const API = { register: "/register", signin: "/signin" };
  const LS_TOKEN_KEY = "auth_token";

  function byId(id) {
    return document.getElementById(id);
  }

  function setMsg(el, text, type) {
    if (!el) return;
    el.textContent = text || "";
    el.dataset.type = type || "";
  }

  function formToJSON(form) {
    const fd = new FormData(form);
    return Object.fromEntries(fd.entries());
  }

  async function postJSON(url, payload) {
    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || data.message || "Request failed");
    return data;
  }

  function saveToken(token) {
    if (token) localStorage.setItem(LS_TOKEN_KEY, token);
  }

  window.AuthPages = {
    initRegister({ formId, msgId }) {
      const form = byId(formId);
      const msg = byId(msgId);

      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        setMsg(msg, "Creating account...", "info");

        try {
          const payload = formToJSON(form);
          const data = await postJSON(API.register, payload);

          // your /register returns register_token
          saveToken(data.register_token);

          setMsg(msg, "Registered successfully. Redirecting to sign in...", "success");
          setTimeout(() => (window.location.href = "/signin"), 600);
        } catch (err) {
          setMsg(msg, err.message, "error");
        }
      });
    },

    initSignin({ formId, msgId }) {
      const form = byId(formId);
      const msg = byId(msgId);

      // already signed in -> go dashboard
      const existing = localStorage.getItem(LS_TOKEN_KEY);
      if (existing) window.location.replace("/dashboard");

      form.addEventListener("submit", async (e) => {
        e.preventDefault();
        setMsg(msg, "Signing in...", "info");

        try {
          const payload = formToJSON(form);
          const data = await postJSON(API.signin, payload);

          saveToken(data.token);

          setMsg(msg, "Signed in. Redirecting...", "success");
          setTimeout(() => window.location.assign("/dashboard"), 300);
        } catch (err) {
          setMsg(msg, err.message, "error");
        }
      });
    },
  };
})();
