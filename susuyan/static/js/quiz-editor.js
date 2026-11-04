// Teacher quiz editor: add / remove questions and switch between multiple choice and true/false.
(function () {
  const list = document.getElementById("questions");
  // A hidden <template> holding one blank question, with __N__ where its number goes.
  const template = document.getElementById("q-template");
  if (!list || !template) return;

  // Each new question gets a fresh index so its field names never clash with existing ones.
  let nextIndex = list.querySelectorAll(".q-editor").length;

  // Update the "Question 1, 2, 3..." labels after adding or removing one.
  function renumber() {
    list.querySelectorAll(".q-editor .q-num").forEach((el, i) => { el.textContent = i + 1; });
  }

  // Connect one question block's buttons: the type menu and the Remove button.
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
      if (list.querySelectorAll(".q-editor").length > 1) {  // always keep at least one question
        block.remove();
        renumber();
      }
    });
  }

  list.querySelectorAll(".q-editor").forEach(wire);

  // "Add question": copy the template, give it a new number and put it at the end.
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
