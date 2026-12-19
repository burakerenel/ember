"use client";

// Looking after Ember: what needs attention, what its parent costs, what it knows, its life
// log, and a few switches. The same report is read by tools/emberctl.py.

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import Setup from "@/components/Setup";
import TimeChart from "@/components/TimeChart";
import { usd } from "@/lib/money";
import type { AdminReport, EmberState, LogEvent, UsageRow } from "@/lib/types";
import "./admin.css";

const LEVEL = { critical: ["✕", "Sorun"], warning: ["!", "Dikkat"], info: ["i", "Bilgi"], good: ["✓", "İyi"] } as const;
const LANGUAGE = { tr: "Türkçe", en: "İngilizce", de: "Almanca" };
const GENDER = { girl: "kız", boy: "erkek" };
const KINDS: [string, string][] = [
  ["", "Hepsi"], ["fed", "Sorduğu sorular"], ["heard,answered,understood", "Konuşma"],
  ["learned,practised,tasted,explored", "Öğrenme"], ["sleep,wake,woken,dream,groomed,prune,held", "Uyku"],
  ["brain", "Beyin"], ["exam", "Sınavlar"],
];

const whole = new Intl.NumberFormat("tr-TR");
const percent = (x: number) => `%${Math.round(x * 100)}`;
const clock = (t: number) => new Date(t * 1000).toLocaleString("tr-TR",
  { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" });

async function send(path: string, body: object = {}) {
  const r = await fetch(path, {
    method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body),
  });
  const out = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(typeof out.detail === "string" ? out.detail : out.error ?? `Hata ${r.status}`);
  return out;
}

function CostRow({ name, r }: { name: string; r: UsageRow }) {
  return (
    <tr>
      <th scope="row">{name}</th>
      <td>{r.unpriced && !r.usd ? "fiyatı bilinmiyor" : usd(r.usd)}</td>
      <td>{whole.format(r.calls)}</td>
      <td>{whole.format(r.input)}</td>
      <td>{whole.format(r.output)}</td>
    </tr>
  );
}

export default function Admin() {
  const [r, setR] = useState<AdminReport | null>(null);
  const [offline, setOffline] = useState(false);
  const [log, setLog] = useState<LogEvent[]>([]);
  const [kind, setKind] = useState("");
  const [busy, setBusy] = useState("");
  const [note, setNote] = useState<{ bad: boolean; text: string } | null>(null);
  const [limit, setLimit] = useState<string | null>(null);      // null: not being edited
  const [lesson, setLesson] = useState({ question: "", answer: "" });
  const [setup, setSetup] = useState<EmberState | null>(null);
  const kindRef = useRef(kind);
  kindRef.current = kind;

  const load = useCallback(async () => {
    try {
      const wanted = kindRef.current;
      const [a, b] = await Promise.all([
        fetch("/api/admin/report", { cache: "no-store" }),
        fetch(`/api/admin/events?limit=80&kind=${encodeURIComponent(wanted)}`, { cache: "no-store" }),
      ]);
      if (!a.ok || !b.ok) throw new Error();
      setR(await a.json());
      const { events } = await b.json();
      if (wanted === kindRef.current) setLog(events);
      setOffline(false);
    } catch {
      setOffline(true);
    }
  }, []);

  useEffect(() => {
    load();
    const id = setInterval(() => { if (!document.hidden) load(); }, 5000);
    return () => clearInterval(id);
  }, [load, kind]);

  const act = async (name: string, what: () => Promise<string>) => {
    setBusy(name);
    setNote(null);
    try {
      setNote({ bad: false, text: await what() });
      return true;
    } catch (e) {
      setNote({ bad: true, text: e instanceof Error ? e.message : "Olmadı, yeniden dene." });
      return false;
    } finally {
      setBusy("");
      load();
    }
  };

  if (!r) {
    return <main className="admin"><p className="empty">{offline ? "Ember'e ulaşılamıyor. Çalışıyor mu? (docker compose up -d)" : "Yükleniyor…"}</p></main>;
  }
  const { who, now, usage, brain, learning } = r;
  const exam = learning.last_exam;
  const lastExam = learning.exams[learning.exams.length - 1];
  const remote = r.parents.filter((p) => p.remote);
  const asked = remote.reduce((n, p) => n + (p.asked ?? 0), 0);
  const perQuestion = usage.total.questions ? usage.total.usd / usage.total.questions : null;

  return (
    <main className="admin">
      <header>
        <div>
          <h1>{who.name ?? "İsimsiz"}</h1>
          <p>
            {who.age.years} yaş {who.age.days} gün · {who.language ? LANGUAGE[who.language] : "dili seçilmedi"}
            {who.gender && ` · ${GENDER[who.gender]}`} · {now.status_label}
          </p>
        </div>
        <nav>
          <button className="ghost" onClick={async () => setSetup(await (await fetch("/api/state")).json())}>Kimliğini düzenle</button>
          <Link href="/">Ember&apos;e dön</Link>
        </nav>
      </header>

      {offline && <p className="note bad" role="status">Bağlantı koptu, yeniden deneniyor. Gördüklerin son bilinen hali.</p>}

      <section aria-label="Durum değerlendirmesi">
        <ul className="findings">
          {r.findings.map((f) => (
            <li key={f.code + f.tr} className={f.level}>
              <i aria-hidden="true">{LEVEL[f.level][0]}</i>
              <span><b>{LEVEL[f.level][1]}</b> {f.tr}</span>
            </li>
          ))}
        </ul>
      </section>

      <section className="tiles" aria-label="Özet">
        <div><span>Bugünkü harcama</span><strong>{usd(usage.today.usd)}</strong>
          <small>{whole.format(usage.today.input + usage.today.output)} token, {whole.format(usage.today.calls)} çağrı</small></div>
        <div><span>Toplam harcama</span><strong>{usd(usage.total.usd)}</strong>
          <small>{usage.since ? `${new Date(usage.since).toLocaleDateString("tr-TR")} tarihinden beri` : "henüz harcama yok"}</small></div>
        <div><span>Bugünkü soruları</span><strong>{remote.length ? `${asked}/${remote.reduce((n, p) => n + (p.limit ?? 0), 0)}` : "sınırsız"}</strong>
          <small>{perQuestion != null ? `soru başına yaklaşık ${usd(perQuestion)}` : "kendi kendine sorduğu"}</small></div>
        <div><span>Son sınav</span><strong>{lastExam ? percent(lastExam.score) : "yok"}</strong>
          <small>{lastExam ? `${lastExam.age} yaşında, ${clock(lastExam.at)}` : "aşağıdan sınav yap"}</small></div>
        <div><span>Beyin</span><strong>{brain.version ? `V${brain.version}` : "?"}</strong>
          <small>{whole.format(brain.neurons)} nöron, {brain.layers} katman</small></div>
      </section>

      <section className="controls" aria-label="Yönetim">
        <h2>Yönetim</h2>
        <div className="row">
          <button disabled={!!busy} onClick={() => act("pause", async () => {
            await send("/api/admin/pause", { paused: !now.paused });
            return now.paused ? "Yeniden kendi kendine öğreniyor." : "Kendi kendine öğrenme durdu. Yeni soru sormayacak.";
          })}>{now.paused ? "Öğrenmeyi sürdür" : "Öğrenmeyi duraklat"}</button>
          <button disabled={!!busy || now.asleep} onClick={() => act("nap", async () => {
            await send("/api/sleep");
            return "Elindeki iş bitince uyuyacak.";
          })}>{now.asleep ? "Uyuyor" : "Uyut"}</button>
          <button disabled={!!busy} onClick={() => act("exam", async () => {
            const x = await send("/api/admin/exam");
            return `Sınav bitti: ${percent(x.score)}.`;
          })}>{busy === "exam" ? "Sınavda…" : "Sınav yap"}</button>
          {remote.length > 0 && (
            <form onSubmit={async (e) => {
              e.preventDefault();
              const n = Number(limit);
              if (limit == null || limit === "" || !Number.isInteger(n) || n < 0) return;
              if (await act("limit", async () => {
                await send("/api/admin/limit", { daily_questions: n });
                return `Günlük soru sınırı artık ${n}.`;
              })) setLimit(null);
            }}>
              <label>Günlük soru sınırı
                <input type="number" min={0} max={100000} value={limit ?? String(remote[0].limit ?? "")}
                  onChange={(e) => setLimit(e.target.value)} />
              </label>
              <button disabled={!!busy || limit == null || limit === ""}>Kaydet</button>
            </form>
          )}
        </div>
        <form className="teach" onSubmit={async (e) => {
          e.preventDefault();
          if (await act("teach", async () => {
            await send("/api/admin/teach", lesson);
            return "Ders verildi. Boş kalınca ağırlıklarına işler.";
          })) setLesson({ question: "", answer: "" });
        }}>
          <label>Soru<input value={lesson.question} maxLength={300} placeholder="Kedi ne der?"
            onChange={(e) => setLesson({ ...lesson, question: e.target.value })} /></label>
          <label>Doğru cevap<input value={lesson.answer} maxLength={300} placeholder="Kedi miyav der."
            onChange={(e) => setLesson({ ...lesson, answer: e.target.value })} /></label>
          <button disabled={!!busy || !lesson.question.trim() || !lesson.answer.trim()}>Öğret</button>
        </form>
        {note && <p className={note.bad ? "note bad" : "note"} role="status">{note.text}</p>}
      </section>

      <section className="charts" aria-label="Grafikler">
        <TimeChart title="Günlük harcama" note="ABD doları" kind="bars" format={usd} empty="Henüz ücretli çağrı yok."
          points={usage.days.map((d) => ({ t: Date.parse(d.day) / 1000, value: d.usd,
            label: new Date(d.day + "T12:00").toLocaleDateString("tr-TR", { day: "numeric", month: "short" }) }))} />
        <TimeChart title="Sınav puanı" note="yüksek olan iyi" max={1} format={percent} empty="Henüz sınav olmadı."
          points={learning.exams.map((x) => ({ t: x.at, value: x.score, label: clock(x.at) }))} />
        <TimeChart title="Alıştırma kaybı" note="düşük olan iyi" empty="Henüz alıştırma yapmadı."
          format={(v) => v.toLocaleString("tr-TR", { maximumFractionDigits: 2 })}
          points={learning.practice_loss.map((p) => ({ t: p.t, value: p.value, label: clock(p.t) }))} />
      </section>

      <div className="columns">
        <section aria-label="Ebeveyn ve harcama">
          <h2>Ebeveyn ve harcama</h2>
          {r.parents.length === 0 && <p className="empty">Ebeveyni yok.</p>}
          {r.parents.map((p) => (
            <p key={p.name}>{p.name}: {p.error ? "ulaşılamıyor" : p.loading ? "yükleniyor" : p.remote ? "hazır" : "hazır, bu makinede ve ücretsiz"}</p>
          ))}
          <div className="scroll">
            <table className="cost">
              <thead><tr><th scope="col">Model</th><th scope="col">Dolar</th><th scope="col">Çağrı</th><th scope="col">Giren token</th><th scope="col">Çıkan token</th></tr></thead>
              <tbody>
                {Object.entries(usage.models).map(([m, row]) => <CostRow key={m} name={m} r={row} />)}
                <CostRow name="Toplam" r={usage.total} />
              </tbody>
            </table>
          </div>
          <p className="fine">Liste fiyatlarıyla hesaplanan tahmindir. Kesin tutar sağlayıcının faturasındadır.</p>
        </section>

        <section aria-label="Son sınav">
          <h2>Son sınavın cevapları</h2>
          {!exam && <p className="empty">Ember açıldığından beri sınav olmadı. Sınav ücretsizdir ve ona bir şey öğretmez.</p>}
          {exam && (
            <ul className="answers">
              {exam.rows.map((x) => (
                <li key={x.question}>
                  <p><b>{x.question}</b> <span>{percent(x.score)}</span></p>
                  <p>Dediği: {x.answer || "(bir şey demedi)"}</p>
                  {x.score < 1 && <p className="fine">Doğrusu: {x.expected}</p>}
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>

      <section aria-label="Hayat günlüğü">
        <div className="row log-head">
          <h2>Hayat günlüğü</h2>
          <label>Göster
            <select value={kind} onChange={(e) => setKind(e.target.value)}>
              {KINDS.map(([k, label]) => <option key={k} value={k}>{label}</option>)}
            </select>
          </label>
        </div>
        <ol className="log">
          {log.map((e, i) => (
            <li key={`${e.t}-${e.kind}-${i}`}><time>{clock(e.t)}</time><span>{e.line ?? e.kind}</span></li>
          ))}
          {!log.length && <li><span>Bu türden bir kayıt yok.</span></li>}
        </ol>
      </section>

      {setup && <Setup state={setup} onDone={() => { setSetup(null); load(); }} onLater={() => setSetup(null)} />}
    </main>
  );
}
