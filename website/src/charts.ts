import { svgEl } from "./board";
import type { Pair, StudyData } from "./data";

const FONT = 13;

export function drawRuler(data: StudyData, width: number): SVGSVGElement {
  const r = data.result;
  const w = Math.max(300, Math.round(width));
  const narrow = w < 560;
  const left = narrow ? 12 : 200;
  const right = 24;
  const rows: { label: string; ratio: typeof r.C_over_B; lead: boolean }[] = [
    { label: "Control over IntentMCTS", ratio: r.C_over_B, lead: true },
    { label: "IntentMCTS over No-Intent", ratio: r.B_over_A, lead: false },
    { label: "Control over No-Intent", ratio: r.C_over_A, lead: false },
  ];
  const rowH = narrow ? 72 : 48;
  const top = 40;
  const h = top + rows.length * rowH + 36;
  const lo = 0.7;
  const hi = 1.16;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (w - left - right);
  const svg = svgEl("svg", { viewBox: `0 0 ${w} ${h}`, width: w, height: h, role: "img", "aria-labelledby": "ruler-title ruler-desc", class: "chart ruler-svg" });
  svg.append(svgEl("title", { id: "ruler-title" }, "Decision ruler"));
  svg.append(svgEl("desc", { id: "ruler-desc" }, `Ratio intervals against the tie margin ${r.margin_text[0]} to ${r.margin_text[1]}. Control over IntentMCTS ${r.C_over_B.text.ratio}, 95 percent interval ${r.C_over_B.text.ci95[0]} to ${r.C_over_B.text.ci95[1]}. IntentMCTS over No-Intent ${r.B_over_A.text.ratio}. Control over No-Intent ${r.C_over_A.text.ratio}.`));
  const [m0, m1] = r.margin;
  svg.append(svgEl("rect", { x: x(m0), y: top - 16, width: x(m1) - x(m0), height: rows.length * rowH + 8, class: "margin-band" }));
  svg.append(svgEl("line", { x1: x(m0), x2: x(m0), y1: top - 16, y2: top + rows.length * rowH - 8, class: "margin-edge" }));
  svg.append(svgEl("line", { x1: x(m1), x2: x(m1), y1: top - 16, y2: top + rows.length * rowH - 8, class: "margin-edge" }));
  svg.append(svgEl("text", { x: x(m0) + 6, y: top - 22, class: "t-muted", "font-size": FONT }, `Tie margin ${r.margin_text[0]} to ${r.margin_text[1]}`));
  svg.append(svgEl("line", { x1: x(1), x2: x(1), y1: top - 16, y2: top + rows.length * rowH - 8, class: "equal-line" }));
  rows.forEach((row, k) => {
    const y = top + k * rowH + (narrow ? 46 : 14);
    const cls = row.lead ? "lead" : "quiet";
    // On a narrow ruler the label sits above its row and crosses the reference lines, so it gets a halo in the card colour.
    if (narrow) svg.append(svgEl("text", { x: left, y: y - 32, class: "t-body t-halo", "font-size": FONT }, row.label));
    else svg.append(svgEl("text", { x: left - 12, y: y + 4, "text-anchor": "end", class: "t-body", "font-size": FONT }, row.label));
    const [a, b] = row.ratio.ci95;
    svg.append(svgEl("line", { x1: x(a), x2: x(b), y1: y, y2: y, class: `ci95 ${cls}` }));
    svg.append(svgEl("line", { x1: x(a), x2: x(a), y1: y - 6, y2: y + 6, class: `cap ${cls}` }));
    svg.append(svgEl("line", { x1: x(b), x2: x(b), y1: y - 6, y2: y + 6, class: `cap ${cls}` }));
    if (row.ratio.ci90) svg.append(svgEl("line", { x1: x(row.ratio.ci90[0]), x2: x(row.ratio.ci90[1]), y1: y, y2: y, class: `ci90 ${cls}` }));
    svg.append(svgEl("circle", { cx: x(row.ratio.ratio), cy: y, r: row.lead ? 6 : 4.5, class: `point ${cls}` }));
    if (row.lead || !narrow) {
      svg.append(svgEl("text", { x: x(row.ratio.ratio), y: y - 12, "text-anchor": "middle", class: row.lead ? "t-lead" : "t-muted", "font-size": FONT }, row.ratio.text.ratio));
    }
    if (row.lead) {
      // Interval ends sit beside the caps, clear of the equal-steps line and of the next row's value.
      svg.append(svgEl("text", { x: x(a) - 8, y: y + 4.5, "text-anchor": "end", class: "t-muted", "font-size": FONT }, row.ratio.text.ci95[0]));
      svg.append(svgEl("text", { x: x(b) + 8, y: y + 4.5, class: "t-muted", "font-size": FONT }, row.ratio.text.ci95[1]));
    }
  });
  const axisY = top + rows.length * rowH - 8;
  svg.append(svgEl("text", { x: x(1), y: axisY + 18, "text-anchor": "middle", class: "t-muted", "font-size": FONT }, "Equal steps, 1.00"));
  return svg;
}

