// SPDX-License-Identifier: MIT
// A keyboard-friendly companion to the static loggia; no live API or animation loop.
const panes = [
  ["HTML", "#fab57e"], ["TypeScript", "#8dd3ed"], ["JavaScript", "#f0d280"],
  ["CSS", "#7cd8bd"], ["Python", "#bad896"], ["Shell", "#c9bbf5"]
];

function label(cls, value) {
  const span = document.createElement("span");
  span.className = cls;
  span.textContent = value;
  return span;
}

const integer = n => Number.isSafeInteger(n) && n >= 0 ? n : 0;
const digits = n => n.toLocaleString("en-US");

function bytes(value) {
  for (const [unit, size] of [["GB", 1e9], ["MB", 1e6], ["kB", 1e3]]) {
    if (value >= size) return (value / size).toFixed(unit === "GB" ? 2 : 1) + " " + unit;
  }
  return digits(value) + " B";
}

function share(value, total) {
  if (!total) return "—";
  return value && value * 1000 < total ? "<0.1%" : (value / total * 100).toFixed(1) + "%";
}

function stamp(iso, year = false) {
  const value = String(iso || "").slice(0, 10);
  if (!/^\d{4}-\d\d-\d\d$/.test(value) || Number.isNaN(Date.parse(value))) return "";
  return new Date(value).toLocaleDateString("en-GB", {
    day: "2-digit", month: "short", year: year ? "numeric" : undefined, timeZone: "UTC"
  });
}

function stack(snapshot) {
  const fields = Array.isArray(snapshot.langs5d) ? snapshot.langs5d : [];
  const rows = panes.map(([name, color]) => {
    const row = fields.find(field => field.name === name);
    return { name, color, size: integer(row?.bytes), repos: row ? integer(row.repos) : null };
  });
  const known = rows.reduce((sum, item) => sum + item.size, 0);
  const total = Math.max(known, integer(snapshot.metrics.bytes));
  rows.push({ name: "Other", color: "#99adc7", size: total - known, repos: null });
  const unit = Math.max(1, Math.ceil(Math.max(...rows.map(row => row.repos || 0)) / 10));

  document.getElementById("val-chars").textContent = bytes(total);
  const strip = document.getElementById("source-glass");
  const list = document.getElementById("source-rows");
  const toggle = document.getElementById("source-units");
  const measures = [];
  for (const { name, color, size, repos } of rows) {
    const band = label("glass-pane", "");
    band.style.flex = String(size) + " 1 0";
    band.style.background = color;
    strip.append(band);

    const row = document.createElement("li");
    row.style.setProperty("--glass", color);
    row.title = name + " · " + digits(size) + " bytes";
    const lights = label("loggia-arches", "");
    lights.setAttribute("aria-hidden", "true");
    if (repos !== null) {
      for (let i = 0; i < 10; i++) {
        const arch = label("loggia-window", "");
        arch.style.setProperty("--light", Math.min(100, Math.max(0, (repos/unit-i)*100)) + "%");
        lights.append(arch);
      }
    }
    const count = label("loggia-count", repos === null ? "" : digits(repos));
    if (repos !== null) count.append(label("sr-only", " repositories"));
    const amount = label("loggia-volume", share(size, total));
    measures.push({ amount, size });
    row.append(label("loggia-name", name), lights, count, amount);
    list.append(row);
  }
  document.getElementById("repo-unit").textContent = unit > 1 ? "Repos · " + unit + " per arch" : "Repos";
  toggle.addEventListener("click", () => {
    const absolute = toggle.getAttribute("aria-pressed") !== "true";
    toggle.setAttribute("aria-pressed", String(absolute));
    for (const { amount, size } of measures) {
      amount.textContent = absolute ? bytes(size) : share(size, total);
    }
  });
}

// Only subject-free records emitted by generate.collect_events are eligible.
// Rebuild the destination from literals and checked components, not a JSON href.
export function publicEvents(snapshot) {
  const seen = new Set();
  const records = [];
  if (!Array.isArray(snapshot.events)) return records;
  for (const item of snapshot.events) {
    if (item?.message !== "Public push" || typeof item.repo !== "string" ||
        !/^[a-zA-Z0-9_.-]{1,100}$/.test(item.repo) || /^\.{1,2}$/.test(item.repo) ||
        !/^(?:[01]\d|2[0-3]):[0-5]\d$/.test(item.time) || typeof item.url !== "string") continue;
    const prefix = "https://github.com/broamstuck-cybr/" + item.repo + "/commit/";
    const sha = item.url.slice(prefix.length);
    if (!item.url.startsWith(prefix) || !/^[a-f0-9]{40}$/.test(sha) ||
        /^0+$/.test(sha) || sha.slice(0, 7) !== item.sha || seen.has(sha)) continue;
    seen.add(sha);
    records.push({ repo: item.repo, day: stamp(item.day), time: item.time, sha: item.sha, href: prefix + sha });
    if (records.length >= 8) break;
  }
  return records;
}

function log(snapshot) {
  const events = publicEvents(snapshot);
  const button = document.getElementById("log-group");
  const list = document.getElementById("console-list");
  const length = document.getElementById("log-length");
  const groups = new Map();
  for (const row of events) groups.set(row.repo, (groups.get(row.repo) || 0) + 1);
  button.hidden = !events.length;
  const render = (grouped, expanded = false) => {
    const count = grouped ? groups.size : events.length;
    length.hidden = count <= 4;
    length.setAttribute("aria-expanded", String(expanded));
    length.textContent = expanded ? "Show fewer" : `Show all ${count} ${grouped ? "repos" : "records"}`;
    button.setAttribute("aria-pressed", String(grouped));
    list.replaceChildren();
    if (!events.length) {
      list.append(label("state-panel", "No verified push records."));
      return;
    }
    const seen = new Set();
    for (const event of events) {
      if (!expanded && list.childElementCount === 4) break;
      if (grouped && seen.has(event.repo)) continue;
      seen.add(event.repo);
      const row = document.createElement("a");
      row.className = "console-row";
      row.href = event.href;
      row.target = "_blank";
      row.rel = "noopener noreferrer";
      const when = [event.day, event.time].filter(Boolean).join(" ");
      const n = groups.get(event.repo);
      row.append(label("console-time", grouped ? n + (n === 1 ? " record" : " records") : when),
        label("console-repo", event.repo), label("console-sha", event.sha));
      row.title = (grouped ? "Latest · " : "") + event.repo + " · " + when + " UTC · " + event.sha;
      list.append(row);
    }
  };
  button.addEventListener("click", () => render(button.getAttribute("aria-pressed") !== "true"));
  length.addEventListener("click", () => {
    render(button.getAttribute("aria-pressed") === "true", length.getAttribute("aria-expanded") !== "true");
  });
  render(false);
}

export function mountLoggia(snapshot) {
  const date = stamp(snapshot.sourceDate || snapshot.updatedAt, true);
  const diskDay = stamp(snapshot.publicDisk?.date, true);
  const kib = integer(snapshot.publicDisk?.kib);
  if (diskDay && kib > 0 && Number.isSafeInteger(kib * 1024)) {
    document.getElementById("public-disk").hidden = false;
    document.getElementById("val-disk").textContent = bytes(kib * 1024);
    document.getElementById("disk-stamp").textContent = diskDay;
  }
  document.getElementById("source-stamp").textContent = ["Source · no forks", date].filter(Boolean).join(" · ");
  document.getElementById("log-stamp").textContent = ["UTC", stamp(snapshot.logDate || snapshot.updatedAt, true)].filter(Boolean).join(" · ");
  stack(snapshot);
  log(snapshot);
}
