import "@fontsource-variable/bricolage-grotesque/wght.css";
import "@fontsource/ibm-plex-sans/400.css";
import "@fontsource/ibm-plex-sans/500.css";
import "@fontsource/ibm-plex-sans/600.css";
import "./styles.css";
import { boardLegend, cellName, drawBoard, type View } from "./board";
import { drawRuler, drawStrip, layoutStrip } from "./charts";
import { loadData, type Pair, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

const PREFS_KEY = "coordination-site-prefs";
interface Prefs { side: View; maze: string; band: string; outcome: string; pair: number | null }
const DEFAULTS: Prefs = { side: "both", maze: "all", band: "all", outcome: "all", pair: null };

const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const mainEl = $("#main");
const status = $("#status");
const errorBox = $("#error");

let data: StudyData;
let prefs: Prefs = { ...DEFAULTS };
let filtered: Pair[] = [];
let selected: Pair;
let playback: Playback | null = null;
let shown = 0;
let started = false;

function sanitize(p: Prefs, d: StudyData): Prefs {
  const ok = (v: unknown, allowed: string[]) => (typeof v === "string" && allowed.includes(v) ? v : "all");
  return {
    side: (["p1", "p2", "both"] as const).includes(p.side as View) ? p.side : "both",
    maze: ok(p.maze, ["all", ...Object.keys(d.mazes)]),
    band: ok(p.band, ["all", "0", "1", "2"]),
    outcome: ok(p.outcome, ["all", "fewer", "more", "same"]),
    pair: typeof p.pair === "number" && d.pairs.some((x) => x.i === p.pair) ? p.pair : null,
  };
}

function outcomeOf(p: Pair): "fewer" | "more" | "same" {
  const c = p.arms.self_plan.steps;
  const b = p.arms.discounted.steps;
  return c < b ? "fewer" : c > b ? "more" : "same";
}

function renderExample(): void {
  const p = data.pairs.find((x) => x.i === data.example)!;
  $("#example-head").textContent = `Pair ${p.i}, maze ${p.maze}, both sides of the board`;
  $('[data-slot="example-board"]').replaceChildren(drawBoard(data, p, "both", "example-board-title"));
  $('[data-slot="example-legend"]').replaceChildren(boardLegend("both"));
  $('[data-slot="example-bars"]').replaceChildren(armBars(p, "example"));
}

function armBars(p: Pair, prefix: string): HTMLElement {
  const wrap = document.createElement("div");
  wrap.className = "arm-bars";
  const grid = document.createElement("div");
  grid.className = "arm-grid";
  wrap.append(grid);
  const max = Math.max(...data.arms.map((a) => p.arms[a.key].steps));
  for (const a of data.arms) {
    const rec = p.arms[a.key];
    const row = document.createElement("div");
    row.className = `arm-row arm-${a.key}`;
    const label = document.createElement("span");
    label.className = "arm-name";
    label.id = `${prefix}-arm-${a.key}`;
    label.textContent = a.name;
    const bar = document.createElement("span");
    bar.className = "arm-bar";
    bar.setAttribute("aria-hidden", "true");
    bar.style.setProperty("--w", `${(rec.steps / max) * 100}%`);
    const value = document.createElement("span");
    value.className = "arm-value";
    value.textContent = `${rec.steps} steps${rec.success ? "" : ", not finished"}`;
    row.append(label, bar, value);
    grid.append(row);
  }
  return wrap;
}

function renderClaims(): void {
  const list = $('[data-slot="claims"]');
  list.replaceChildren();
  for (const c of data.claims) {
    const li = document.createElement("li");
    li.id = `claim-${c.id}`;
    const head = document.createElement("p");
    head.className = "claim-head";
    head.textContent = `${c.id}, ${c.label}`;
    const body = document.createElement("p");
    body.textContent = c.text;
    li.append(head, body);
    list.append(li);
  }
}

function renderRuler(): void {
  const slot = $('[data-slot="ruler"]');
  slot.replaceChildren(drawRuler(data, slot.clientWidth || 640));
}

function renderStrip(): void {
  const slot = $('[data-slot="strip"]');
  const lay = layoutStrip(data, slot.clientWidth || 640);
  slot.replaceChildren(drawStrip(data, lay));
  applyShown();
}

function applyShown(): void {
  const dots = document.querySelectorAll<SVGCircleElement>('[data-slot="strip"] .dot');
  dots.forEach((dot) => {
    const k = Number(dot.dataset.k);
    dot.classList.toggle("off", k >= shown);
    dot.classList.toggle("picked", Number(dot.dataset.pair) === selected?.i);
  });
  const range = $<HTMLInputElement>("#shown");
  range.value = String(shown);
  range.setAttribute("aria-valuetext", `${shown} of ${data.pairs.length} pairs shown`);
  const latest = $("#strip-latest");
  if (shown === 0) latest.textContent = "No pairs shown yet.";
  else {
    const p = data.pairs[shown - 1];
    latest.textContent = `${shown} of ${data.pairs.length} pairs shown. Latest: pair ${p.i}, maze ${p.maze}, control ${p.arms.self_plan.steps} steps, IntentMCTS ${p.arms.discounted.steps} steps.`;
  }
}

function setupPlayback(): void {
  const play = $<HTMLButtonElement>("#play");
  const state = $("#playstate");
  const range = $<HTMLInputElement>("#shown");
  range.max = String(data.pairs.length);
  playback = new Playback(data.pairs.length + 1, 40, (i) => { shown = i; applyShown(); }, (s) => {
    play.dataset.state = s;
    play.querySelector("span")!.textContent = s === "playing" ? "Pause" : "Play";
    state.textContent = s === "playing" ? "Playing" : s === "done" ? "Done, all pairs shown" : "Paused";
  });
  const syncMotion = () => { play.hidden = reducedMotion.matches; if (reducedMotion.matches) playback!.pause(); };
  reducedMotion.addEventListener("change", syncMotion);
  syncMotion();
  play.addEventListener("click", () => {
    if (play.dataset.state === "playing") { playback!.pause(); return; }
    if (shown >= data.pairs.length) playback!.jump(0);
    playback!.play();
  });
  $("#step-back").addEventListener("click", () => { playback!.pause(); playback!.jump(shown - 1); });
  $("#step-forward").addEventListener("click", () => { playback!.pause(); playback!.jump(shown + 1); });
  $("#reset").addEventListener("click", () => { playback!.reset(); });
  range.addEventListener("input", () => { playback!.pause(); playback!.jump(Number(range.value)); });
  shown = data.pairs.length;
  playback.jump(shown);
}

function matches(p: Pair, query: string): boolean {
  if (prefs.maze !== "all" && p.maze !== prefs.maze) return false;
  if (prefs.band !== "all" && String(p.band) !== prefs.band) return false;
  if (prefs.outcome !== "all" && outcomeOf(p) !== prefs.outcome) return false;
  return query === "" || String(p.i).startsWith(query);
}

function renderList(keepFocus = false): void {
  const query = $<HTMLInputElement>("#find").value.trim();
  filtered = data.pairs.filter((p) => matches(p, query));
  const list = $("#pair-list");
  list.replaceChildren();
  $("#no-match").hidden = filtered.length > 0;
  list.hidden = filtered.length === 0;
  $("#match-count").textContent = filtered.length === 1 ? "1 pair matches" : `${filtered.length} pairs match`;
  for (const p of filtered) {
    const opt = document.createElement("div");
    opt.className = "pair-option";
    opt.id = `pair-opt-${p.i}`;
    opt.setAttribute("role", "option");
    opt.dataset.pair = String(p.i);
    const a = document.createElement("span");
    a.textContent = `Pair ${p.i}, maze ${p.maze}`;
    const b = document.createElement("span");
    b.className = "meta";
    b.textContent = `control ${p.arms.self_plan.steps}, IntentMCTS ${p.arms.discounted.steps}`;
    opt.append(a, b);
    list.append(opt);
  }
  if (filtered.length && !filtered.some((p) => p.i === selected.i)) select(filtered[0], keepFocus);
  else markSelected(keepFocus);
}

function markSelected(scroll: boolean): void {
  const list = $("#pair-list");
  list.querySelectorAll(".pair-option").forEach((o) => o.setAttribute("aria-selected", String(Number((o as HTMLElement).dataset.pair) === selected.i)));
  const active = document.getElementById(`pair-opt-${selected.i}`);
  if (active) {
    list.setAttribute("aria-activedescendant", active.id);
    if (scroll) active.scrollIntoView({ block: "nearest" });
  } else list.removeAttribute("aria-activedescendant");
}

function select(p: Pair, scroll = true): void {
  selected = p;
  prefs.pair = p.i;
  writePrefs(PREFS_KEY, prefs);
  markSelected(scroll);
  renderCase();
  applyShown();
}

function renderCase(): void {
  const p = selected;
  $("#case-title").textContent = `Pair ${p.i}, maze ${p.maze}`;
  $('[data-slot="case-board"]').replaceChildren(drawBoard(data, p, prefs.side, "case-board-title"));
  $('[data-slot="case-legend"]').replaceChildren(boardLegend(prefs.side));
  const facts: [string, string][] = [
    ["Gnome start", cellName(p.start)],
    ["Treasure", cellName(p.goal)],
    ["Oracle length", `${p.oracle} (band ${data.bands[p.band]})`],
    ["Seed (all three arms)", String(p.seed)],
  ];
  const dl = $("#case-facts");
  dl.replaceChildren();
  for (const [k, v] of facts) {
    const cell = document.createElement("div");
    const dt = document.createElement("dt");
    dt.textContent = k;
    const dd = document.createElement("dd");
    dd.textContent = v;
    cell.append(dt, dd);
    dl.append(cell);
  }
  const arms = $("#case-arms");
  arms.replaceChildren(armBars(p, "case"));
  const columns = ["Steps", "Switches", "Reached the treasure"];
  const table = document.createElement("table");
  table.className = "arm-table";
  // Explicit roles keep the table semantics when narrow widths restyle the rows as blocks.
  table.setAttribute("role", "table");
  table.innerHTML = `<caption>Recorded episodes for this pair</caption><thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">Arm</th>${columns.map((c) => `<th scope="col" role="columnheader">${c}</th>`).join("")}</tr></thead>`;
  const tbody = document.createElement("tbody");
  tbody.setAttribute("role", "rowgroup");
  for (const a of data.arms) {
    const rec = p.arms[a.key];
    const tr = document.createElement("tr");
    tr.setAttribute("role", "row");
    const th = document.createElement("th");
    th.scope = "row";
    th.setAttribute("role", "rowheader");
    th.textContent = a.name;
    tr.append(th);
    [String(rec.steps), String(rec.switches), rec.success ? "Yes" : "No"].forEach((v, k) => {
      const td = document.createElement("td");
      td.setAttribute("role", "cell");
      const label = document.createElement("span");
      label.className = "cell-label";
      label.setAttribute("aria-hidden", "true");
      label.textContent = columns[k];
      td.append(label, v);
      tr.append(td);
    });
    tbody.append(tr);
  }
  table.append(tbody);
  const scroller = document.createElement("div");
  scroller.className = "table-scroll";
  scroller.setAttribute("role", "region");
  scroller.setAttribute("aria-label", "Recorded episodes for this pair");
  scroller.tabIndex = 0;
  scroller.append(table);
  arms.append(scroller);
  const c = p.arms.self_plan.steps;
  const b = p.arms.discounted.steps;
  const word = c < b ? "fewer steps than" : c > b ? "more steps than" : "the same number of steps as";
  $("#case-compare").textContent = `On this pair the control took ${word} IntentMCTS (${c} against ${b}), and No-Intent took ${p.arms.none.steps}. One pair says little on its own: the ratio over all pairs is in the ruler below.`;
}

function exportCase(): void {
  const p = selected;
  const payload = {
    kind: "case packet",
    mode: data.mode,
    pair: { index: p.i, maze: p.maze, start: p.start, goal: p.goal, band: p.band, band_label: data.bands[p.band], oracle: p.oracle, seed: p.seed },
    episodes: data.arms.map((a) => ({ arm: a.key, letter: a.letter, name: a.name, ...p.arms[a.key] })),
    board_view: prefs.side,
    sources: {
      episodes: data.provenance.episodes,
      episodes_sha256: data.provenance.episodes_sha256,
      validation: data.provenance.validation,
      validation_sha256: data.provenance.validation_sha256,
      maze_layout_sha256: data.mazes[p.maze].sha256,
      upstream_repo: data.provenance.upstream_repo,
      upstream_commit: data.provenance.upstream_commit,
    },
    checker: "python3 tools/check_export.py <this file>",
  };
  downloadJson(`pair-${p.i}-case-packet.json`, payload, data, ["C3", "C8"]);
}

function bindControls(): void {
  for (const name of ["maze", "band", "outcome", "side"] as const) {
    document.querySelectorAll<HTMLInputElement>(`input[name="${name}"]`).forEach((input) => {
      input.checked = input.value === prefs[name];
      input.addEventListener("change", () => {
        if (!input.checked) return;
        (prefs as unknown as Record<string, string>)[name] = input.value;
        writePrefs(PREFS_KEY, prefs);
        if (name === "side") renderCase();
        else renderList();
      });
    });
  }
  $("#find").addEventListener("input", () => renderList());
  $("#clear-filters").addEventListener("click", () => {
    prefs = { ...prefs, maze: "all", band: "all", outcome: "all" };
    $<HTMLInputElement>("#find").value = "";
    for (const name of ["maze", "band", "outcome"]) document.querySelector<HTMLInputElement>(`input[name="${name}"][value="all"]`)!.checked = true;
    writePrefs(PREFS_KEY, prefs);
    renderList();
    $("#pair-list").focus();
  });
  const list = $("#pair-list");
  list.addEventListener("click", (e) => {
    const opt = (e.target as HTMLElement).closest<HTMLElement>(".pair-option");
    if (opt) select(data.pairs.find((x) => x.i === Number(opt.dataset.pair))!, false);
  });
  list.addEventListener("keydown", (e) => {
    const pos = filtered.findIndex((x) => x.i === selected.i);
    const moves: Record<string, number> = { ArrowDown: pos + 1, ArrowUp: pos - 1, Home: 0, End: filtered.length - 1, PageDown: pos + 10, PageUp: pos - 10 };
    if (!(e.key in moves) || !filtered.length) return;
    e.preventDefault();
    select(filtered[Math.max(0, Math.min(filtered.length - 1, moves[e.key]))]);
  });
  const step = (delta: number) => {
    if (!filtered.length) return;
    const pos = filtered.findIndex((x) => x.i === selected.i);
    select(filtered[(pos + delta + filtered.length) % filtered.length]);
  };
  $("#prev-pair").addEventListener("click", () => step(-1));
  $("#next-pair").addEventListener("click", () => step(1));
  $("#export").addEventListener("click", exportCase);
  let timer: number | undefined;
  window.addEventListener("resize", () => {
    window.clearTimeout(timer);
    timer = window.setTimeout(() => { renderRuler(); renderStrip(); }, 150);
  });
}

function render(): void {
  prefs = sanitize(readPrefs<Prefs>(PREFS_KEY, DEFAULTS), data);
  selected = data.pairs.find((x) => x.i === (prefs.pair ?? data.example))!;
  document.querySelectorAll<HTMLElement>(".needs-data").forEach((el) => { el.hidden = false; });
  mainEl.setAttribute("data-ready", "");
  renderExample();
  renderClaims();
  renderRuler();
  if (!started) { bindControls(); setupPlayback(); started = true; }
  renderStrip();
  renderList();
  renderCase();
}

async function start(): Promise<void> {
  status.classList.remove("settled");
  status.setAttribute("aria-busy", "true");
  mainEl.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    data = await loadData();
    render();
    status.textContent = "Saved results loaded";
    status.classList.add("settled");
  } catch {
    mainEl.removeAttribute("data-ready");
    document.querySelectorAll<HTMLElement>(".needs-data").forEach((el) => { el.hidden = true; });
    status.textContent = "The saved results could not be loaded";
    status.classList.add("settled");
    errorBox.hidden = false;
  } finally {
    status.setAttribute("aria-busy", "false");
    mainEl.setAttribute("aria-busy", "false");
  }
}

window.addEventListener("beforeprint", () => document.querySelectorAll("details").forEach((d) => { d.open = true; }));
$("#retry").addEventListener("click", () => void start());
void start();
