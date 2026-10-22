// Teacher quiz editor: add / remove questions and switch between multiple choice and true/false.
(function () {
  const list = document.getElementById("questions");
  const template = document.getElementById("q-template");
  if (!list || !template) return;

  // Each new question gets a fresh index so its field names never clash with existing ones.
  let nextIndex = list.querySelectorAll(".q-editor").length;

  function renumber() {
    list.querySelectorAll(".q-editor .q-num").forEach((el, i) => { el.textContent = i + 1; });
  }

  function wire(block) {
    const type = block.querySelector(".q-type");
    const mcq = block.querySelector(".mcq-part");
    const tf = block.querySelector(".tf-part");
    type.addEventListener("change", () => {
      const isTF = type.value === "truefalse";
      mcq.hidden = isTF;
      tf.hidden = !isTF;
      // Only the visible part's "correct" radios are sent with the form.
      mcq.querySelectorAll('input[type=radio]').forEach((r) => { r.disabled = isTF; });
      tf.querySelectorAll('input[type=radio]').forEach((r) => { r.disabled = !isTF; });
    });
    block.querySelector(".remove-q").addEventListener("click", () => {
      if (list.querySelectorAll(".q-editor").length > 1) {
        block.remove();
        renumber();
      }
    });
  }

  list.querySelectorAll(".q-editor").forEach(wire);

  document.getElementById("add-q").addEventListener("click", () => {
    const html = template.innerHTML.replaceAll("__N__", String(nextIndex));
    nextIndex += 1;
    const holder = document.createElement("div");
    holder.innerHTML = html.trim();
    const block = holder.firstElementChild;
    list.appendChild(block);
    wire(block);
    renumber();
    block.querySelector('input[type=text]').focus();
  });
})();
