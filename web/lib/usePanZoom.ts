"use client";

// Zoom and pan for a drawing with a fixed logical size (W x H): mouse wheel or
// pinch to zoom around the pointer, drag to move. A point p of the drawing is
// shown at  W/2 + (p - W/2) * k + x  (see `place`).

import { useCallback, useEffect, useRef, useState } from "react";

export type View = { k: number; x: number; y: number };

export const HOME: View = { k: 1, x: 0, y: 0 };

export function place(v: View, W: number, H: number, px: number, py: number) {
  return { x: W / 2 + (px - W / 2) * v.k + v.x, y: H / 2 + (py - H / 2) * v.k + v.y };
}

export function usePanZoom(W: number, H: number, max = 12) {
  const [el, setEl] = useState<Element | null>(null);
  const [view, setView] = useState<View>(HOME);
  // true after a drag, until the next press: lets a click on a node be told from a drag
  const moved = useRef(false);

  const clamp = useCallback(
    (v: View): View => {
      const k = Math.min(max, Math.max(1, v.k));
      const lx = ((k - 1) * W) / 2, ly = ((k - 1) * H) / 2;
      return { k, x: Math.min(lx, Math.max(-lx, v.x)), y: Math.min(ly, Math.max(-ly, v.y)) };
    },
    [W, H, max],
  );

  // zoom by factor f, keeping the drawing point under (mx, my) where it is
  const zoomAt = useCallback(
    (f: number, mx = W / 2, my = H / 2) =>
      setView((v) => {
        const k = Math.min(max, Math.max(1, v.k * f));
        const wx = (mx - W / 2 - v.x) / v.k, wy = (my - H / 2 - v.y) / v.k;
        return clamp({ k, x: mx - W / 2 - wx * k, y: my - H / 2 - wy * k });
      }),
    [W, H, max, clamp],
  );

  const reset = useCallback(() => setView(HOME), []);

  useEffect(() => {
    if (!el) return;
    const node = el as HTMLElement;
    // client pixels -> the drawing's own units (the drawing is letterboxed in its box)
    const local = (cx: number, cy: number) => {
      const r = node.getBoundingClientRect();
      const s = Math.min(r.width / W, r.height / H) || 1;
      return { x: (cx - r.left - (r.width - W * s) / 2) / s, y: (cy - r.top - (r.height - H * s) / 2) / s, s };
    };
    const pts = new Map<number, { x: number; y: number }>();
    let origin = { x: 0, y: 0 };

    const wheel = (e: WheelEvent) => {
      e.preventDefault();
      const m = local(e.clientX, e.clientY);
      zoomAt(Math.exp(-e.deltaY * (e.ctrlKey ? 0.01 : 0.0015)), m.x, m.y);
    };
    const down = (e: PointerEvent) => {
      pts.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pts.size === 1) {
        moved.current = false;
        origin = { x: e.clientX, y: e.clientY };
      }
    };
    const move = (e: PointerEvent) => {
      const prev = pts.get(e.pointerId);
      if (!prev) return;
      const cur = { x: e.clientX, y: e.clientY };
      if (pts.size === 1) {
        if (!moved.current && Math.hypot(cur.x - origin.x, cur.y - origin.y) < 4) return;
        if (!moved.current) {
          moved.current = true;
          try {
            node.setPointerCapture(e.pointerId);
          } catch {
            /* the pointer is already gone */
          }
        }
        const s = local(0, 0).s;
        setView((v) => clamp({ k: v.k, x: v.x + (cur.x - prev.x) / s, y: v.y + (cur.y - prev.y) / s }));
        pts.set(e.pointerId, cur);
        return;
      }
      // two fingers: pinch around their middle
      const other = [...pts.entries()].find(([id]) => id !== e.pointerId)?.[1];
      pts.set(e.pointerId, cur);
      if (!other) return;
      moved.current = true;
      const before = Math.hypot(prev.x - other.x, prev.y - other.y) || 1;
      const after = Math.hypot(cur.x - other.x, cur.y - other.y) || 1;
      const mid = local((cur.x + other.x) / 2, (cur.y + other.y) / 2);
      zoomAt(after / before, mid.x, mid.y);
    };
    const up = (e: PointerEvent) => {
      pts.delete(e.pointerId);
    };

    node.addEventListener("wheel", wheel, { passive: false });
    node.addEventListener("pointerdown", down);
    node.addEventListener("pointermove", move);
    node.addEventListener("pointerup", up);
    node.addEventListener("pointercancel", up);
    return () => {
      node.removeEventListener("wheel", wheel);
      node.removeEventListener("pointerdown", down);
      node.removeEventListener("pointermove", move);
      node.removeEventListener("pointerup", up);
      node.removeEventListener("pointercancel", up);
    };
  }, [el, W, H, clamp, zoomAt]);

  return { ref: setEl, view, zoomAt, reset, moved };
}
