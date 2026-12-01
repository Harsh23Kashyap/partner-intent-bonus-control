import type { Pair, Side, StudyData } from "./data";

export type View = Side | "both";
export const NS = "http://www.w3.org/2000/svg";
const CELL = 40;
const PAD = 10;
const N = 9;

export function svgEl<K extends keyof SVGElementTagNameMap>(name: K, attrs: Record<string, string | number> = {}, text?: string): SVGElementTagNameMap[K] {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

export const VIEW_NAMES: Record<View, string> = { p1: "player one's side", p2: "player two's side", both: "both sides" };

export function cellName([row, col]: [number, number]): string {
  return `row ${row + 1}, column ${col + 1}`;
}

// A wall belongs to one side, the other, or both; on a single-side view only that side's walls exist.
function wallClass(a: boolean, b: boolean, view: View): string | null {
  if (view === "p1") return a ? "wall wall-1" : null;
  if (view === "p2") return b ? "wall wall-2" : null;
  if (a && b) return "wall wall-both";
  if (a) return "wall wall-1";
  return b ? "wall wall-2" : null;
}

export function drawBoard(data: StudyData, pair: Pair, view: View, titleId: string): SVGSVGElement {
  const size = N * CELL + 2 * PAD;
  const svg = svgEl("svg", { viewBox: `0 0 ${size} ${size}`, role: "img", "aria-labelledby": titleId, class: "board" });
  svg.append(svgEl("title", { id: titleId }, `Maze ${pair.maze} from ${VIEW_NAMES[view]}. The gnome starts at ${cellName(pair.start)} and the treasure is at ${cellName(pair.goal)}.`));
  svg.append(svgEl("rect", { x: PAD, y: PAD, width: N * CELL, height: N * CELL, rx: 4, class: "board-stock" }));
  const grid = svgEl("g", { class: "grid" });
  for (let k = 1; k < N; k++) {
    grid.append(svgEl("line", { x1: PAD + k * CELL, y1: PAD, x2: PAD + k * CELL, y2: PAD + N * CELL }));
    grid.append(svgEl("line", { x1: PAD, y1: PAD + k * CELL, x2: PAD + N * CELL, y2: PAD + k * CELL }));
  }
  svg.append(grid);
  const maze = data.mazes[pair.maze];
  const walls = svgEl("g", { class: "walls" });
  for (let r = 0; r < N; r++) {
    for (let c = 0; c < N - 1; c++) {
      const cls = wallClass(maze.p1.v[r][c] === "1", maze.p2.v[r][c] === "1", view);
      if (cls) walls.append(svgEl("line", { x1: PAD + (c + 1) * CELL, y1: PAD + r * CELL, x2: PAD + (c + 1) * CELL, y2: PAD + (r + 1) * CELL, class: cls }));
    }
  }
  for (let r = 0; r < N - 1; r++) {
    for (let c = 0; c < N; c++) {
      const cls = wallClass(maze.p1.h[r][c] === "1", maze.p2.h[r][c] === "1", view);
      if (cls) walls.append(svgEl("line", { x1: PAD + c * CELL, y1: PAD + (r + 1) * CELL, x2: PAD + (c + 1) * CELL, y2: PAD + (r + 1) * CELL, class: cls }));
    }
  }
  svg.append(walls);
  svg.append(svgEl("rect", { x: PAD, y: PAD, width: N * CELL, height: N * CELL, rx: 4, class: "board-edge" }));
  const centre = ([row, col]: [number, number]) => [PAD + col * CELL + CELL / 2, PAD + row * CELL + CELL / 2];
  const [gx, gy] = centre(pair.goal);
  svg.append(svgEl("path", { d: `M ${gx} ${gy - 12} L ${gx + 12} ${gy} L ${gx} ${gy + 12} L ${gx - 12} ${gy} Z`, class: "goal" }));
  const [sx, sy] = centre(pair.start);
  svg.append(svgEl("circle", { cx: sx, cy: sy, r: 11, class: "start" }));
  svg.append(svgEl("circle", { cx: sx, cy: sy - 3, r: 3.5, class: "start-eye" }));
  return svg;
}

export function boardLegend(view: View): HTMLElement {
  const ul = document.createElement("ul");
  ul.className = "legend";
  const items: [string, string][] = [];
  if (view !== "p2") items.push(["ink-1", view === "both" ? "Only player one's side" : "Player one's walls"]);
  if (view !== "p1") items.push(["ink-2", view === "both" ? "Only player two's side" : "Player two's walls"]);
  if (view === "both") items.push(["ink-both", "Both sides"]);
  items.push(["mark-start", "Gnome start"], ["mark-goal", "Treasure"]);
  for (const [cls, label] of items) {
    const li = document.createElement("li");
    li.innerHTML = `<i class="swatch ${cls}" aria-hidden="true"></i>`;
    li.append(label);
    ul.append(li);
  }
  return ul;
}
