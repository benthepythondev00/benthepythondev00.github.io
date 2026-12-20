/* Enhance the static examples without making their text depend on JavaScript. */
document.querySelectorAll(".command").forEach(function (block) {
  const toolbar = block.querySelector(".command-tools");
  const button = toolbar.querySelector("button");
  const status = toolbar.querySelector("[role=status]");
  const hint = toolbar.querySelector(".scroll-hint");
  const pre = block.querySelector("pre");
  const code = pre.querySelector("code");
  let reset;

  function updateHint() {
    hint.hidden = pre.scrollLeft + pre.clientWidth >= pre.scrollWidth - 1;
  }

  toolbar.hidden = false;
  updateHint();
  pre.addEventListener("scroll", updateHint, { passive: true });
  window.addEventListener("resize", updateHint);
  document.fonts.ready.then(updateHint);

  button.addEventListener("click", async function () {
    clearTimeout(reset);
    try {
      await navigator.clipboard.writeText(code.textContent);
      status.textContent = button.dataset.copied;
    } catch {
      const selection = window.getSelection();
      selection.selectAllChildren(code);
      status.textContent = button.dataset.selected;
    }
    reset = setTimeout(function () { status.textContent = ""; }, 4000);
  });
});
