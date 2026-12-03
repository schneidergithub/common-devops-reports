// Keep the direct watch link available to readers with scripting disabled.
for (const button of document.querySelectorAll(".film-play")) {
  button.hidden = false;
  button.addEventListener("click", () => {
    const frame = document.createElement("iframe");
    const url = new URL(button.dataset.embed);
    url.searchParams.set("autoplay", "1");
    frame.src = url.href;
    frame.title = button.closest("figure").querySelector("figcaption a").textContent;
    frame.allow = "autoplay; encrypted-media; picture-in-picture";
    frame.allowFullscreen = true;
    frame.referrerPolicy = "strict-origin-when-cross-origin";
    button.replaceWith(frame);
    frame.focus();
  }, { once: true });
}
