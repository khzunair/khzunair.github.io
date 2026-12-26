// Optional enhancements only. All content is in the HTML and works without this file.

const icon = (name) => `<svg class="icon" aria-hidden="true"><use href="#i-${name}" /></svg>`;

// Hero: the title, its sentence and the portrait's colour change together. Choosing a title stops the rotation.
const roles = document.querySelector(".roles");
if (roles) {
  const swaps = document.querySelectorAll(".role, .swap");
  const chips = roles.querySelectorAll("button");
  const portrait = document.querySelector(".portrait");
  let current = 0;
  const show = (i) => {
    current = i;
    swaps.forEach((s) => [...s.children].forEach((el, n) => el.classList.toggle("on", n === i)));
    chips.forEach((c, n) => c.setAttribute("aria-pressed", n === i));
    portrait.style.setProperty("--field", chips[i].dataset.colour);
  };
  const timer = matchMedia("(prefers-reduced-motion: reduce)").matches
    ? null
    : setInterval(() => show((current + 1) % chips.length), 4000);
  chips.forEach((chip, i) => chip.addEventListener("click", () => { clearInterval(timer); show(i); }));
}

// Booking links open Calendly in a pop-up. Its files load on the first click only; if they fail, the link opens normally.
document.addEventListener("click", (e) => {
  const link = e.target.closest('a[href^="https://calendly.com/"]');
  if (!link || e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
  e.preventDefault();
  const open = () => window.Calendly.initPopupWidget({ url: link.href });
  if (window.Calendly) return open();
  const css = document.createElement("link");
  css.rel = "stylesheet";
  css.href = "https://assets.calendly.com/assets/external/widget.css";
  const js = document.createElement("script");
  js.src = "https://assets.calendly.com/assets/external/widget.js";
  // Both must be ready: without its styles the pop-up opens at the foot of the page and scrolls there.
  const ready = (el) => new Promise((done, fail) => { el.onload = done; el.onerror = fail; });
  Promise.all([ready(css), ready(js)]).then(open).catch(() => { location.href = link.href; });
  document.head.append(css, js);
});

// Looping preview: plays only while visible, never when reduced motion is on, and can be paused.
document.querySelectorAll("[data-preview]").forEach((preview) => {
  const btn = preview.parentElement.querySelector(".video-toggle");
  let wanted = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  let visible = false;
  const sync = () => {
    if (wanted && visible) preview.play().catch(() => {});
    else preview.pause();
    btn.innerHTML = wanted ? `${icon("pause")}Pause` : `${icon("play")}Play`;
  };
  btn.hidden = false;
  btn.addEventListener("click", () => {
    wanted = !wanted;
    sync();
  });
  new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    sync();
  }, { threshold: 0.25 }).observe(preview);
});

// Video chapters: jump the player on this page instead of opening the file.
const player = document.getElementById("demo-video");
if (player) {
  // Search engines link to chapters as ?t=seconds (see the Clip markup on the page).
  const start = Number(new URLSearchParams(location.search).get("t"));
  if (start > 0) player.currentTime = start;
  document.querySelectorAll("[data-t]").forEach((link) => {
    link.addEventListener("click", (e) => {
      e.preventDefault();
      player.currentTime = Number(link.dataset.t);
      player.play();
      player.scrollIntoView({ block: "center" });
    });
  });
}

// Demo links open in a native <dialog>: data-demo is a YouTube id, data-video marks a local file.
// showModal() gives Escape-to-close and makes the page behind it inert.
const dialog = document.getElementById("demo-dialog");
if (dialog && typeof dialog.showModal === "function") {
  const frame = dialog.querySelector(".demo-frame");
  const title = dialog.querySelector("#demo-title");
  let opener = null;

  document.addEventListener("click", (e) => {
    const link = e.target.closest("a[data-demo], a[data-video]");
    if (!link || e.ctrlKey || e.metaKey || e.shiftKey || e.button !== 0) return;
    e.preventDefault();
    opener = link;
    title.textContent = link.dataset.title || "Project demo";
    let media;
    if (link.dataset.demo) {
      media = document.createElement("iframe");
      media.src = `https://www.youtube-nocookie.com/embed/${encodeURIComponent(link.dataset.demo)}?autoplay=1&rel=0`;
      media.title = title.textContent;
      media.allow = "autoplay; encrypted-media; fullscreen; picture-in-picture";
      media.allowFullscreen = true;
    } else {
      media = document.createElement("video");
      media.src = link.href;
      media.controls = true;
      media.autoplay = true;
      media.playsInline = true;
    }
    frame.replaceChildren(media);
    dialog.showModal();
    dialog.querySelector("[data-close]").focus();
  });

  dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (e) => {
    if (e.target === dialog) dialog.close(); // backdrop click
  });
  dialog.addEventListener("close", () => {
    frame.querySelector("video")?.pause();
    frame.replaceChildren(); // stop playback
    if (opener) opener.focus();
  });
}