export interface StripLayout { order: number[]; x: number[]; y: number[]; width: number; height: number; r: number; base: number; edgeRow: boolean }

function logRatio(p: Pair): number {
  return Math.log2(p.arms.self_plan.steps / p.arms.discounted.steps);
}

// Dots are stacked in sealed play order inside each column, so playback fills columns from the bottom without moving earlier dots.
export function layoutStrip(data: StudyData, width: number): StripLayout {
  const w = Math.max(300, Math.round(width));
  const r = w < 560 ? 2.4 : 3;
  const d = 2 * r + 0.6;
  const margin = 16;
  const span = 3;
  const cols = new Map<number, number>();
  const xs: number[] = [];
  const level: number[] = [];
  for (const p of data.pairs) {
    const v = Math.max(-span, Math.min(span, logRatio(p)));
    const px = margin + ((v + span) / (2 * span)) * (w - 2 * margin);
    const col = Math.round(px / d);
    const n = cols.get(col) ?? 0;
    cols.set(col, n + 1);
    xs.push(col * d);
    level.push(n);
  }
  // The plot keeps one height for every width, so the page does not move when the strip is drawn.
  const plot = 150;
  const dy = Math.min(d, (plot - 2 * r) / Math.max(...cols.values()));
  const base = 12 + plot;
  // Between 560 and 1000 px the end labels would run into "a quarter" and "four times", so they take a row of their own.
  const edgeRow = w >= 560 && w < 1000;
  return { order: data.pairs.map((p) => p.i), x: xs, y: level.map((n) => base - n * dy - r), width: w, height: base + (edgeRow ? 62 : 44), r, base, edgeRow };
}

export function drawStrip(data: StudyData, lay: StripLayout): SVGSVGElement {
  const svg = svgEl("svg", { viewBox: `0 0 ${lay.width} ${lay.height}`, width: lay.width, height: lay.height, role: "img", "aria-labelledby": "strip-title", class: "chart strip-svg" });
  svg.append(svgEl("title", { id: "strip-title" }, "Pair strip: one mark per pair, left of centre where the control took fewer steps than IntentMCTS, right where it took more."));
  const margin = 16;
  const span = 3;
  const xOf = (v: number) => margin + ((v + span) / (2 * span)) * (lay.width - 2 * margin);
  const base = lay.base + 2;
  const edgeY = lay.edgeRow ? base + 38 : base + 20;
  const sideY = lay.edgeRow ? base + 56 : base + 38;
  svg.append(svgEl("line", { x1: margin, x2: lay.width - margin, y1: base, y2: base, class: "axis" }));
  svg.append(svgEl("line", { x1: xOf(0), x2: xOf(0), y1: 4, y2: base + 6, class: "equal-line" }));
  const ticks: [number, string][] = [[-2, "a quarter"], [-1, "half"], [1, "twice"], [2, "four times"]];
  for (const [v, label] of ticks) {
    svg.append(svgEl("line", { x1: xOf(v), x2: xOf(v), y1: base, y2: base + 5, class: "axis" }));
    if (lay.width >= 560) svg.append(svgEl("text", { x: xOf(v), y: base + 20, "text-anchor": "middle", class: "t-muted", "font-size": FONT }, label));
  }
  svg.append(svgEl("text", { x: margin, y: sideY, class: "t-body", "font-size": FONT }, "Control fewer steps"));
  if (lay.width >= 560) {
    svg.append(svgEl("text", { x: margin, y: edgeY, class: "t-muted", "font-size": FONT }, "an eighth or less"));
    svg.append(svgEl("text", { x: lay.width - margin, y: edgeY, "text-anchor": "end", class: "t-muted", "font-size": FONT }, "eight times or more"));
  }
  svg.append(svgEl("text", { x: xOf(0), y: base + 20, "text-anchor": "middle", class: "t-muted", "font-size": FONT }, "Equal"));
  svg.append(svgEl("text", { x: lay.width - margin, y: sideY, "text-anchor": "end", class: "t-body", "font-size": FONT }, "Control more steps"));
  const g = svgEl("g", { class: "dots" });
  data.pairs.forEach((p, k) => {
    const c = p.arms.self_plan.steps;
    const b = p.arms.discounted.steps;
    const cls = c < b ? "dot fewer" : c > b ? "dot more" : "dot same";
    g.append(svgEl("circle", { cx: lay.x[k].toFixed(1), cy: lay.y[k].toFixed(1), r: lay.r, class: cls, "data-k": k, "data-pair": p.i }));
  });
  svg.append(g);
  return svg;
}
