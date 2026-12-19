"use client";

// One measure over time: a line, or bars for totals per day. One series, one axis. The
// crosshair (or a bar) shows the value under the pointer or the keyboard; the table under
// the chart holds every value.

import { useEffect, useRef, useState } from "react";

export interface Point { t: number; value: number; label: string }

const H = 170, PAD = { top: 18, right: 14, bottom: 24, left: 52 };

/** A round number at or above the largest value, so the axis has clean steps. */
function ceiling(x: number): number {
  if (x <= 0) return 1;
  const p = 10 ** Math.floor(Math.log10(x));
  return [1, 2, 4, 5, 10].map((m) => m * p).find((m) => m >= x * 0.999) ?? 10 * p;
}

export default function TimeChart({ title, note, points, format, kind = "line", max, empty }: {
  title: string; note?: string; points: Point[]; format: (v: number) => string;
  kind?: "line" | "bars"; max?: number; empty: string;
}) {
  const box = useRef<HTMLDivElement>(null);
  const [width, setWidth] = useState(480);
  const [at, setAt] = useState<number | null>(null);

  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const ro = new ResizeObserver(() => setWidth(Math.max(240, el.clientWidth)));
    ro.observe(el);
    return () => ro.disconnect();
  }, []);

  const w = width - PAD.left - PAD.right, h = H - PAD.top - PAD.bottom;
  const top = max ?? ceiling(Math.max(0, ...points.map((p) => p.value)));
  const first = points[0]?.t ?? 0, span = (points[points.length - 1]?.t ?? 0) - first;
  const band = points.length ? w / points.length : w;
  const x = (i: number) => PAD.left + (kind === "bars" ? band * (i + 0.5)
    : span > 0 ? ((points[i].t - first) / span) * w : w / 2);
  const y = (v: number) => PAD.top + h - (Math.min(v, top) / top) * h;
  const last = points.length - 1;
  const shown = at != null && at <= last ? at : null;

  const nearest = (clientX: number) => {
    const px = clientX - (box.current?.getBoundingClientRect().left ?? 0);
    let best = 0;
    points.forEach((_, i) => { if (Math.abs(x(i) - px) < Math.abs(x(best) - px)) best = i; });
    setAt(best);
  };
  const thick = Math.min(24, Math.max(2, band - 2));

  return (
    <figure className="chart">
      <figcaption>
        <strong>{title}</strong>
        {note && <span>{note}</span>}
      </figcaption>
      <div ref={box} className="plot">
        {!points.length ? <p className="empty">{empty}</p> : (
          <svg width={width} height={H} role="img" tabIndex={0}
            aria-label={`${title}. Son değer ${format(points[last].value)}, ${points[last].label}. Ok tuşlarıyla gez.`}
            onPointerMove={(e) => nearest(e.clientX)} onPointerLeave={() => setAt(null)} onBlur={() => setAt(null)}
            onFocus={() => setAt(last)}
            onKeyDown={(e) => {
              const step = e.key === "ArrowLeft" ? -1 : e.key === "ArrowRight" ? 1 : 0;
              if (!step) return;
              e.preventDefault();
              setAt(Math.max(0, Math.min(last, (shown ?? last) + step)));
            }}>
            {[0, 0.5, 1].map((f) => (
              <g key={f}>
                <line x1={PAD.left} x2={width - PAD.right} y1={y(top * f)} y2={y(top * f)}
                  className={f ? "grid" : "axis"} />
                <text x={PAD.left - 8} y={y(top * f) + 4} textAnchor="end">{format(top * f)}</text>
              </g>
            ))}
            {kind === "bars" ? points.map((p, i) => {
              const tall = y(0) - y(p.value), r = Math.min(4, thick / 2, tall);
              const l = x(i) - thick / 2, t = y(p.value);
              return p.value > 0 && (
                <path key={p.t} className={shown === i ? "mark on" : "mark"}
                  d={`M${l},${y(0)}V${t + r}Q${l},${t} ${l + r},${t}H${l + thick - r}Q${l + thick},${t} ${l + thick},${t + r}V${y(0)}Z`} />
              );
            }) : (
              <>
                {shown != null && <line x1={x(shown)} x2={x(shown)} y1={PAD.top} y2={y(0)} className="cross" />}
                <polyline className="line" points={points.map((p, i) => `${x(i)},${y(p.value)}`).join(" ")} />
                <circle className="dot-end" cx={x(shown ?? last)} cy={y(points[shown ?? last].value)} r={4.5} />
              </>
            )}
            {shown == null && (
              <text className="value" x={Math.min(x(last), width - PAD.right)} y={Math.max(12, y(points[last].value) - 10)}
                textAnchor={x(last) > width * 0.75 ? "end" : "middle"}>{format(points[last].value)}</text>
            )}
            <text x={kind === "bars" || span === 0 ? x(0) : PAD.left} y={H - 6}
              textAnchor={last === 0 ? "middle" : "start"}>{points[0].label}</text>
            {last > 0 && <text x={width - PAD.right} y={H - 6} textAnchor="end">{points[last].label}</text>}
          </svg>
        )}
        {shown != null && (
          <div className="tip" style={{ left: Math.min(Math.max(x(shown), 70), width - 70) }}>
            <strong>{format(points[shown].value)}</strong> <span>{points[shown].label}</span>
          </div>
        )}
      </div>
      {points.length > 0 && (
        <details className="values">
          <summary>Tablo</summary>
          <table>
            <tbody>
              {[...points].reverse().map((p) => (
                <tr key={p.t}><th scope="row">{p.label}</th><td>{format(p.value)}</td></tr>
              ))}
            </tbody>
          </table>
        </details>
      )}
    </figure>
  );
}
