// The shape of a fruit fly's brain seen from the front, and where Ember's
// neurons are drawn in it.
//
// This is a picture, not anatomy: Ember's brain is a small transformer, and its
// layers are laid out over the fly's brain regions in the order a signal passes
// through them, from the senses (optic and antennal lobes) through learning
// (mushroom bodies) to action (the zone under the gullet). Only the neurons Ember
// was born with sit in the fly brain; everything it grew later is drawn beside it.

export type Ell = { x: number; y: number; rx: number; ry: number; rot?: number };
export type Region = {
  key: string;
  name: string;
  parts: Ell[];              // right half (x >= 0), or centred shapes
  mirror: boolean;           // also drawn on the left
  label: { x: number; y: number; to: { x: number; y: number } };
};

// the drawing's own size; the brain's centre; how much the brain is enlarged
export const W = 900;
export const H = 460;
const CX = 335;
const CY = 222;
const S = 1.1;

// from the senses to action
export const REGIONS: Region[] = [
  { key: "optic", name: "göz lobu", mirror: true,
    parts: [{ x: 226, y: -4, rx: 68, ry: 128 }, { x: 143, y: 0, rx: 24, ry: 84 }],
    label: { x: -238, y: -172, to: { x: -232, y: -134 } } },
  { key: "antennal", name: "koku lobu", mirror: true,
    parts: [{ x: 33, y: 64, rx: 27, ry: 26 }],
    label: { x: -128, y: 166, to: { x: -52, y: 82 } } },
  { key: "horn", name: "yan boynuz", mirror: true,
    parts: [{ x: 98, y: -42, rx: 19, ry: 34 }],
    label: { x: -128, y: -172, to: { x: -100, y: -78 } } },
  { key: "mushroom", name: "mantar cisim", mirror: true,
    parts: [{ x: 72, y: -94, rx: 30, ry: 21 }, { x: 49, y: -42, rx: 11, ry: 50, rot: -0.12 }, { x: 27, y: 20, rx: 29, ry: 10 }],
    label: { x: 128, y: -172, to: { x: 80, y: -116 } } },
  { key: "central", name: "merkezi kompleks", mirror: false,
    parts: [{ x: 0, y: -64, rx: 30, ry: 6 }, { x: 0, y: -38, rx: 30, ry: 14 }, { x: 0, y: -9, rx: 12, ry: 12 }],
    label: { x: 0, y: -172, to: { x: 0, y: -72 } } },
  { key: "gullet", name: "ağız altı bölge", mirror: false,
    parts: [{ x: 0, y: 120, rx: 58, ry: 30 }],
    label: { x: 128, y: 166, to: { x: 46, y: 136 } } },
];

// the outline behind the regions: the central brain and the two optic lobes
export const OUTLINE: Ell[] = [
  { x: 0, y: -14, rx: 132, ry: 122 },
  { x: 0, y: 116, rx: 72, ry: 42 },
  { x: 222, y: -4, rx: 80, ry: 138 },
  { x: -222, y: -4, rx: 80, ry: 138 },
];

export const toCanvas = (x: number, y: number) => ({ x: CX + x * S, y: CY + y * S });
export const scaled = (e: Ell): Ell => ({ x: CX + e.x * S, y: CY + e.y * S, rx: e.rx * S, ry: e.ry * S, rot: e.rot });

export function shapes(r: Region): Ell[] {
  const out = r.parts.map(scaled);
  if (r.mirror) out.push(...r.parts.map((e) => scaled({ ...e, x: -e.x, rot: e.rot ? -e.rot : undefined })));
  return out;
}

function inside(parts: Ell[], x: number, y: number) {
  for (const e of parts) {
    let dx = x - e.x, dy = y - e.y;
    if (e.rot) {
      const c = Math.cos(-e.rot), s = Math.sin(-e.rot);
      [dx, dy] = [dx * c - dy * s, dx * s + dy * c];
    }
    if ((dx * dx) / (e.rx * e.rx) + (dy * dy) / (e.ry * e.ry) <= 1) return true;
  }
  return false;
}

const area = (parts: Ell[]) => parts.reduce((a, e) => a + Math.PI * e.rx * e.ry, 0);

type Packed = { pts: [number, number][]; gap: number };

// n points inside a shape, on a honeycomb grid that is the same on both sides of the brain
function pack(parts: Ell[], n: number): Packed {
  if (n <= 0) return { pts: [], gap: 0 };
  const x0 = Math.min(...parts.map((e) => e.x - Math.max(e.rx, e.ry)));
  const x1 = Math.max(...parts.map((e) => e.x + Math.max(e.rx, e.ry)));
  const y0 = Math.min(...parts.map((e) => e.y - Math.max(e.rx, e.ry)));
  const y1 = Math.max(...parts.map((e) => e.y + Math.max(e.rx, e.ry)));
  let gap = Math.sqrt(area(parts) / n) * 1.12;
  let pts: [number, number][] = [];
  for (let tries = 0; tries < 200; tries++) {
    pts = [];
    const dy = gap * 0.866;
    for (let j = 0, y = y0; y <= y1; j++, y = y0 + j * dy) {
      const off = j % 2 ? 0.5 : 0;
      const i0 = Math.floor((x0 - CX) / gap) - 1, i1 = Math.ceil((x1 - CX) / gap) + 1;
      for (let i = i0; i <= i1; i++) {
        const x = CX + (i + off) * gap;
        if (inside(parts, x, y)) pts.push([x, y]);
      }
    }
    if (pts.length >= n) break;
    gap *= 0.97;
  }
  // too many: drop evenly
  if (pts.length > n) pts = Array.from({ length: n }, (_, k) => pts[Math.floor((k * pts.length) / n)]);
  return { pts, gap };
}

