"use client";

// A window into Ember's mind, read live from the running model (nothing stored):
// a concept map from its own word vectors (zoom and pan), the signal passing through its
// layers as it thinks, and its neurons drawn as a fly's brain.

import { useCallback, useEffect, useMemo, useState } from "react";
import BrainView from "@/components/BrainView";
import { place, usePanZoom } from "@/lib/usePanZoom";

type Near = { word: string; sim: number };
type Node = { id: number; word: string; x: number; y: number; sure: number; rel: number; near: Near[] };
type Concepts = { available: boolean; busy?: boolean; nodes: Node[]; links: [number, number, number][] };
type Layers = { available: boolean; thinking: boolean; step: number; age: number | null; layers: number[][] };

const W = 900;
const H = 620;

export default function MindView({ onClose, start = "map" }: { onClose: () => void; start?: "map" | "layers" | "brain" }) {
  const [tab, setTab] = useState<"map" | "layers" | "brain">(start);
  const [map, setMap] = useState<Concepts | null>(null);
  const [loading, setLoading] = useState(false);
  const [picked, setPicked] = useState<string | null>(null);
  const [layers, setLayers] = useState<Layers | null>(null);
  const pz = usePanZoom(W, H);

  const loadMap = useCallback(async () => {
    setLoading(true);
    try {
      const r = await fetch("/api/mind/concepts", { cache: "no-store" });
      setMap((await r.json()) as Concepts);
    } catch {
      setMap({ available: false, nodes: [], links: [] });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadMap();
  }, [loadMap]);

  // its mind was busy: ask again by itself
  useEffect(() => {
    if (tab !== "map" || loading || !map?.busy) return;
    const id = setTimeout(loadMap, 2000);
    return () => clearTimeout(id);
  }, [tab, loading, map, loadMap]);

  // the layers: a few times a second while this tab is open
  useEffect(() => {
    if (tab !== "layers") return;
    let alive = true;
    const poll = async () => {
      try {
        const r = await fetch("/api/mind/layers", { cache: "no-store" });
        const l = (await r.json()) as Layers;
        if (alive) setLayers(l);
      } catch {
        /* next tick */
      }
    };
    poll();
    const id = setInterval(poll, 200);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, [tab]);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === "Escape" && onClose();
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [onClose]);

  const nodes = map?.nodes ?? [];
  const pos = useMemo(
    () => nodes.map((n) => place(pz.view, W, H, W / 2 + n.x * (W / 2 - 60), H / 2 + n.y * (H / 2 - 40))),
    [nodes, pz.view],
  );
  const sel = nodes.find((n) => n.word === picked) ?? null;
  const nearSet = new Set(sel?.near.map((n) => n.word) ?? []);
  // zooming in spreads the words apart; dots grow only a little and labels keep their size
  const grow = Math.min(1.8, Math.sqrt(pz.view.k));

  return (
    <div className="mind" role="dialog" aria-label="Ember'in zihni">
      <header>
        <h2>Ember'in zihni</h2>
        <nav>
          <button className={tab === "map" ? "on" : "ghost"} onClick={() => setTab("map")}>
            Kavram haritası
          </button>
          <button className={tab === "layers" ? "on" : "ghost"} onClick={() => setTab("layers")}>
            Düşünce akışı
          </button>
          <button className={tab === "brain" ? "on" : "ghost"} onClick={() => setTab("brain")}>
            Sinek beyni
          </button>
        </nav>
        <button className="ghost" onClick={onClose} aria-label="Kapat">
          Kapat
        </button>
      </header>

      {tab === "map" && (
        <div className="mind-body">
          <div className="mind-map">
            {!map || (loading && !map.busy) ? (
              <p className="small">Ağırlıklarından okunuyor…</p>
            ) : map.busy ? (
              <p className="small">Şu an zihni meşgul (öğreniyor ya da düşünüyor). Boşalınca harita kendiliğinden gelecek.</p>
            ) : !map.available || !nodes.length ? (
              <p className="small">Dil modeli yüklenmedi, harita yok.</p>
            ) : (
              <svg ref={pz.ref} viewBox={`0 0 ${W} ${H}`} preserveAspectRatio="xMidYMid meet">
                {map.links.map(([a, b, s], i) => {
                  const lit = sel && (nodes[a].word === sel.word || nodes[b].word === sel.word);
                  return (
                    <line key={i} x1={pos[a].x} y1={pos[a].y} x2={pos[b].x} y2={pos[b].y}
                      stroke={lit ? "#ffd27a" : "#7f9cff"} strokeOpacity={lit ? 0.9 : 0.1 + 0.35 * Math.max(0, s)}
                      strokeWidth={lit ? 1.6 : 1} />
                  );
                })}
                {nodes.map((n, i) => {
                  const on = sel?.word === n.word;
                  const near = nearSet.has(n.word);
                  return (
                    <g key={n.id} className="node" onClick={() => !pz.moved.current && setPicked(on ? null : n.word)}>
                      <circle cx={pos[i].x} cy={pos[i].y} r={(3 + 6 * n.rel) * grow}
                        fill={on ? "#ffd27a" : near ? "#ffe6b0" : `hsl(${200 + 60 * n.rel}, 80%, ${45 + 25 * n.rel}%)`} />
                      <text x={pos[i].x + (8 + 6 * n.rel) * grow} y={pos[i].y + 4}
                        className={on || near ? "lit" : ""}>{n.word}</text>
                    </g>
                  );
                })}
              </svg>
            )}
            {map?.available && nodes.length > 0 && !loading && (
              <div className="zoom">
                <button onClick={() => pz.zoomAt(1.5)} aria-label="Yakınlaştır">+</button>
                <button onClick={() => pz.zoomAt(1 / 1.5)} aria-label="Uzaklaştır" disabled={pz.view.k <= 1}>−</button>
                <button onClick={pz.reset} disabled={pz.view.k === 1 && !pz.view.x && !pz.view.y}>Sığdır</button>
              </div>
            )}
          </div>
          <aside className="mind-side">
            {sel ? (
              <>
                <h3>{sel.word}</h3>
                <p className="small">Ne kadar emin (bildiği kelimelere göre)</p>
                <span className="bar"><span style={{ width: `${Math.round(sel.rel * 100)}%` }} /></span>
                <p className="small">Bu kelimeyi bekleme olasılığı: {(sel.sure * 100).toFixed(3)}%</p>
                <p className="small">En yakın kavramlar</p>
                <ol>
                  {sel.near.map((n) => (
                    <li key={n.word}>
                      <button className="link" onClick={() => setPicked(n.word)}>{n.word}</button>
                      <span className="small"> {n.sim.toFixed(2)}</span>
                    </li>
                  ))}
                </ol>
              </>
            ) : (
              <p className="small">
                Her nokta Ember'in karşılaştığı bir kelime. Yeri kendi vektöründen geliyor: anlamca yakın gördüğü
                kelimeler yan yana, en yakınlarına bağlı. Büyük ve parlak olanları daha iyi tanıyor. Bir kelimeye tıkla.
                Tekerlekle ya da iki parmakla yakınlaştır, sürükleyerek gez.
              </p>
            )}
            <button className="ghost" onClick={loadMap} disabled={loading}>Yenile</button>
          </aside>
        </div>
      )}

      {tab === "brain" && (
        <div className="mind-body layers">
          <BrainView />
        </div>
      )}

      {tab === "layers" && (
        <div className="mind-body layers">
          {!layers ? (
            <p className="small">Okunuyor…</p>
          ) : !layers.available ? (
            <p className="small">
              Düşünce akışı Ember ilk kez düşündüğünde görünür. Ona bir şey yaz, burası düşünürken yanacak.
            </p>
          ) : (
            <>
              <div className="flow-about">
                <p>
                  Ember bir sözü tek adımda değil, art arda <strong>{layers.layers.length} aşamadan</strong> geçirerek
                  işler. Bu aşamaların her birine <strong>katman</strong> denir: söz en üstteki 1. katmandan girer, her
                  katman onu biraz daha işleyip bir alttakine verir, sonuncusundan söyleyeceği kelime çıkar.
                </p>
                <p>
                  Her şerit bir katman. Şeritteki kutular, o katmanın o an taşıdığı sinyalin {layers.layers[0]?.length ?? 0} parçası:
                  kutu ne kadar parlak ve sıcak renkliyse o parça o kadar güçlü çalışıyor. Sinek beyni sekmesindeki
                  nöronlar bu katmanların içindeki hücreler; burada aynı katmanların taşıdığı sinyali görüyorsun.
                </p>
                <p className="flow-key small">
                  <span>sakin</span>
                  <i />
                  <span>güçlü</span>
                  <b>
                    {layers.thinking
                      ? `Şu an düşünüyor: ${layers.step}. kelime parçası.`
                      : "Şu an düşünmüyor; gördüğün, son düşüncesinden kalan iz. Ona bir şey yaz, canlı yanar."}
                  </b>
                </p>
              </div>
              <div className="grid">
                {layers.layers.map((row, k) => (
                  <div className="row" key={k}>
                    <span className="small">
                      {k + 1}. katman
                      {k === 0 ? " · söz girer" : k === layers.layers.length - 1 ? " · kelime çıkar" : ""}
                    </span>
                    {row.map((v, j) => (
                      <i key={j} style={{ opacity: layers.thinking ? 0.15 + 0.85 * v : 0.1 + 0.4 * v,
                        background: `hsl(${210 - 170 * v}, 90%, ${35 + 30 * v}%)` }} />
                    ))}
                  </div>
                ))}
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
}
