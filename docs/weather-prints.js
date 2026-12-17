// Serve only local, authored stills; do not add a render loop to the observatory.
import { PRINTS } from "./weather-catalog.js";

const folio = document.querySelector("#sky-folio");
const select = document.querySelector("#sky-print-choice");
const plate = document.querySelector("#sky-print-image");
const action = document.querySelector("#sky-print-action");
const caption = document.querySelector("#sky-print-note");

if (folio && select && plate && action && caption) {
  const allow = new Map(PRINTS.map(print => [print.id, print]));
  let revision = 0;
  let lastDrawn;
  const original = caption.textContent.trim();

  for (const { id, title } of PRINTS) {
    select.add(new Option(title, id));
  }

  const clear = (message = original) => {
    plate.hidden = true;
    plate.removeAttribute("src");
    plate.style.removeProperty("--print-focus");
    action.textContent = "Surprise me";
    select.value = "";
    caption.textContent = message;
  };

  async function setPrint(key) {
    const generation = ++revision;
    const print = allow.get(key);
    if (!print) {
      clear();
      return;
    }

    plate.hidden = true;
    caption.textContent = `Opening ${print.title}…`;
    select.value = key;
    action.textContent = "Clear print";
    // URL is from the fixed generated catalogue, not the select value,
    // page URL, user data, storage or a remote feed.
    plate.src = print.src;
    try {
      await plate.decode();
      if (generation !== revision) return;
      plate.style.setProperty("--print-focus", `${print.focus}%`);
      plate.hidden = false;
      lastDrawn = key;
      caption.textContent = print.note;
    } catch {
      if (generation === revision) clear("This print couldn’t load. The original sky is still available.");
    }
  }

  select.addEventListener("change", () => setPrint(select.value));
  action.addEventListener("click", () => {
    if (select.value) {
      setPrint("");
      return;
    }
    const candidates = PRINTS.filter(print => print.id !== lastDrawn);
    setPrint(candidates[Math.floor(Math.random() * candidates.length)].id);
  });
  clear();
  folio.hidden = false;
}
