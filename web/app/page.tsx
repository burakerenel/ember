"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import BrainView from "@/components/BrainView";
import MindView from "@/components/MindView";
import Setup from "@/components/Setup";
import ParentView from "@/components/ParentView";
import SpaceScene from "@/components/SpaceScene";
import type { EmberState } from "@/lib/types";

function clockTime(phase: number) {
  const minutes = Math.floor(phase * 24 * 60);
  return `${String(Math.floor(minutes / 60)).padStart(2, "0")}:${String(minutes % 60).padStart(2, "0")}`;
}

function pct(x: number) {
  return `${Math.round(x * 100)}%`;
}

const LANGUAGE_TR = { tr: "Türkçe", en: "İngilizce", de: "Almanca" };
const GENDER_TR = { girl: "kız", boy: "erkek" };

// What is written under Ember. Its own mind first: the thought before an answer, and the
// question it last asked itself with the answer it got. Then the talk with the user, as one
// question and one answer: there is no history, the conversation builds up in its brain.
function Talk({ s, asked, answer, thought, waiting }: {
  s: EmberState; asked: string; answer: string; thought: string; waiting: boolean;
}) {
  const name = s.name ?? "Ember";
  return (
    <div className="talk">
      <section className="own" aria-label={`${name} kendi kendine`}>
        <h2>Kendi kendine</h2>
        {thought && <p><b>düşünüyor</b>{thought}</p>}
        {s.last_question && <p><b>kendine sordu</b>{s.last_question}</p>}
        {s.last_question_answer && <p><b>öğrendiği</b>{s.last_question_answer}</p>}
        {!thought && !s.last_question && <p className="none">Henüz kendi kendine bir şey sormadı.</p>}
      </section>
      <section className="pair" aria-label="Konuşma">
        <h2>Konuşma</h2>
        {asked ? (
          <>
            <p className="you"><b>Sen</b>{asked}</p>
            <p className="ember"><b>{name}</b>{answer || (waiting ? "…" : "")}</p>
          </>
        ) : (
          <p className="none">Ona bir şey yaz. Burada yalnızca son soru ve cevabı görünür.</p>
        )}
      </section>
    </div>
  );
}

