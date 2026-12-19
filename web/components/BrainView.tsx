"use client";

// Ember's fly brain, live from the running model (/api/mind/neurons).
//
// The neurons Ember was born with are drawn as a fruit fly's brain seen from the
// front: every dot is one neuron of a layer's feed-forward part, and the layers
// are laid over the fly's brain regions from the senses to action (a picture,
// not anatomy; see lib/flyBrain.ts). What grew after birth (V2, V3...) is drawn
// beside it, a band per layer. Amber is innate, magenta grew later; brightness
// is how hard a neuron fires right now; hollow dots were pruned.

import { useEffect, useMemo, useRef, useState } from "react";
import { H, OUTLINE, PANEL, REGIONS, W, layout, scaled, shapes, toCanvas, type Ell } from "@/lib/flyBrain";
import { usePanZoom } from "@/lib/usePanZoom";

type Layer = { born_in: number; born: number[]; pruned: boolean[]; fire: number[] };
type Landed = { text: string; neurons: [number, number][] };
type Neurons = {
  available: boolean;
  version?: number;
  birth_width?: number | null;
  layers?: Layer[];
  events?: { version: number; crowding: number; pruned: number; grew: { how: string; neurons: number } | null; tended?: number[] }[];
  landed?: Landed[];
  tended?: number[];
  thinking?: boolean;
};

const CORE = [255, 196, 90];   // the fly brain it was born with
const GROWN = [255, 70, 200];  // everything that grew after birth
// the small view on the left shows only the brain, without the labels around it
const CROP = { x: 0, y: 62, w: 680, h: 348 };

function ellipse(ctx: CanvasRenderingContext2D, e: Ell) {
  ctx.beginPath();
  ctx.ellipse(e.x, e.y, e.rx, e.ry, e.rot ?? 0, 0, Math.PI * 2);
}

function layerText(ls: number[]) {
  if (!ls.length) return "";
  const a = ls[0] + 1, b = ls[ls.length - 1] + 1;
  return a === b ? `${a}. katman` : `${a}.–${b}. katman`;
}

