let csrf = "";

async function account() {
  const response = await fetch(document.body.dataset.meUrl);
  if (!response.ok) return null;
  const user = await response.json();
  csrf = user.csrf;
  return user;
}

async function refresh() {
  const user = await account();
  const identity = document.querySelector("#identity");
  if (identity) identity.textContent = user ? `${user.username} (${user.role}), ID ${user.id}` : "You are signed out.";
  const roles = document.querySelector("#roles");
  if (roles) roles.hidden = !user || user.role !== "admin";
  const commentForm = document.querySelector("#comment-form");
  if (commentForm) commentForm.hidden = !user;
  const commentLogin = document.querySelector("#comment-login");
  if (commentLogin) commentLogin.hidden = !!user;
  const comments = document.querySelector("#comments");
  if (comments) {
    const response = await fetch(comments.dataset.url);
    const status = document.querySelector("#comment-status");
    if (response.ok) {
      const data = await response.json();
      const list = document.querySelector("#comment-list");
      list.replaceChildren();
      for (const comment of data.comments) {
        const item = document.createElement("article");
        const author = document.createElement("p");
        author.textContent = `${comment.author} · ${comment.created_at}`;
        const body = document.createElement("p");
        body.textContent = comment.body;
        item.append(author, body);
        list.append(item);
      }
      status.textContent = data.comments.length ? "Latest comments" : "No comments yet.";
    } else { status.textContent = "Comments could not be loaded."; }
  }
  const posts = document.querySelector("#my-posts");
  if (posts && user) {
    const response = await fetch(posts.dataset.url);
    posts.textContent = JSON.stringify(await response.json(), null, 2);
  }
}

document.querySelectorAll("form[data-endpoint]").forEach(form => {
  form.addEventListener("submit", async event => {
    event.preventDefault();
    if (form.dataset.confirm && !window.confirm(form.dataset.confirm)) return;
    const output = form.querySelector(".result");
    try {
      const data = Object.fromEntries(new FormData(form));
      let url = form.dataset.endpoint;
      // Templates build the address with ID 0; the form supplies the real one.
      if ("id" in data) { url = url.replace("/0", "/" + encodeURIComponent(data.id)); delete data.id; }
      if ("publish_at" in data) {
        const localTime = form.querySelector('input[name="publish_at"][type="datetime-local"]');
        data.publish_at = !data.publish_at ? null : localTime ? new Date(data.publish_at).toISOString() : data.publish_at;
      }
      const response = await fetch(url, {
        method: form.dataset.method || "POST",
        headers: {"Content-Type": "application/json", "X-CSRF-Token": csrf},
        body: JSON.stringify(data),
      });
      const result = response.status === 204 ? null : await response.json();
      output.textContent = response.ok
        ? (response.status === 204 ? "Post deleted." : "Saved: " + JSON.stringify(result))
        : result.detail || "Check your fields.";
      if (response.ok && form.id === "comment-form") form.reset();
      await refresh();
    } catch (error) { output.textContent = "The request could not be completed."; }
  });
});

document.querySelector("#logout")?.addEventListener("click", async () => {
  await fetch(document.body.dataset.logoutUrl, {method: "POST", headers: {"X-CSRF-Token": csrf}});
  csrf = "";
  await refresh();
});
refresh();