export default function Home() {
  const [state, setState] = useState<EmberState | null>(null);
  const [offline, setOffline] = useState(false);
  const [text, setText] = useState("");
  const [answer, setAnswer] = useState("");
  const [thought, setThought] = useState("");
  const [asked, setAsked] = useState("");            // the last thing the user wrote
  const [setupOpen, setSetupOpen] = useState(false);  // the "who is Ember" dialog, opened by hand
  const [setupLater, setSetupLater] = useState(false);
  const [streaming, setStreaming] = useState(false);
  const [notice, setNotice] = useState("");
  const [details, setDetails] = useState(false);   // phones: the full state card is folded away
  const [small, setSmall] = useState(false);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);
  const readingFrom = useRef(0);                    // when it started reading the last message
  useEffect(() => {
    const mq = window.matchMedia("(max-width: 900px)");
    const set = () => setSmall(mq.matches);
    set();
    mq.addEventListener("change", set);
    // on a touch screen focusing would open the keyboard over Ember
    if (window.matchMedia("(pointer: fine)").matches) inputRef.current?.focus();
    return () => mq.removeEventListener("change", set);
  }, []);
  const [showMind, setShowMind] = useState<false | "map" | "brain">(false);
  // smell and hearing: while typing, the draft (only smelled, never kept) and the gaps between keys
  const keysRef = useRef<number[]>([]);
  const typingTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const onType = useCallback((draft: string) => {
    keysRef.current.push(performance.now());
    if (typingTimer.current) clearTimeout(typingTimer.current);
    typingTimer.current = setTimeout(() => {
      const t = keysRef.current;
      keysRef.current = t.slice(-1);
      const gaps = t.slice(1).map((x, i) => (x - t[i]) / 1000);
      fetch("/api/typing", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ draft, gaps }),
      }).catch(() => undefined);
    }, 400);
  }, []);
  // where the message is: sent, Ember is listening (finishing a step), thinking, answered
  const [phase, setPhase] = useState<"" | "sending" | "listening" | "thinking" | "answered">("");
  const abortRef = useRef<AbortController | null>(null);

  // live state, once a second
  useEffect(() => {
    let alive = true;
    const poll = async () => {
      try {
        const r = await fetch("/api/state", { cache: "no-store" });
        if (!r.ok) throw new Error(String(r.status));
        const s = (await r.json()) as EmberState;
        if (alive) {
          setState(s);
          setOffline(false);
          if (readingFrom.current && s.reading === false && Date.now() - readingFrom.current > 1500) {
            readingFrom.current = 0;
            setNotice("");
          }
        }
      } catch {
        if (alive) setOffline(true);
      }
    };
    poll();
    const id = setInterval(poll, 1000);
    return () => {
      alive = false;
      clearInterval(id);
    };
  }, []);

  const send = useCallback(async () => {
    const prompt = text.trim();
    if (!prompt) return;
    abortRef.current?.abort();            // a new prompt cuts the old answer
    const ctrl = new AbortController();
    abortRef.current = ctrl;
    setText("");
    setAsked(prompt);
    setAnswer("");
    setThought("");
    setNotice("");
    readingFrom.current = 0;
    setPhase("sending");
    setStreaming(true);
    try {
      const r = await fetch("/api/prompt", {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ text: prompt }),
        signal: ctrl.signal,
      });
      if (!r.ok || !r.body) {
        const err = await r.json().catch(() => ({}));
        setNotice(err.error ?? "Ember şu an cevap veremiyor.");
        setPhase("");
        setText((t) => t || prompt);       // give the message back, so it can be sent again
        return;
      }
      const reader = r.body.getReader();
      const dec = new TextDecoder();
      let buf = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        buf += dec.decode(value, { stream: true });
        const parts = buf.split("\n\n");
        buf = parts.pop() ?? "";
        for (const part of parts) {
          const line = part.split("\n").find((l) => l.startsWith("data: "));
          if (!line) continue;
          const ev = JSON.parse(line.slice(6));
          if (ev.waiting) setPhase("listening");
          if (ev.think || ev.t) setPhase("thinking");
          if (ev.think) setThought((a) => a + ev.think);
          if (ev.t) setAnswer((a) => a + ev.t);
          if (ev.done) setPhase("answered");
          if (ev.done && ev.reading) {
            readingFrom.current = Date.now();
            setNotice("Söylediğini okuyor. Bir şey öğrettiysen hemen ağırlıklarına işleyecek.");
          }
        }
      }
    } catch (e) {
      if ((e as Error).name !== "AbortError") {
        setNotice("Bağlantı koptu. Mesajın gitmemiş olabilir, yeniden gönderebilirsin.");
        setPhase("");
        setText((t) => t || prompt);
      }
    } finally {
      if (abortRef.current === ctrl) setStreaming(false);
    }
  }, [text]);

  const s = state;
  const PHASE_TR = { sending: "gönderiliyor…", listening: "dinliyor, birazdan bakacak", thinking: "düşünüyor…", answered: "cevapladı" };
  const shownAnswer = answer || (streaming ? "" : s?.last_answer ?? "");
  const shownThought = thought || (streaming ? "" : s?.last_thought ?? "");
  const shownAsked = asked || s?.last_prompt || "";
  // a newborn must be set up before it lives; an older Ember that was never asked may answer later
  const needsSetup = !!s && !s.setup.done && (s.setup.awaiting || !setupLater);

  return (
    <main className={showMind ? "mind-open" : ""}>
      <SpaceScene state={state} />

      <section className="hud" aria-label="Ember'in durumu">
        <div className="hud-top">
          <h1>
            {s?.name ?? "İsimsiz"}
            {s && (
              <button className="link edit" onClick={() => setSetupOpen(true)} title="Dilini, adını ve cinsiyetini değiştir">
                düzenle
              </button>
            )}
          </h1>
          {s && small && (
            <>
              <span className={`mood mood-${s.mood.key}`}>{s.mood.label}</span>
              <button className="ghost" onClick={() => setDetails(!details)} aria-expanded={details}>
                {details ? "Gizle" : "Ayrıntılar"}
              </button>
            </>
          )}
        </div>
        {offline && s && <p className="warn" role="status">Bağlantı koptu, yeniden deneniyor. Gördüklerin son bilinen hali.</p>}
        {s ? small && !details ? null : (
          <dl>
            <dt>Yaş</dt>
            <dd>
              {s.age.years} yıl {s.age.days} gün
            </dd>
            <dt>Dil</dt>
            <dd>
              {s.setup.language ? LANGUAGE_TR[s.setup.language] : "seçilmedi (Türkçe ve İngilizce karışık)"}
              {s.setup.gender && ` · ${GENDER_TR[s.setup.gender]}`}
            </dd>
            <dt>Saat</dt>
            <dd>
              {clockTime(s.day_phase)} {s.is_night ? "gece" : "gündüz"}
            </dd>
            <dt>Ruh hali</dt>
            <dd className={`mood mood-${s.mood.key}`}>{s.mood.label}</dd>
            <dt>Kalp</dt>
            <dd>{Math.round(s.bpm)} nabız</dd>
            <dt>Uyku baskısı</dt>
            <dd>
              <span className="bar">
                <span style={{ width: pct(s.sleep_pressure) }} />
                <i style={{ left: pct(s.thresholds[0]) }} title="uyku eşiği" />
                <i className="lo" style={{ left: pct(s.thresholds[1]) }} title="uyanma eşiği" />
              </span>
            </dd>
            {(s.chemicals ?? []).map((c) => (
              <span key={c.key} style={{ display: "contents" }}>
                <dt className="cap">{c.label}</dt>
                <dd>
                  <span className={`bar chem chem-${c.key}`} title={`${pct(c.level)}`}>
                    <span style={{ width: pct(c.level) }} />
                  </span>
                </dd>
              </span>
            ))}
            {s.thermal && (
              <>
                <dt>Sıcaklık</dt>
                <dd title={`sevdiği ${s.thermal.preferred}°C, hoşgörüsü ±${s.thermal.tolerance}°C (DNA)`}>
                  {s.thermal.celsius == null
                    ? "hissedemiyor (sensör yok)"
                    : `${s.thermal.celsius}°C, sevdiği ${s.thermal.preferred}°C`}
                  {s.thermal.warm > 0.05 && " · sıcak geliyor"}
                  {s.thermal.cool > 0.05 && " · serin"}
                </dd>
              </>
            )}
            {s.hunger != null && (
              <>
                <dt>Açlık</dt>
                <dd><span className="bar"><span style={{ width: pct(s.hunger) }} /></span></dd>
              </>
            )}
            {s.antenna && (
              <>
                <dt>Koku · ritim</dt>
                <dd className="small">
                  koku {pct(s.antenna.scent)} · {s.antenna.strange > s.antenna.familiar ? "yabancı ritim" : "tanıdık ritim"}
                </dd>
              </>
            )}
            {s.eye && s.eye.facets.length > 0 && (
              <>
                <dt>Göz</dt>
                <dd>
                  <span className="eye" title={`gölge ${s.eye.looming}, kayma ${s.eye.drift}`}>
                    {s.eye.facets.map((v, i) => (
                      <i key={i} style={{ opacity: 0.15 + 0.85 * v }} />
                    ))}
                  </span>
                </dd>
              </>
            )}
            {s.explore != null && (
              <>
                <dt>Keşif isteği</dt>
                <dd><span className="bar"><span style={{ width: pct(s.explore) }} /></span></dd>
              </>
            )}
            {s.avoid && s.avoid.length > 0 && (
              <>
                <dt>Uzak durduğu</dt>
                <dd className="small">{s.avoid.slice(0, 2).map((a) => a.text + (a.lasting ? " (kalıcı)" : "")).join(", ")}</dd>
              </>
            )}
            <dt>Öğrenme payı</dt>
            <dd>{pct(s.capacity)} kaldı</dd>
            <dt>Bekleyen ders</dt>
            <dd>{s.lessons_pending}</dd>
            <dt>Evre</dt>
            <dd className="small">{s.stage}</dd>
          </dl>
        ) : (
          <p className="small">{offline ? "Ember'e ulaşılamıyor." : "Bağlanıyor…"}</p>
        )}
        {s && showMind !== "brain" && (!small || details) && (
          <button className="brain-open" onClick={() => setShowMind("brain")} title="Sinek beynini büyüt">
            <BrainView compact />
          </button>
        )}
        {s && !s.mind.available && (
          <p className="warn">Dil modeli yüklenmedi: {s.mind.error ?? "bilinmiyor"}</p>
        )}
      </section>

      {s && (
        <div className="caption" aria-live="polite">
          <div className={`status status-${s.status}`}>
            {s.status_label}
            {s.learn_progress != null && ` ${pct(s.learn_progress)}`}
            {(s.status === "practising" || s.status === "feeding" || s.status === "exploring") && s.activity_detail && <code>{s.activity_detail}</code>}
          </div>
          <Talk s={s} asked={shownAsked} answer={shownAnswer} thought={shownThought} waiting={streaming} />
        </div>
      )}

      <aside className="panel">
        {/* with the mind open, what Ember says is shown here: the window covers the middle of the screen */}
        {showMind && s && (
          <div className="said" aria-live="polite">
            <div className={`status status-${s.status}`}>
              {s.status_label}
              {s.learn_progress != null && ` ${pct(s.learn_progress)}`}
            </div>
            <Talk s={s} asked={shownAsked} answer={shownAnswer} thought={shownThought} waiting={streaming} />
          </div>
        )}
        {s && !(small && showMind) && <ParentView state={s} />}
        <textarea
          ref={inputRef}
          name="prompt"
          aria-label="Ember'e yaz"
          value={text}
          onChange={(e) => {
            setText(e.target.value);
            onType(e.target.value);
          }}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              send();
            }
          }}
          placeholder="Bir şey yaz, sor ya da öğret. Örnek: Senin adın artık Nova."
          rows={small ? 2 : 4}
        />
        <div className="buttons">
          <button onClick={send} disabled={!text.trim() || offline}>
            Gönder
          </button>
          <button className="ghost" onClick={() => setShowMind(showMind ? false : "map")} disabled={!s}>
            {showMind ? "Zihni kapat" : "Zihin"}
          </button>
        </div>
        {phase && <p className={`phase phase-${phase}`}>{PHASE_TR[phase]}</p>}
        {notice && <p className="notice">{notice}</p>}
        <p className="hint">
          Yalnızca son soru ve cevap görünür: konuşma Ember'in beyninde birikir. Öğrettiğin her bilgi hemen
          ağırlıklara işlenir, gerisi uykuda.
        </p>
      </aside>

      {showMind && <MindView start={showMind} onClose={() => setShowMind(false)} />}
      {s && (needsSetup || setupOpen) && (
        <Setup
          state={s}
          onDone={() => {
            setSetupOpen(false);
            setSetupLater(true);
          }}
          onLater={s.setup.awaiting ? undefined : () => {
            setSetupOpen(false);
            setSetupLater(true);
          }}
        />
      )}
    </main>
  );
}
