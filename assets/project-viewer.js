/* Artwork viewer: progressively enhanced, keyboard-accessible, no dependencies. */
(() => {
  "use strict";
  if (!("HTMLDialogElement" in window) || typeof HTMLDialogElement.prototype.showModal !== "function") return;
  const images = [...document.querySelectorAll("main img")].filter(img => (img.getAttribute("src") || "").startsWith("assets/projects/"));
  if (!images.length) return;
  const dialog = document.createElement("dialog");
  dialog.className = "studio-viewer";
  dialog.setAttribute("aria-label", "Artwork detail viewer");
  dialog.innerHTML = '<div class="studio-viewer-bar"><strong data-view-count></strong><div class="studio-viewer-bar"><button type="button" data-view-zoom aria-pressed="false">Zoom in</button><a data-view-original target="_blank" rel="noopener noreferrer">Original ↗</a><button type="button" data-view-close>Close ×</button></div></div><div class="studio-viewer-stage" tabindex="0" aria-label="Artwork image; scroll when zoomed"><img alt=""></div><div class="studio-viewer-bar"><button type="button" data-view-prev>← Previous</button><span class="studio-viewer-caption" aria-live="polite"></span><button type="button" data-view-next>Next →</button></div>';
  document.body.append(dialog);
  const q = s => dialog.querySelector(s);
  const stage = q(".studio-viewer-stage"), image = q("img"), zoom = q("[data-view-zoom]");
  const previous = q("[data-view-prev]"), next = q("[data-view-next]");
  let index = 0, trigger = null, zoomed = false;
  function setZoom(value) {
    zoomed = value;
    stage.classList.toggle("is-zoomed", value);
    zoom.setAttribute("aria-pressed", String(value));
    zoom.textContent = value ? "Zoom out" : "Zoom in";
    stage.scrollTop = stage.scrollLeft = 0;
  }
  function show(i) {
    index = (i + images.length) % images.length;
    const source = images[index];
    image.src = source.currentSrc || source.src;
    image.alt = source.alt || "Portfolio artwork";
    q("[data-view-original]").href = source.src;
    q("[data-view-count]").textContent = "ARTWORK / " + (index + 1) + " of " + images.length;
    q(".studio-viewer-caption").textContent = image.alt;
    setZoom(false);
  }
  previous.disabled = next.disabled = images.length < 2;
  images.forEach((img, i) => {
    const button = document.createElement("button");
    button.type = "button"; button.className = "studio-view-trigger";
    button.textContent = "Inspect artwork ↗";
    button.setAttribute("aria-label", "Inspect artwork: " + (img.alt || String(i + 1)));
    (img.closest("a") || img).after(button);
    button.addEventListener("click", () => {
      trigger = button; show(i); dialog.showModal();
      document.body.classList.add("studio-viewer-lock"); q("[data-view-close]").focus();
    });
  });
  q("[data-view-close]").onclick = () => dialog.close();
  zoom.onclick = () => setZoom(!zoomed);
  previous.onclick = () => show(index - 1);
  next.onclick = () => show(index + 1);
  dialog.addEventListener("keydown", e => {
    if (zoomed || images.length < 2) return;
    if (e.key === "ArrowLeft") { e.preventDefault(); show(index - 1); }
    if (e.key === "ArrowRight") { e.preventDefault(); show(index + 1); }
  });
  dialog.addEventListener("close", () => {
    document.body.classList.remove("studio-viewer-lock");
    setZoom(false); trigger?.focus();
  });
})();
