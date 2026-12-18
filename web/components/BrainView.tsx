"use client";

// Ember's fly brain, live from the running model (/api/mind/neurons):
// each band is a layer, each dot a neuron of its feed-forward part.
// The innate fly core is amber; what grew later (V2, V3...) is magenta.
// Brightness is how hard a neuron fires right now; hollow dots were pruned.

import { useEffect, useRef, useState } from "react";

type Layer = { born_in: number; born: number[]; pruned: boolean[]; fire: number[] };
type Landed = { text: string; neurons: [number, number][] };
type Neurons = {
  available: boolean;
  version?: number;
  layers?: Layer[];
  events?: { version: number; crowding: number; pruned: number; grew: { how: string; neurons: number } | null; tended?: number[] }[];
  landed?: Landed[];
  tended?: number[];
  thinking?: boolean;
};

const CORE = [255, 196, 90];   // the fly brain it was born with
const GROWN = [255, 70, 200];  // everything that grew after birth

export default function BrainView({ compact = false }: { compact?: boolean }) {
  const [data, setData] = useState<Neurons | null>(null);
  const [pick, setPick] = useState<number | null>(null);
  const canvas = useRef<HTMLCanvasElement | null>(null);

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
    const id = setInterval(poll, 300);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  useEffect(() => {
    const c = canvas.current;
    if (!c || !data?.available || !data.layers) return;
    const ctx = c.getContext("2d");
    if (!ctx) return;
    const W = c.width, H = c.height;
    ctx.clearRect(0, 0, W, H);
    const layers = data.layers;
    const band = H / layers.length;
    const rows = Math.max(2, Math.floor(band / 7));
    const lit = new Set((pick != null ? data.landed?.[pick]?.neurons ?? [] : []).map(([l, i]) => `${l}:${i}`));
    const order = new Map((data.tended ?? []).map((li, k) => [li, k + 1]));
    // output at the top, input at the bottom, like a stack of layers
    layers.forEach((layer, li) => {
      const y0 = H - (li + 1) * band;
      const n = layer.born.length;
      const cols = Math.ceil(n / rows);
      const cw = (W - 40) / cols;
      const ch = (band - 8) / rows;
      const r = Math.max(0.8, Math.min(cw, ch) * 0.38);
      const grownLayer = layer.born_in > 1;
      if (grownLayer) {
        ctx.fillStyle = "rgba(255,70,200,0.06)";
        ctx.fillRect(36, y0 + 2, W - 38, band - 4);
      }
      ctx.fillStyle = grownLayer ? "rgba(255,120,220,0.85)" : "rgba(220,228,255,0.55)";
      ctx.font = "11px system-ui";
      ctx.fillText(`${li + 1}${order.has(li) ? `·${order.get(li)}` : ""}`, 4, y0 + band / 2 + 4);
      for (let i = 0; i < n; i++) {
        const x = 40 + Math.floor(i / rows) * cw + cw / 2;
        const y = y0 + 4 + (i % rows) * ch + ch / 2;
        const f = layer.fire[i] ?? 0;
        const col = layer.born[i] > 1 ? GROWN : CORE;
        ctx.beginPath();
        ctx.arc(x, y, lit.has(`${li}:${i}`) ? r * 2 : r, 0, Math.PI * 2);
        if (layer.pruned[i]) {
          ctx.strokeStyle = "rgba(140,150,180,0.35)";
          ctx.stroke();
          continue;
        }
        const a = data.thinking ? 0.12 + 0.88 * f : 0.12 + 0.35 * f;
        ctx.fillStyle = lit.has(`${li}:${i}`) ? "rgba(255,255,255,0.95)" : `rgba(${col[0]},${col[1]},${col[2]},${a})`;
        ctx.fill();
      }
    });
  }, [data, pick]);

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
        <span className="key core">sinek çekirdeği</span>
        <span className="key grown">sonradan büyüyen ({grown}/{total})</span>
        <span className="small">{data.thinking ? "düşünüyor: yanan nöronlar canlı" : "şu an düşünmüyor"}</span>
      </div>
      <canvas ref={canvas} width={compact ? 360 : 900} height={compact ? 180 : 420} />
      {!compact && (
        <div className="brain-side small">
          {last && (
            <p>
              Son gece: doluluk {last.crowding}, budanan {last.pruned}
              {last.grew ? `, büyüdü (${last.grew.how === "deeper" ? "yeni katman" : last.grew.how === "wider" ? "genişledi" : "yeniden doğdu"}, ${last.grew.neurons} nöron)` : ""}
              {last.tended?.length ? `. Temizlik sırası: ${last.tended.map((l) => l + 1).join(" → ")}` : ""}
            </p>
          )}
          {data.landed?.length ? (
            <>
              <p>Dün gece öğrendikleri nereye yerleşti (tıkla):</p>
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
