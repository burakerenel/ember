"use client";

// Ember's parent (who it is, whether it can be reached) and what Ember asked it lately.

import Link from "next/link";
import { usd } from "@/lib/money";
import type { EmberState, Meal, Parent } from "@/lib/types";

function parentStatus(p: Parent): { tone: "ok" | "wait" | "bad"; text: string } {
  if (p.loading) return { tone: "wait", text: "yükleniyor" };
  if (p.error) return { tone: "bad", text: p.remote ? "ulaşılamıyor" : "yüklenemedi" };
  if (p.full) return { tone: "wait", text: "bugünlük soru sınırı doldu" };
  return { tone: "ok", text: p.remote ? "hazır" : "hazır, bu makinede" };
}

function effect(m: Meal): { good: boolean; text: string } | null {
  if (m.after == null || m.before <= 0) return null;
  const change = Math.round(((m.before - m.after) / m.before) * 100);
  if (change > 0) return { good: true, text: `şaşkınlığı %${change} azaldı` };
  if (change < 0) return { good: false, text: `şaşkınlığı %${-change} arttı` };
  return { good: false, text: "şaşkınlığı değişmedi" };
}

export default function ParentView({ state }: { state: EmberState }) {
  const parents = state.tutor?.parents ?? [];
  const meals = state.meals ?? [];
  return (
    <section className="parent" aria-label="Ebeveyn ve Ember'in soruları">
      <h2>Ebeveyn</h2>
      {!parents.length && <p className="small">Ebeveyni yok: Ember kendi başına çalışıyor.</p>}
      {parents.map((p) => {
        const st = parentStatus(p);
        return (
          <div className="parent-row" key={p.name}>
            <i className={`dot dot-${st.tone}`} aria-hidden="true" />
            <div>
              <strong>{p.name}</strong>
              <p className="small">
                {st.text}
                {p.limit != null && ` · bugün ${p.asked}/${p.limit} soru`}
              </p>
              {p.error && (
                <details className="small">
                  <summary>Neden?</summary>
                  {p.error}
                </details>
              )}
            </div>
          </div>
        );
      })}
      {state.cost && state.cost.calls > 0 && (
        <p className="small">
          Harcama: bugün {usd(state.cost.today)}, toplam {usd(state.cost.total)}
        </p>
      )}
      <Link className="small" href="/admin">Yönetim paneli</Link>
      {parents.length > 0 && (
        <div className="meals">
          <h2>Son sordukları</h2>
          {!meals.length && <p className="small">Henüz soru sormadı. Acıkınca kendiliğinden sorar.</p>}
          <ol>
            {meals.map((m) => {
              const e = effect(m);
              return (
                <li key={m.id}>
                  <p className="asked"><b>Ember</b> {m.question}</p>
                  <p><b>Ebeveyn</b> {m.answer}</p>
                  {e && <p className={e.good ? "small gain" : "small"}>{e.text}</p>}
                </li>
              );
            })}
          </ol>
        </div>
      )}
    </section>
  );
}
