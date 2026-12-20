// Optional enhancements only. All content is in the HTML and works without this file.

// Mobile menu
const toggle = document.querySelector(".nav-toggle");
const nav = document.getElementById("site-nav");
if (toggle && nav) {
  const setMenu = (open) => {
    nav.classList.toggle("open", open);
    toggle.setAttribute("aria-expanded", String(open));
    toggle.textContent = open ? "Close" : "Menu";
  };
  toggle.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
  nav.addEventListener("click", (e) => {
    if (e.target.closest("a")) setMenu(false);
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && nav.classList.contains("open")) {
      setMenu(false);
      toggle.focus();
    }
  });
}

// Demo videos: plain YouTube links that open in a native <dialog> when possible.
// <dialog>.showModal() gives Escape-to-close and makes the page behind it inert.
const dialog = document.getElementById("demo-dialog");
if (dialog && typeof dialog.showModal === "function") {
  const frame = dialog.querySelector(".demo-frame");
  const title = dialog.querySelector("#demo-title");
  let opener = null;

  document.addEventListener("click", (e) => {
    const link = e.target.closest("a[data-demo]");
    if (!link || e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    opener = link;
    title.textContent = link.dataset.title || "Project demo";
    const iframe = document.createElement("iframe");
    iframe.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(link.dataset.demo)}?autoplay=1&rel=0`;
    iframe.title = title.textContent;
    iframe.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
    iframe.allowFullscreen = true;
    frame.replaceChildren(iframe);
    dialog.showModal();
    dialog.querySelector("[data-close]").focus();
  });

  dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (e) => {
    if (e.target === dialog) dialog.close(); // backdrop click
  });
  dialog.addEventListener("close", () => {
    frame.replaceChildren(); // stop playback
    if (opener) opener.focus();
  });
}

// Copy email: report success only after the clipboard write resolves.
document.querySelectorAll("[data-copy]").forEach((btn) => {
  if (!navigator.clipboard) return; // stays hidden; the address remains selectable
  const status = btn.parentElement.querySelector(".copy-status");
  btn.hidden = false;
  btn.addEventListener("click", () => {
    navigator.clipboard.writeText(btn.dataset.copy).then(
      () => (status.textContent = "Copied to clipboard."),
      () => (status.textContent = "Could not copy. Select the address above instead."),
    );
  });
});