// which regions each born layer is drawn in. Four layers get a hand-made split;
// any other count is spread evenly along the regions.
function regionsOf(layer: number, depth: number): number[] {
  const R = REGIONS.length;
  if (depth === 4) return [[0], [1, 2], [3], [4, 5]][layer];
  if (depth >= R) return [Math.min(R - 1, Math.floor((layer * R) / depth))];
  return REGIONS.map((_, r) => r).filter((r) => Math.floor((r * depth) / R) === layer);
}

export type Dot = { x: number; y: number; r: number };
export type Band = { layer: number; grownLayer: boolean; x: number; y: number; w: number; h: number; count: number };
export type Layout = {
  dots: (Dot | null)[][];          // per layer, per neuron
  regionLayers: number[][];        // per region: the layers drawn in it
  bands: Band[];                   // the grown part, one band per layer that grew
  panel: { x: number; y: number; w: number; h: number };
  grown: number;
};

export const PANEL = { x: 712, y: 62, w: 176, h: 346 };

/** Where every neuron is drawn. ``widths[l]`` is layer l's neuron count, ``bornIn[l]`` the
 *  version the layer was born in, ``birthWidth`` how many neurons a layer had at birth. */
export function layout(widths: number[], bornIn: number[], birthWidth: number): Layout {
  const core = widths.map((_, l) => l).filter((l) => bornIn[l] <= 1);
  const dots: (Dot | null)[][] = widths.map((n) => new Array<Dot | null>(n).fill(null));
  const regionLayers: number[][] = REGIONS.map(() => []);
  const want: { layer: number; n: number }[][] = REGIONS.map(() => []);

  core.forEach((l, c) => {
    const regs = regionsOf(c, core.length);
    const n = Math.min(widths[l], birthWidth);
    // a layer drawn in several regions fills them equally densely
    const room = regs.map((r) => area(shapes(REGIONS[r])));
    const total = room.reduce((a, b) => a + b, 0);
    let left = n;
    regs.forEach((r, k) => {
      const take = k === regs.length - 1 ? left : Math.round((n * room[k]) / total);
      left -= take;
      regionLayers[r].push(l);
      want[r].push({ layer: l, n: take });
    });
  });

  const next = widths.map(() => 0);
  REGIONS.forEach((reg, r) => {
    const n = want[r].reduce((a, w) => a + w.n, 0);
    const { pts, gap } = pack(shapes(reg), n);
    const rad = Math.max(0.55, Math.min(2.3, gap * 0.36));
    let k = 0;
    for (const w of want[r])
      for (let i = 0; i < w.n && k < pts.length; i++, k++)
        dots[w.layer][next[w.layer]++] = { x: pts[k][0], y: pts[k][1], r: rad };
  });

  // everything that grew after birth: a band per layer, stacked beside the brain
  const extra = widths
    .map((n, l) => ({ layer: l, grownLayer: bornIn[l] > 1, count: bornIn[l] > 1 ? n : Math.max(0, n - birthWidth) }))
    .filter((b) => b.count > 0);
  const grown = extra.reduce((a, b) => a + b.count, 0);
  const bands: Band[] = [];
  if (grown) {
    const gapY = 8;
    const free = PANEL.h - 28 - gapY * (extra.length - 1);
    let y = PANEL.y + 22;
    for (const b of extra) {
      const h = Math.max(10, (free * b.count) / grown);
      bands.push({ ...b, x: PANEL.x + 26, y, w: PANEL.w - 36, h });
      y += h + gapY;
    }
    const scale = Math.min(1, (PANEL.h - 28) / (y - gapY - PANEL.y - 22));
    let yy = PANEL.y + 22;
    for (const b of bands) {
      b.h *= scale;
      b.y = yy;
      yy += b.h + gapY * scale;
      const cols = Math.max(1, Math.ceil(Math.sqrt((b.count * b.w) / b.h)));
      const rows = Math.ceil(b.count / cols);
      const cw = b.w / cols, ch = b.h / rows;
      const rad = Math.max(0.55, Math.min(2.3, Math.min(cw, ch) * 0.38));
      const first = b.grownLayer ? 0 : birthWidth;
      for (let i = 0; i < b.count; i++)
        dots[b.layer][first + i] = { x: b.x + (i % cols) * cw + cw / 2, y: b.y + Math.floor(i / cols) * ch + ch / 2, r: rad };
    }
  }
  return { dots, regionLayers, bands, panel: PANEL, grown };
}
