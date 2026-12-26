// Optional enhancements only. All content is in the HTML and works without this file.

const icon = (name) => `<svg class="icon" aria-hidden="true"><use href="#i-${name}" /></svg>`;

// One timer for everything: the hero title, its sentence and tab, the portrait and the buttons change together.
// Pages without the hero change only their meeting buttons. Choosing a tab stops the rotation on that colour.
const themes = [["--dawn", "--ink"], ["--mededport", "--bg"], ["--ielts", "--bg"]]; // background, text
const swaps = document.querySelectorAll(".role, .swap");
const chips = document.querySelectorAll(".roles button");
let current = 0;
const show = (i) => {
  current = i;
  swaps.forEach((s) => [...s.children].forEach((el, n) => el.classList.toggle("on", n === i)));
  chips.forEach((c, n) => c.setAttribute("aria-pressed", n === i));
  document.documentElement.style.setProperty("--accent", `var(${themes[i][0]})`);
  document.documentElement.style.setProperty("--on-accent", `var(${themes[i][1]})`);
};
const timer = matchMedia("(prefers-reduced-motion: reduce)").matches
  ? null
  : setInterval(() => show((current + 1) % themes.length), 4000);
chips.forEach((chip, i) => chip.addEventListener("click", () => { clearInterval(timer); show(i); }));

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

// Silent looping preview: plays only while visible, and never when reduced motion is on.
document.querySelectorAll("[data-preview]").forEach((preview) => {
  preview.addEventListener("contextmenu", (e) => e.preventDefault());
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  new IntersectionObserver(([entry]) => {
    if (entry.isIntersecting) preview.play().catch(() => {});
    else preview.pause();
  }, { threshold: 0.25 }).observe(preview);
});

// Demo player: sound on, one button to mute. No pause and no download.
// Browsers refuse sound before a click, so the button starts the video first, and replays it at the end.
function setUpPlayer(video) {
  const btn = document.createElement("button");
  btn.type = "button";
  btn.className = "btn player-btn";
  const idle = () => video.paused || video.ended;
  const draw = () => {
    btn.innerHTML = idle() ? `${icon("play")}${video.ended ? "Play again" : "Play with sound"}`
      : video.muted ? `${icon("sound")}Turn sound on` : `${icon("muted")}Mute`;
    btn.classList.toggle("player-start", idle());
  };
  const start = () => video.play().catch(draw);
  video.controls = false;
  video.disablePictureInPicture = true;
  btn.addEventListener("click", () => {
    if (idle()) start();
    else video.muted = !video.muted;
  });
  video.addEventListener("contextmenu", (e) => e.preventDefault());
  // A keyboard media key can still pause a video, so carry on if it is still on the page.
  video.addEventListener("pause", () => { if (video.isConnected && !video.ended) start(); });
  ["play", "playing", "pause", "ended", "volumechange"].forEach((n) => video.addEventListener(n, draw));
  video.after(btn);
  draw();
}

// Video chapters: jump the player on this page.
const player = document.getElementById("demo-video");
if (player) {
  setUpPlayer(player);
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

// Demo links open in a native <dialog>: data-demo is a YouTube id, data-video a local file.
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
      media.src = link.dataset.video;
      media.playsInline = true;
    }
    frame.replaceChildren(media);
    dialog.showModal();
    if (link.dataset.video) {
      setUpPlayer(media);
      media.play().catch(() => {});
    }
    dialog.querySelector("[data-close]").focus();
  });

  dialog.querySelector("[data-close]").addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", (e) => {
    if (e.target === dialog) dialog.close(); // backdrop click
  });
  dialog.addEventListener("close", () => {
    const video = frame.querySelector("video");
    frame.replaceChildren(); // removed first, so the player does not resume
    video?.pause();
    if (opener) opener.focus();
  });
}