export default function BrainView({ compact = false }: { compact?: boolean }) {
  const [data, setData] = useState<Neurons | null>(null);
  const [pick, setPick] = useState<number | null>(null);
  const canvas = useRef<HTMLCanvasElement | null>(null);
  const pz = usePanZoom(W, H);

  useEffect(() => {
    let alive = true;
    const poll = async () => {
      try {
        const r = await fetch("/api/mind/neurons", { cache: "no-store" });
        const d = (await r.json()) as Neurons;
        if (alive) setData(d);
      } catch {
        /* next tick */
      }
    };
    poll();
    // the small view is a picture on the side: it does not need every spark
    const id = setInterval(poll, compact ? 1500 : 300);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, [compact]);

  // the places only change when the brain's shape does (a night of growth), not on every poll
  const layers = data?.available ? data.layers : undefined;
  const shape = layers ? layers.map((l) => `${l.born.length}:${l.born_in}`).join(",") + `|${data?.birth_width ?? ""}` : "";
  const plan = useMemo(() => {
    if (!layers) return null;
    const widths = layers.map((l) => l.born.length);
    const core = layers.filter((l) => l.born_in <= 1).map((l) => l.born.length);
    const birth = data?.birth_width ?? (core.length ? Math.min(...core) : 0);
    return layout(widths, layers.map((l) => l.born_in), birth);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [shape]);

  const showExtra = !compact || (plan?.grown ?? 0) > 0;
  const vw = compact ? (showExtra ? W : CROP.w) : W;
  const vh = compact ? CROP.h : H;
  const view = pz.view;

  useEffect(() => {
    const c = canvas.current;
    if (!c || !layers || !plan) return;
    const ctx = c.getContext("2d");
    if (!ctx) return;
    const dpr = Math.min(3, (window.devicePixelRatio || 1) * (compact ? 1 : 1.5));
    if (c.width !== Math.round(vw * dpr) || c.height !== Math.round(vh * dpr)) {
      c.width = Math.round(vw * dpr);
      c.height = Math.round(vh * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, vw, vh);
    if (compact) ctx.translate(-CROP.x, -CROP.y);
    else {
      ctx.translate(W / 2 + view.x, H / 2 + view.y);
      ctx.scale(view.k, view.k);
      ctx.translate(-W / 2, -H / 2);
    }

    // the brain's outline, then each region's own shape
    ctx.fillStyle = "rgba(120,140,220,0.06)";
    ctx.strokeStyle = "rgba(150,170,240,0.22)";
    ctx.lineWidth = 1;
    for (const e of OUTLINE.map(scaled)) {
      ellipse(ctx, e);
      ctx.fill();
      ctx.stroke();
    }
    ctx.fillStyle = "rgba(2,2,8,0.45)";
    ctx.strokeStyle = "rgba(255,210,130,0.16)";
    for (const reg of REGIONS)
      for (const e of shapes(reg)) {
        ellipse(ctx, e);
        ctx.fill();
        ctx.stroke();
      }

    // what grew later, beside the brain
    if (showExtra) {
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = "rgba(255,120,220,0.35)";
      ctx.beginPath();
      ctx.roundRect(PANEL.x, PANEL.y, PANEL.w, PANEL.h, 12);
      ctx.stroke();
      ctx.setLineDash([]);
      ctx.font = "11px system-ui";
      ctx.textAlign = "center";
      ctx.fillStyle = "rgba(255,150,225,0.9)";
      ctx.fillText("sonradan büyüyen", PANEL.x + PANEL.w / 2, PANEL.y - 8);
      if (!plan.grown) {
        ctx.fillStyle = "rgba(190,200,235,0.55)";
        ["henüz büyümedi", "", "beyni dolduğunda", "yeni nöronlar", "burada belirir"].forEach((t, i) =>
          ctx.fillText(t, PANEL.x + PANEL.w / 2, PANEL.y + PANEL.h / 2 - 28 + i * 15));
      }
      ctx.textAlign = "right";
      for (const b of plan.bands) {
        ctx.fillStyle = "rgba(255,70,200,0.07)";
        ctx.fillRect(b.x - 2, b.y - 2, b.w + 4, b.h + 4);
        ctx.fillStyle = "rgba(255,150,225,0.85)";
        ctx.fillText(b.grownLayer ? `${b.layer + 1}*` : `${b.layer + 1}`, b.x - 7, b.y + b.h / 2 + 4);
      }
    }

    // the neurons
    const lit = new Set((pick != null ? data?.landed?.[pick]?.neurons ?? [] : []).map(([l, i]) => `${l}:${i}`));
    const thinking = !!data?.thinking;
    layers.forEach((layer, li) => {
      const dots = plan.dots[li];
      for (let i = 0; i < layer.born.length; i++) {
        const d = dots?.[i];
        if (!d) continue;
        const on = lit.has(`${li}:${i}`);
        ctx.beginPath();
        ctx.arc(d.x, d.y, on ? d.r * 2.2 : d.r, 0, Math.PI * 2);
        if (layer.pruned[i]) {
          ctx.lineWidth = 0.5;
          ctx.strokeStyle = "rgba(140,150,180,0.4)";
          ctx.stroke();
          continue;
        }
        const f = layer.fire[i] ?? 0;
        const col = layer.born[i] > 1 ? GROWN : CORE;
        const a = thinking ? 0.14 + 0.86 * f : 0.16 + 0.34 * f;
        ctx.fillStyle = on ? "rgba(255,255,255,0.97)" : `rgba(${col[0]},${col[1]},${col[2]},${a})`;
        ctx.fill();
      }
    });

    // the regions' names, with the layer drawn in each
    if (!compact) {
      ctx.font = "11px system-ui";
      ctx.textAlign = "center";
      ctx.lineWidth = 0.6;
      REGIONS.forEach((reg, r) => {
        const at = toCanvas(reg.label.x, reg.label.y), to = toCanvas(reg.label.to.x, reg.label.to.y);
        const up = at.y < to.y;
        ctx.strokeStyle = "rgba(200,210,245,0.35)";
        ctx.beginPath();
        ctx.moveTo(at.x, at.y + (up ? 19 : -13));
        ctx.lineTo(to.x, to.y);
        ctx.stroke();
        ctx.fillStyle = "rgba(225,232,255,0.9)";
        ctx.fillText(reg.name, at.x, at.y);
        ctx.fillStyle = "rgba(255,210,130,0.75)";
        ctx.fillText(layerText(plan.regionLayers[r]), at.x, at.y + 13);
      });
    }
  }, [data, layers, plan, pick, compact, showExtra, vw, vh, view]);

  if (!data) return <p className="small">Beyni okunuyor…</p>;
  if (!data.available)
    return <p className="small">Beyin görünümü yalnızca büyüyebilen yeni doğmuş beyinde var (sinek çekirdeği).</p>;
  const grown = (data.layers ?? []).reduce((s, l) => s + l.born.filter((b) => b > 1).length, 0);
  const total = (data.layers ?? []).reduce((s, l) => s + l.born.length, 0);
  const last = data.events?.[data.events.length - 1];

  return (
    <div className={compact ? "brain compact" : "brain"}>
      <div className="brain-head">
        <strong>V{data.version}</strong>
        <span className="key core">doğuştan (sinek beyni)</span>
        <span className="key grown">sonradan büyüyen ({grown}/{total})</span>
        {!compact && <span className="key pruned">budanmış</span>}
        <span className="small">{data.thinking ? "düşünüyor: yanan nöronlar canlı" : "şu an düşünmüyor"}</span>
      </div>
      <div className="zoomable">
        <canvas ref={(c) => { canvas.current = c; if (!compact) pz.ref(c); }} style={{ aspectRatio: `${vw} / ${vh}` }} />
        {!compact && (
          <div className="zoom">
            <button onClick={() => pz.zoomAt(1.5)} aria-label="Yakınlaştır">+</button>
            <button onClick={() => pz.zoomAt(1 / 1.5)} aria-label="Uzaklaştır" disabled={view.k <= 1}>−</button>
            <button onClick={pz.reset} disabled={view.k === 1 && !view.x && !view.y}>Sığdır</button>
          </div>
        )}
      </div>
      {!compact && (
        <div className="brain-side small">
          <p>
            Her nokta Ember'in bir nöronu. Doğarken sahip oldukları bir meyve sineğinin beyni gibi çizildi (önden
            görünüş): katmanlar, sinyalin geçtiği sırayla duyulardan (göz ve koku lobları) öğrenmeye (mantar cisim)
            ve davranışa (ağız altı bölge) dizildi. Bu bir benzetme, gerçek anatomi değil. Uykuda büyüdükçe eklenen
            nöronlar sağdaki alanda, katman katman belirir (* işaretli olanlar tümüyle yeni katmanlar).
            Tekerlekle ya da iki parmakla yakınlaştır, sürükleyerek gez.
          </p>
          {last && (
            <p>
              Son gece: doluluk {last.crowding}, budanan {last.pruned}
              {last.grew ? `, büyüdü (${last.grew.how === "deeper" ? "yeni katman" : last.grew.how === "wider" ? "genişledi" : "yeniden doğdu"}, ${last.grew.neurons} nöron)` : ""}
              {last.tended?.length ? `. Temizlik sırası (katman): ${last.tended.map((l) => l + 1).join(" → ")}` : ""}
            </p>
          )}
          {data.landed?.length ? (
            <>
              <p>Dün gece öğrendikleri nereye yerleşti (tıkla, beyaz yanan nöronlar):</p>
              <ul>
                {data.landed.map((l, k) => (
                  <li key={k}>
                    <button className={pick === k ? "link on" : "link"} onClick={() => setPick(pick === k ? null : k)}>
                      {l.text}
                    </button>
                  </li>
                ))}
              </ul>
            </>
          ) : (
            <p>Bir gece uyuyup öğrendiğinde, her yeni bilginin büyüyen kısımda nereye yerleştiği burada görünür.</p>
          )}
        </div>
      )}
    </div>
  );
}
